"""Preparação da impressão (web/js/componentes/impressao.js), rodada com o node.

graficos.js é trocado por um falso, com redesenho que demora ou falha, para conferir o comportamento.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

FONTE = Path(__file__).parents[1] / "web/js/componentes/impressao.js"
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")

GRAFICOS_FALSO = """
export const conta = { redesenhos: 0 };
export let falhar = false;
export const quebrar = () => { falhar = true; };
export async function redesenhar() {
  conta.redesenhos++;
  await new Promise((r) => setTimeout(r, 20));
  if (falhar) throw new Error("Plotly falhou");
}
export async function redimensionarGraficos() {}
"""


@pytest.fixture(scope="module")
def pasta(tmp_path_factory):
    p = tmp_path_factory.mktemp("js")
    (p / "package.json").write_text('{"type": "module"}', encoding="utf-8")
    shutil.copy(FONTE, p / "impressao.js")
    (p / "graficos.js").write_text(GRAFICOS_FALSO, encoding="utf-8")
    return p


@pytest.fixture
def rodar(pasta):
    def executar(acao: str):
        codigo = f"""
const classes = new Set(), estado = {{ impressoes: [] }};
globalThis.document = {{ documentElement: {{ dataset: {{ theme: "dark" }},
  classList: {{ add: (c) => classes.add(c), remove: (c) => classes.delete(c) }} }} }};
globalThis.window = {{ print: () => estado.impressoes.push(document.documentElement.dataset.theme) }};
const g = await import({json.dumps((pasta / "graficos.js").as_uri())});
const m = await import({json.dumps((pasta / "impressao.js").as_uri())});
{acao};
console.log(JSON.stringify({{ ...estado, tema: document.documentElement.dataset.theme, classes: [...classes] }}));
"""
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return executar


def test_imprimir_prepara_antes(rodar):
    r = rodar("await m.imprimir()")
    assert r["impressoes"] == ["light"] and r["classes"] == ["imprimindo"]


def test_clique_duplo_imprime_uma_vez_e_preparado(rodar):
    r = rodar("await Promise.all([m.imprimir(), m.imprimir()])")
    assert r["impressoes"] == ["light"]


def test_falha_no_redesenho_volta_a_tela_como_estava(rodar):
    r = rodar("g.quebrar(); await m.imprimir()")
    assert r["impressoes"] == [] and r["tema"] == "dark" and r["classes"] == []


def test_restaurar_volta_o_tema(rodar):
    r = rodar("await m.imprimir(); await m.restaurarImpressao()")
    assert r["tema"] == "dark" and r["classes"] == []
