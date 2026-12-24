"""Tela "Sobre os autores" no navegador de verdade (Playwright com o Chrome instalado)."""

import pytest

from tests.test_primeira_tela import endereco, navegador  # noqa: F401

TITULOS = ["Iniciativa e Cooperação", "Importante", "Grupo de Pesquisa PRISM (UFRR)",
           "Núcleo de Telessaúde da UFRR", "Contato", "Código Aberto & Comunidade"]
SEM_COPIA = 'Object.defineProperty(navigator, "clipboard", { value: undefined })'


@pytest.fixture
def abrir_autores(navegador, endereco):  # noqa: F811
    """Abre a tela e espera os logos. ``meta`` troca campos de /api/meta; ``sem_copia`` tira a área de transferência."""
    contextos = []

    def _abrir(largura=1440, tema="light", meta=None, sem_copia=False):
        ctx = navegador.new_context(viewport={"width": largura, "height": 900})
        contextos.append(ctx)
        pg = ctx.new_page()
        pg.erros = []
        pg.on("pageerror", lambda e: pg.erros.append(str(e)))
        pg.on("console", lambda m: pg.erros.append(m.text) if m.type == "error" else None)
        if meta:
            def trocar(rota):
                r = rota.fetch()
                rota.fulfill(response=r, json={**r.json(), **meta})
            pg.route("**/api/meta", trocar)
        if sem_copia:
            pg.add_init_script(SEM_COPIA)
        pg.goto(f"{endereco}/?tema={tema}#/sobre-os-autores")
        pg.wait_for_selector(".autores", timeout=20000)
        pg.wait_for_function("[...document.querySelectorAll('.autores-logo')].every((i) => i.complete)")
        return pg

    yield _abrir
    for c in contextos:
        c.close()


def test_blocos_na_ordem(abrir_autores):
    pg = abrir_autores()
    assert pg.locator("h1").all_inner_texts() == ["Sobre os autores e contato"]
    assert pg.locator(".autores h2").all_inner_texts() == TITULOS
    assert pg.erros == []


def test_menu_marca_a_tela(abrir_autores):
    assert abrir_autores().locator('.nav-item[aria-current="page"]').all_inner_texts() == ["Sobre os autores"]


def test_links(abrir_autores):
    pg = abrir_autores()
    externos = pg.locator('.autores a[target="_blank"]')
    assert [a.get_attribute("href") for a in externos.all()] == [
        "https://github.com/Rosialdo/Dashboard-SINAN", "https://prism.ufrr.br", "https://telessaude.ufrr.br"]
    assert {a.get_attribute("rel") for a in externos.all()} == {"noopener noreferrer"}
    assert pg.get_by_role("link", name="Enviar mensagem").get_attribute("href") == "mailto:prismufrr@gmail.com"
    assert pg.locator(".migalha a").get_attribute("href").startswith("#/visao-geral")


def test_logos_carregam(abrir_autores):
    logos = abrir_autores().locator(".autores-logo")
    assert logos.count() == 2
    for logo in logos.all():
        assert logo.evaluate("(i) => i.naturalWidth") > 0
        assert logo.get_attribute("alt")


def test_aviso_e_nota(abrir_autores):
    assert abrir_autores().get_attribute(".autores-aviso", "role") == "note"


@pytest.mark.parametrize("meta", [
    {"agravos": []},
    {"publico": True, "telas_ocultas": ["dados", "atualizar", "tabulacao"]},
], ids=["sem-dados", "publicado"])
def test_abre_sem_dados_e_no_site_publicado(abrir_autores, meta):
    pg = abrir_autores(meta=meta)
    assert pg.locator(".autores h2").all_inner_texts() == TITULOS
    assert pg.locator("#nav .nav-item", has_text="Sobre os autores").count() == 1
    assert pg.erros == []
