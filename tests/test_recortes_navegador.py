"""Bloco "Pessoas indígenas, imigrantes e infecção fora do Brasil" da tela de perfil, no navegador (ISSUES #51 e #116)."""

import pytest

from tests.test_favoritos_navegador import publicado  # noqa: F401
from tests.test_primeira_tela import CELULAR, NOTEBOOK, abrir, endereco, navegador, sem_rolagem_lateral  # noqa: F401
from tests.test_recortes import FICHAS, IMIGRANTE, PACARAIMA, _gravar, raiz  # noqa: F401


@pytest.fixture
def perfil(raiz, abrir):  # noqa: F811
    """Abre o perfil com as fichas inventadas (ou sem alguns campos)."""
    def _abrir(tamanho=NOTEBOOK, sem=(), filtros="", agravo="DENG", ano=2024, imigrante=None):
        _gravar(raiz, FICHAS, sem=sem, agravo=agravo, ano=ano, imigrante=imigrante)
        pg = abrir(f"perfil?agravo={agravo}&ini={ano}&fim={ano}&contagem=confirmados" + filtros, tamanho)
        pg.wait_for_selector("#b-raca .barras")
        return pg
    return _abrir


def test_bloco_com_total_municipios_e_paises(perfil):
    pg = perfil()
    texto = pg.inner_text("#recortes")
    assert "50,0% (3 de 6) dos casos confirmados com raça/cor informada são de pessoas indígenas" in texto
    assert "Raça/cor não informada: 2 de 8" in texto and "País não informado: 4 de 8" in texto
    assert "GUIANA" in texto and "VENEZUELA" in texto and "não são contadas como infecção no Brasil" in texto
    assert "nomes dos países são os da tabela do TabNet" in texto
    assert "Casos em migrantes" in texto and "Taxa de casos entre indígenas" in texto
    assert "sem casos" in pg.locator("#recortes tbody tr", has_text="Bonfim").inner_text()


def test_cidades_na_fronteira_destacadas_por_texto(perfil):
    pg = perfil()
    linhas = pg.locator("#recortes tbody tr", has_text="Cidade na fronteira")
    assert sorted(t.split("\n")[0].split("Cidade")[0].strip() for t in linhas.locator("th").all_inner_texts()) == [
        "Bonfim (RR)", "Pacaraima (RR)"]


def test_acompanha_o_filtro_de_municipio_e_de_notificacao(perfil):
    pg = perfil(filtros=f"&local=not&mun={PACARAIMA}")
    assert "por município de notificação" in pg.text_content("#recortes")
    assert "33,3%" not in pg.inner_text("#recortes") and "50,0% (1 de 2)" in pg.inner_text("#recortes")


def test_doenca_sem_o_campo_nao_mostra_zero(perfil):
    pg = perfil(sem=("CS_RACA", "COPAISINF"))
    assert pg.locator("#recortes p", has_text="Esta informação não existe na ficha desta doença").count() == 3
    assert pg.locator("#recortes table").count() == 0


def test_imigrantes_na_tuberculose(perfil):
    pg = perfil(agravo="TUBE", imigrante=IMIGRANTE)
    texto = pg.inner_text("#recorte-imigrantes")
    assert "40,0% (2 de 5) dos casos com a pergunta respondida são de pessoas imigrantes" in texto
    assert "Sem resposta: 4 de 9 casos" in texto and "antes de 2015" not in texto


def test_imigrantes_com_poucas_respostas_nao_mostra_percentual(perfil):
    pg = perfil(agravo="TUBE", ano=2012, imigrante=["2", "2"] + ["0"] * 7)
    texto = pg.inner_text("#recorte-imigrantes")
    assert "%" not in texto and "0 de 2 casos com a pergunta respondida" in texto
    assert "Sem resposta: 7 de 9 casos" in texto and "antes de 2015" in texto


def test_imigrantes_sem_nenhuma_resposta(perfil):
    texto = perfil(agravo="TUBE", imigrante=["0"] * 9).inner_text("#recorte-imigrantes")
    assert "Não há casos com a pergunta respondida nestes filtros" in texto and "%" not in texto


def test_imigrantes_em_doenca_sem_a_pergunta(perfil):
    pg = perfil(CELULAR)
    assert "Esta informação não existe na ficha desta doença" in pg.inner_text("#recorte-imigrantes")
    assert "só a ficha da tuberculose" in pg.inner_text("#recortes")
    assert sem_rolagem_lateral(pg)


def test_cabe_no_celular_e_rola_pelo_teclado(perfil):
    pg = perfil(CELULAR)
    assert pg.locator("#recortes .tabela-wrap").count() == 2
    assert sem_rolagem_lateral(pg)
    for caixa in pg.locator("#recortes .tabela-wrap").all():
        assert caixa.evaluate("e => e.scrollWidth <= e.clientWidth")
        assert caixa.get_attribute("tabindex") == "0" and caixa.get_attribute("aria-label")
    caixa_mun = pg.locator("#recortes .tabela-wrap").first
    caixa_mun.focus()
    pg.keyboard.press("End")
    pg.wait_for_function('document.querySelector("#recortes .tabela-wrap").scrollTop > 0')
    assert pg.locator("#recortes tbody th[scope=row]").count() == pg.locator("#recortes tbody tr").count()


def test_publicado_nao_mostra_o_bloco(publicado, perfil):  # noqa: F811
    pg = perfil()
    assert pg.locator("#recortes").count() == 0
    assert "indígenas" not in pg.inner_text("#pagina")
