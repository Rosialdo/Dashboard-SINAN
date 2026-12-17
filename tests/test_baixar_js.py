"""Download com aviso de andamento (``baixar`` em web/js/nucleo/api.js), rodado com o node.

``fetch``, os botões, a área de aviso e o link de download são objetos falsos: o teste confere o
comportamento (um download só, botões travados e restaurados, mensagens de erro), sem navegador.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).parents[1]
NUCLEO = RAIZ / "web/js/nucleo"
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")

OK_CSV = {"status": 200, "nome": 'attachment; filename="sinan_DENG_2020-2024.csv"'}
PENDENTE = "PENDENTE"
REJEITA = "REJEITA"

PREPARO = """
const estado = { fetches: 0, cliques: 0, download: null, revogados: 0 };
const R = RESPOSTA;
const botao = () => ({ disabled: false, innerHTML: "ORIGINAL", attrs: {},
  setAttribute(k, v) { this.attrs[k] = String(v); }, removeAttribute(k) { delete this.attrs[k]; },
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; } });
const b1 = botao(), b2 = botao();
const aviso = { textContent: AVISO };
globalThis.document = {
  querySelectorAll: () => [b1, b2],
  querySelector: (s) => (s === ".aviso-exportar" ? aviso : null),
  createElement: () => { const a = { click() { estado.cliques++; estado.download = a.download; } }; return a; },
};
URL.createObjectURL = () => "blob:falso";
URL.revokeObjectURL = () => { estado.revogados++; };
globalThis.setTimeout = (f) => f();
globalThis.fetch = (caminho) => {
  estado.fetches++;
  if (R === "PENDENTE") return new Promise(() => {});
  if (R === "REJEITA") return Promise.reject(new TypeError("Failed to fetch"));
  return Promise.resolve({ ok: R.status < 400, status: R.status,
    headers: { get: (k) => (k.toLowerCase() === "content-disposition" ? R.nome ?? null : null) },
    blob: async () => { if (R.corpoFalha) throw new TypeError("network error"); return {}; },
    json: async () => { if (!R.json) throw new SyntaxError("sem JSON"); return R.json; } });
};
const CAMINHO = "/api/exportar?formato=csv";
const { baixar } = await import(MODULO);
"""
FIM = """
console.log(JSON.stringify({ ...estado, aviso: aviso.textContent,
  botoes: [b1, b2].map((b) => ({ disabled: b.disabled, innerHTML: b.innerHTML, ariaBusy: b.getAttribute("aria-busy") })) }));
"""


@pytest.fixture(scope="module")
def pasta(tmp_path_factory):
    # api.js importa arquivo.js: os dois vão juntos, numa pasta marcada como módulo ES
    p = tmp_path_factory.mktemp("js")
    (p / "package.json").write_text('{"type": "module"}', encoding="utf-8")
    for nome in ("api.js", "arquivo.js"):
        shutil.copy(NUCLEO / nome, p / nome)
    return p


@pytest.fixture
def rodar(pasta):
    def executar(resposta, acao: str, aviso_inicial: str = ""):
        codigo = (PREPARO.replace("RESPOSTA", json.dumps(resposta)).replace("AVISO", json.dumps(aviso_inicial))
                  .replace("MODULO", json.dumps((pasta / "api.js").as_uri())) + acao + ";" + FIM)
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return executar


def test_baixar_dois_cliques_um_download(rodar):
    r = rodar(OK_CSV, "await Promise.all([baixar(CAMINHO, b1), baixar(CAMINHO, b2)])")
    assert r["fetches"] == 1 and r["cliques"] == 1
    assert r["download"] == "sinan_DENG_2020-2024.csv"


def test_baixar_desabilita_todos_os_controles_durante(rodar):
    r = rodar(PENDENTE, "baixar(CAMINHO, b1); await 0")
    assert all(b["disabled"] and b["ariaBusy"] == "true" for b in r["botoes"])
    assert "Preparando o arquivo..." in r["botoes"][0]["innerHTML"]
    assert 'aria-live="polite"' in r["botoes"][0]["innerHTML"]


def test_baixar_restaura_e_libera_url(rodar):
    r = rodar(OK_CSV, "await baixar(CAMINHO, b1)")
    assert r["revogados"] == 1
    assert all(not b["disabled"] and b["ariaBusy"] is None and b["innerHTML"] == "ORIGINAL" for b in r["botoes"])


@pytest.mark.parametrize("status,erro", [(403, "Disponível só no painel instalado"), (400, "Agravo inválido")])
def test_baixar_erro_http(rodar, status, erro):
    r = rodar({"status": status, "json": {"erro": erro}}, "await baixar(CAMINHO, b1)")
    assert r["aviso"] == f"Não foi possível preparar o arquivo: {erro}"
    assert r["cliques"] == 0
    assert all(not b["disabled"] and b["innerHTML"] == "ORIGINAL" for b in r["botoes"])


def test_baixar_erro_500_sem_mensagem(rodar):
    r = rodar({"status": 500, "json": None}, "await baixar(CAMINHO, b1)")
    assert r["aviso"] == "O servidor encontrou um erro ao preparar a exportação."


def test_baixar_erro_de_rede(rodar):
    r = rodar(REJEITA, "await baixar(CAMINHO, b1)")
    assert r["aviso"] == "Não foi possível conectar ao servidor."
    assert all(not b["disabled"] for b in r["botoes"])


def test_baixar_depois_de_erro_libera_novo_pedido(rodar):
    r = rodar(REJEITA, "await baixar(CAMINHO, b1); await baixar(CAMINHO, b1)")
    assert r["fetches"] == 2


def test_baixar_limpa_aviso_antigo(rodar):
    r = rodar(OK_CSV, "await baixar(CAMINHO, b1)", aviso_inicial="erro anterior")
    assert r["aviso"] == ""


def test_baixar_conexao_cai_durante_o_corpo(rodar):
    # fetch resolve com os cabeçalhos e a leitura do corpo falha: a mensagem continua em português
    r = rodar({"status": 200, "corpoFalha": True}, "await baixar(CAMINHO, b1)")
    assert r["aviso"] == "A conexão caiu enquanto o arquivo era baixado. Tente de novo."
    assert r["cliques"] == 0
    assert all(not b["disabled"] and b["innerHTML"] == "ORIGINAL" for b in r["botoes"])
