"""Tela "Sobre os autores" no navegador de verdade (Playwright com o Chrome instalado)."""

import pytest

from tests.test_primeira_tela import endereco, navegador, sem_rolagem_lateral  # noqa: F401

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
        "https://github.com/Rosialdo/Dashboard-SINAN", "https://prismrr.com.br", "https://telessaude.ufrr.br"]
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


# ---------------------------------------------------------------- botões de copiar

def _rotulo(pg, alvo):
    return pg.inner_text(f'[data-copiar="{alvo}"] span')


def test_copia_link_e_email(abrir_autores):
    pg = abrir_autores()
    pg.context.grant_permissions(["clipboard-read", "clipboard-write"])
    for alvo, rotulo, texto in (("link", "Copiar link", pg.url), ("email", "Copiar e-mail", "prismufrr@gmail.com")):
        pg.click(f'[data-copiar="{alvo}"]')
        pg.wait_for_function("(a) => document.querySelector(`[data-copiar=\"${a}\"] span`).textContent === 'Copiado!'", arg=alvo)
        assert pg.evaluate("navigator.clipboard.readText()") == texto
        pg.wait_for_timeout(2300)
        assert _rotulo(pg, alvo) == rotulo


def test_dois_cliques_voltam_ao_rotulo(abrir_autores):
    pg = abrir_autores()
    pg.context.grant_permissions(["clipboard-read", "clipboard-write"])
    pg.click('[data-copiar="email"]')
    pg.wait_for_timeout(1500)
    pg.click('[data-copiar="email"]')
    pg.wait_for_timeout(1000)
    assert _rotulo(pg, "email") == "Copiado!"  # o primeiro clique não apaga o aviso do segundo
    pg.wait_for_timeout(1500)
    assert _rotulo(pg, "email") == "Copiar e-mail"


def test_falha_ao_copiar(abrir_autores):
    pg = abrir_autores(sem_copia=True)
    for alvo, rotulo in (("link", "Copiar link"), ("email", "Copiar e-mail")):
        pg.click(f'[data-copiar="{alvo}"]')
        assert _rotulo(pg, alvo) == "Não foi possível copiar"
        pg.wait_for_timeout(2300)
        assert _rotulo(pg, alvo) == rotulo
    assert pg.erros == []


# ---------------------------------------------------------------- visual

def _caixas(pg, seletor):
    return [e.bounding_box() for e in pg.locator(seletor).all()]


@pytest.mark.parametrize("largura", [320, 768, 1024, 1440])
@pytest.mark.parametrize("tema", ["light", "dark"])
def test_sem_rolagem_lateral(abrir_autores, largura, tema):
    pg = abrir_autores(largura, tema, sem_copia=True)
    assert sem_rolagem_lateral(pg)
    pg.click('[data-copiar="email"]')  # a mensagem de falha é mais longa que o rótulo
    assert _rotulo(pg, "email") == "Não foi possível copiar"
    assert sem_rolagem_lateral(pg)
    # nada passa da borda do cartão, o que a rolagem da página nem sempre denuncia
    assert pg.evaluate("""() => [...document.querySelectorAll('.autores .card *')].every((e) =>
      e.getBoundingClientRect().right <= e.closest('.card').getBoundingClientRect().right + 0.5)""")


@pytest.mark.parametrize("largura", [320, 768, 1024, 1440])
def test_colunas(abrir_autores, largura):
    a, b = _caixas(abrir_autores(largura), ".autores-inst")
    if largura >= 1024:
        assert a["y"] == b["y"] and a["height"] == b["height"] and a["width"] == b["width"]
    else:
        assert b["y"] >= a["y"] + a["height"]


def test_botoes_do_topo_lado_a_lado(abrir_autores):
    a, b = _caixas(abrir_autores(), ".cabecalho-acoes .btn")
    assert a["y"] == b["y"]


@pytest.mark.parametrize("largura", [320, 1440])
def test_logo_acima_do_texto_no_celular(abrir_autores, largura):
    pg = abrir_autores(largura)
    for logo, titulo in zip(_caixas(pg, ".autores-logo"), _caixas(pg, ".autores-inst h2"), strict=True):
        if largura == 320:
            assert logo["y"] + logo["height"] <= titulo["y"]
        else:
            assert logo["x"] + logo["width"] <= titulo["x"]


def test_logo_com_base_clara_no_escuro(abrir_autores):
    pg = abrir_autores(tema="dark")
    fundos = pg.evaluate("[...document.querySelectorAll('.autores-logo')].map((i) => getComputedStyle(i).backgroundColor)")
    assert fundos == ["rgb(255, 255, 255)"] * 2


def test_email_em_uma_linha_no_celular(abrir_autores):
    assert _caixas(abrir_autores(320), ".autores-email")[0]["height"] < 30
