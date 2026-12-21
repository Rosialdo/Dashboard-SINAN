"""Tabela de dados de cada gráfico (web/js/nucleo/tabela-grafico.js), rodada com o node como o test_faixas_js.py.

É a alternativa em texto dos gráficos para quem usa leitor de tela: os números precisam ser os do gráfico.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).parents[1]
FONTE = RAIZ / "web/js/nucleo/tabela-grafico.js"
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")


@pytest.fixture(scope="module")
def js(tmp_path_factory):
    destino = tmp_path_factory.mktemp("js") / "tabela-grafico.mjs"
    destino.write_text(FONTE.read_text(encoding="utf-8"), encoding="utf-8")

    def rodar(expr: str):
        codigo = f'import {{ dadosDaTabela }} from "{destino.as_uri()}"; console.log(JSON.stringify({expr}));'
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return rodar


def test_modulo_nao_importa_nada():
    assert not re.search(r"^\s*import\b", FONTE.read_text(encoding="utf-8"), re.M)


def test_vertical_simples(js):
    assert js('dadosDaTabela([{name:"Casos",x:["2023","2024"],y:[5,0]}])') == \
        {"categorias": ["2023", "2024"], "series": [{"nome": "Casos", "valores": [5, 0]}]}  # zero preservado


def test_horizontal_usa_customdata(js):
    # pirâmide: x negativo para o masculino, customdata com o número de verdade
    r = js('dadosDaTabela([{name:"Masculino",orientation:"h",y:["0-4","5-9"],x:[-3,-1],customdata:[3,1]},'
           '{name:"Feminino",orientation:"h",y:["0-4","5-9"],x:[2,4],customdata:[2,4]}])')
    assert r == {"categorias": ["0-4", "5-9"], "series": [{"nome": "Masculino", "valores": [3, 1]},
                                                           {"nome": "Feminino", "valores": [2, 4]}]}


def test_texto_mantem_ordem_e_numero_ordena(js):
    assert js('dadosDaTabela([{name:"A",x:["b","a"],y:[1,2]}]).categorias') == ["b", "a"]
    assert js('dadosDaTabela([{name:"A",x:[3,1],y:[1,2]}]).categorias') == [1, 3]


def test_categoria_repetida_vira_uma_linha(js):
    assert js('dadosDaTabela([{name:"A",x:[1,2],y:[1,2]},{name:"B",x:[2,1],y:[5,6]}])') == \
        {"categorias": [1, 2], "series": [{"nome": "A", "valores": [1, 2]}, {"nome": "B", "valores": [6, 5]}]}


def test_curva_semanal_no_formato_de_visao_js(js):
    # faixa (q1 sem nome, q3 "Faixa histórica" com texto), mediana e dois anos com semanas diferentes
    r = js('dadosDaTabela(['
           '{x:[1,2,3],y:[0,1,1]},'
           '{name:"Faixa histórica",x:[1,2,3],y:[2,3,4],customdata:["0,0 a 2,0","1,0 a 3,0","1,0 a 4,0"]},'
           '{name:"Mediana",x:[1,2,3],y:[1,2,2]},'
           '{name:"2025",x:[1,2,3],y:[4,0,6]},'
           '{name:"2026",x:[1,2],y:[7,8]}])')
    assert r["categorias"] == [1, 2, 3]
    assert [s["nome"] for s in r["series"]] == ["Faixa histórica", "Mediana", "2025", "2026"]
    assert r["series"][0]["valores"][1] == "1,0 a 3,0"
    assert r["series"][3]["valores"] == [7, 8, None]  # semana que ainda não chegou: sem dado, não zero


def test_vazio(js):
    assert js("dadosDaTabela([])") == {"categorias": [], "series": []}


def test_limites_dao_zero_ate_a_semana_encerrada_e_sem_dado_depois(js):
    # a consulta semanal só devolve semanas com casos; o servidor diz até que semana cada ano está completo
    r = js('dadosDaTabela([{name:"2025",x:[1,3],y:[4,6]},{name:"2026",x:[1,2],y:[7,8]}], {limites:{"2025":4,"2026":3}})')
    assert r["categorias"] == [1, 2, 3, 4]
    assert r["series"][0]["valores"] == [4, 0, 6, 0]  # ano encerrado: as últimas semanas sem casos são zero
    assert r["series"][1]["valores"] == [7, 8, 0, None]  # semana 4 de 2026 ainda não chegou


def test_sem_limite_a_falta_fica_sem_dado(js):
    # faixa histórica e ano sem os arquivos baixados não recebem zero
    r = js('dadosDaTabela([{name:"F",x:[1,3],y:[1,1],customdata:["a","b"]},{name:"2024",x:[2],y:[5]}], {limites:{}})')
    assert r["categorias"] == [1, 2, 3]
    assert r["series"][0]["valores"] == ["a", None, "b"]
    assert r["series"][1]["valores"] == [None, 5, None]


def test_limites_sem_faixa_mostram_o_ano_inteiro(js):
    # uma série só, com lacunas (sem faixa histórica): da semana 1 à última do ano
    r = js('dadosDaTabela([{name:"2024",x:[3,5],y:[1,2]}], {limites:{"2024":52}})')
    assert r["categorias"] == list(range(1, 53))
    v = r["series"][0]["valores"]
    assert v[:5] == [0, 0, 1, 0, 2] and v[51] == 0


def test_inicio_corta_as_semanas_antes_do_intervalo(js):
    # filtro de semanas 10 a 20: antes da 10 é fora do recorte, não zero
    r = js('dadosDaTabela([{name:"2024",x:[12,14],y:[1,2]}], {limites:{"2024":20}, inicio:10})')
    assert r["categorias"] == list(range(10, 21))
    assert r["series"][0]["valores"][:5] == [0, 0, 1, 0, 2]
