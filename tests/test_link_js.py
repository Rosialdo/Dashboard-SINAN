"""Link com os filtros (web/js/nucleo/link.js), rodado com o node.

O módulo é copiado para um .mjs: sem package.json com "type": "module", o Node anterior
ao 22.7 leria o .js como CommonJS e quebraria.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).parents[1]
FONTE = RAIZ / "web/js/nucleo/link.js"
# sem node, pula; na integração contínua (CI definida), falha, para o link não ficar sem teste
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")

VAZIOS = {"agravo": "", "ini": None, "fim": None, "local": "res", "contagem": "confirmados",
          "mun": [], "sexo": [], "faixa": [], "ufs": [], "semini": None, "semfim": None, "reg": "",
          "_todasEscolhida": False}


@pytest.fixture(scope="module")
def mod(tmp_path_factory):
    destino = tmp_path_factory.mktemp("js") / "link.mjs"
    destino.write_text(FONTE.read_text(encoding="utf-8"), encoding="utf-8")
    return destino.as_uri()


@pytest.fixture
def js(mod):
    def rodar(expr: str):
        codigo = f'import {{ lerLink, listaMun, montarLink }} from "{mod}"; console.log(JSON.stringify({expr}));'
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return rodar


def test_modulo_nao_importa_nada():
    # o teste roda o arquivo sozinho no node: um import (DOM, estado.js) o quebraria
    assert not re.search(r"^\s*import\b", FONTE.read_text(encoding="utf-8"), re.M)


def test_ida_e_volta(js):
    # "<1" e "80+" são faixas reais (sinan/processar.py FAIXAS) com caracteres que dão problema na URL
    f = {"agravo": "DENG", "ini": 2023, "fim": 2024, "local": "not", "contagem": "provaveis",
         "mun": ["140010", "140005"], "sexo": ["Feminino"], "faixa": ["<1", "80+"], "ufs": ["RR", "AM"],
         "semini": 1, "semfim": 20, "reg": "14001"}
    link = js(f"montarLink('mapa', {json.dumps(f)})")
    assert "ufs=RR,AM" in link and "mun=140010,140005" in link and "reg=14001" in link
    assert js(f"lerLink({json.dumps(link)})") == {"pagina": "mapa", "filtros": {**f, "_todasEscolhida": False}}


def test_vazios_ficam_de_fora(js):
    f = {"agravo": "DENG", "ini": 2024, "fim": 2024, "local": "res", "contagem": "confirmados",
         "mun": [], "sexo": [], "faixa": [], "ufs": [], "reg": "", "_todasEscolhida": False}
    assert js(f"montarLink('perfil', {json.dumps(f)})") == \
        "#/perfil?agravo=DENG&ini=2024&fim=2024&local=res&contagem=confirmados"
    assert js("montarLink('mapa', {agravo: '', ini: null, fim: null, mun: '', sexo: []})") == "#/mapa"


def test_sem_query(js):
    assert js("lerLink('#/mapa')") == {"pagina": "mapa", "filtros": {}}
    assert js("lerLink('')") == {"pagina": "", "filtros": {}}


def test_link_substitui_o_recorte_inteiro(js):
    # chaves ausentes num link valem como vazias: não sobra período/município guardado no navegador
    assert js("lerLink('#/xyz?agravo=DENG')") == {"pagina": "xyz", "filtros": {**VAZIOS, "agravo": "DENG"}}


def test_valores_invalidos_sao_ignorados(js):
    r = js("lerLink('#/mapa?agravo=x%3Cb%3E&ini=abc&fim=20245&local=x&contagem=xyz&mun=1a&reg=1"
           "&sexo=%3Cscript%3E,Masculino&ufs=,RR,&outra=1')")
    assert r["filtros"] == {**VAZIOS, "sexo": ["Masculino"], "ufs": ["RR"]}


def test_todas_marca_escolha(js):
    assert js("lerLink('#/visao-geral?contagem=todas')")["filtros"] == \
        {**VAZIOS, "contagem": "todas", "_todasEscolhida": True}


def test_todas_forcada_fica_fora_do_link(js):
    # ACBI tem todos_casos: "todas" foi posto por normalizarFiltros, não escolhido
    assert js("montarLink('mapa', {agravo: 'ACBI', contagem: 'todas', _todasEscolhida: false})") == "#/mapa?agravo=ACBI"


def test_todas_escolhida_vai_no_link(js):
    assert js("montarLink('mapa', {agravo: 'DENG', contagem: 'todas', _todasEscolhida: true})") == \
        "#/mapa?agravo=DENG&contagem=todas"


def test_link_antigo_com_um_municipio(js):
    # antes da N18 o link levava um município só, em texto
    assert js("lerLink('#/mapa?mun=140010')")["filtros"]["mun"] == ["140010"]


def test_lista_de_municipios(js):
    # filtro guardado no navegador antes da N18: texto com um código
    assert js('listaMun("140010")') == ["140010"]
    assert js('listaMun("")') == [] and js("listaMun(undefined)") == []
    assert js('listaMun(["140010", "x", "", "140005"])') == ["140010", "140005"]
    assert js('listaMun("140010,140005")') == ["140010", "140005"]


def test_municipio_repetido_conta_uma_vez(js):
    assert js("lerLink('#/mapa?mun=140010,140010')")["filtros"]["mun"] == ["140010"]


def test_semanas_fora_de_1_a_53_sao_ignoradas(js):
    assert js("lerLink('#/mapa?semini=0&semfim=54')")["filtros"] == VAZIOS
    assert js("lerLink('#/mapa?semini=abc&semfim=1.5')")["filtros"] == VAZIOS
    assert js("lerLink('#/mapa?semini=53&semfim=1')")["filtros"] == {**VAZIOS, "semini": 53, "semfim": 1}
