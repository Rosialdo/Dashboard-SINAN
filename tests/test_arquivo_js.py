"""Nomes de arquivo baixados e salvos pelo painel (web/js/nucleo/arquivo.js), rodado com o node.

O módulo é copiado para um .mjs, como em test_variacao_js.py.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).parents[1]
FONTE = RAIZ / "web/js/nucleo/arquivo.js"
# sem node, pula; na integração contínua (CI definida), falha, para os nomes não ficarem sem teste
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")


@pytest.fixture(scope="module")
def mod(tmp_path_factory):
    destino = tmp_path_factory.mktemp("js") / "arquivo.mjs"
    destino.write_text(FONTE.read_text(encoding="utf-8"), encoding="utf-8")
    return destino.as_uri()


@pytest.fixture
def js(mod):
    def rodar(expr: str):
        codigo = (f'import * as m from "{mod}"; const {{ nomeDoAnexo, nomeDaImagem, quebrarLinhas }} = m; '
                  f'console.log(JSON.stringify({expr}));')
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return rodar


def test_modulo_nao_importa_nada():
    # o teste roda o arquivo sozinho no node: um import (DOM, util.js) o quebraria
    assert not re.search(r"^\s*import\b", FONTE.read_text(encoding="utf-8"), re.M)


def test_nome_do_anexo_entre_aspas(js):
    assert js('nomeDoAnexo(\'attachment; filename="sinan_DENG_2020-2024.csv"\', "x")') == "sinan_DENG_2020-2024.csv"


@pytest.mark.parametrize("nome", ["sinan_DENG_2020-2024.xlsx", "sinan_DENG_2020-2024.csv",
                                  "sinan_DENG_2020-2024_completo.csv", "sinan_DENG_2020-2024_municipios.csv"])
def test_nome_do_anexo_quatro_formatos(js, nome):
    assert js(f'nomeDoAnexo(\'attachment; filename="{nome}"\', "x")') == nome


def test_nome_do_anexo_sem_cabecalho(js):
    assert js('nomeDoAnexo(null, "exportacao.csv")') == "exportacao.csv"
    assert js('nomeDoAnexo("attachment", "exportacao.csv")') == "exportacao.csv"


def test_nome_da_imagem(js):
    assert js('nomeDaImagem("Casos por semana epidemiológica", "Dengue · Roraima (RR) · 2020 a 2024")') \
        == "casos-por-semana-epidemiologica-dengue-roraima-rr-2020-a-2024.png"


def test_nome_da_imagem_vazio(js):
    assert js('nomeDaImagem("", "")') == "grafico.png"


def test_nome_da_imagem_limita_tamanho(js):
    nome = js('nomeDaImagem("a".repeat(300), "")')
    assert len(nome) <= 124 and nome.endswith(".png")  # 120 + ".png"


def test_quebrar_linhas_texto_curto_fica_inteiro(js):
    assert js('quebrarLinhas("Dengue · Roraima", 40)') == ["Dengue · Roraima"]


def test_quebrar_linhas_respeita_o_limite_sem_perder_palavras(js):
    texto = "Dengue · Roraima (RR) · 2020 a 2024 · Casos notificados · Por município de residência · " \
            "Sexo: Masculino, Feminino · Faixa etária: 0-4, 5-9, 10-14, 15-19, 20-39, 40-59 anos"
    linhas = js(f'quebrarLinhas({json.dumps(texto)}, 50)')
    assert len(linhas) > 1 and all(len(linha) <= 50 for linha in linhas)
    assert " ".join(linhas).split() == texto.split()


def test_quebrar_linhas_palavra_maior_que_o_limite(js):
    assert js('quebrarLinhas("abc " + "x".repeat(30), 10)') == ["abc", "x" * 30]
