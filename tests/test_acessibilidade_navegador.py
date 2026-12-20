"""Teclado e leitor de tela (N10, ISSUE #39), no navegador de verdade: Playwright com o Chrome instalado.

Reaproveita o servidor e o navegador de test_primeira_tela.py (sem Chrome, pula; com CI definida, falha).
A amostra tem SP: a lista de municípios do mapa passa de 600 nomes.
"""

from test_primeira_tela import NOTEBOOK, abrir, endereco, navegador  # noqa: F401 (fixtures)

DICA_ABERTA = 'getComputedStyle(document.querySelector("#tooltip")).display === "block"'


def test_link_de_pular_leva_ao_conteudo_sem_trocar_de_tela(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    antes = pg.evaluate("location.hash")
    pg.keyboard.press("Tab")
    assert pg.evaluate('document.activeElement.className') == "pular"
    pg.keyboard.press("Enter")
    assert pg.evaluate("document.activeElement.id") == "pagina"
    assert pg.evaluate("location.hash") == antes


def test_dica_abre_com_foco_fecha_com_esc_e_aceita_o_mouse(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    pg.focus("#kpis .info")
    assert pg.evaluate(DICA_ABERTA)
    pg.mouse.move(5, 640)  # mouse longe não fecha a dica aberta pelo teclado
    pg.wait_for_timeout(300)
    assert pg.evaluate(DICA_ABERTA)
    pg.keyboard.press("Escape")
    assert not pg.evaluate(DICA_ABERTA)
    assert pg.evaluate('document.activeElement.matches("#kpis .info")')  # Esc não tira o foco
    pg.evaluate("document.activeElement.blur()")
    pg.hover("#kpis .info")
    assert pg.evaluate(DICA_ABERTA)
    caixa = pg.locator("#tooltip").bounding_box()
    pg.mouse.move(caixa["x"] + 10, caixa["y"] + caixa["height"] / 2, steps=4)  # atravessa o vão até a dica
    pg.wait_for_timeout(300)
    assert pg.evaluate(DICA_ABERTA)
    pg.mouse.move(5, 640)
    pg.wait_for_timeout(300)
    assert not pg.evaluate(DICA_ABERTA)


def test_tabela_do_grafico_continua_aberta_ao_trocar_o_tema(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    pg.wait_for_selector("#g-semana-tabela table", state="attached")  # fechada, a tabela existe mas não aparece
    pg.click("#g-semana-tabela summary")
    pg.click('[data-tema="dark"]')
    pg.wait_for_timeout(800)
    assert pg.evaluate('document.querySelector("#g-semana-tabela").open')
    assert pg.locator("#g-semana-tabela").count() == 1
    assert pg.evaluate('document.querySelector("#g-semana").getAttribute("role")') == "img"
    cab = pg.locator("#g-semana-tabela thead th").all_inner_texts()
    assert cab[0] == "Semana epidemiológica"


def test_ordenar_e_escolher_municipio_so_com_teclado(abrir):  # noqa: F811
    pg = abrir("mapa", NOTEBOOK)
    pg.wait_for_selector("#tab-mun table")
    assert pg.locator("#tab-mun th[aria-sort]").count() == 1
    pg.focus('#tab-mun th[data-col="municipio"] button')
    pg.keyboard.press("Enter")
    assert pg.evaluate('document.activeElement.closest("th")?.dataset.col') == "municipio"
    assert pg.get_attribute('#tab-mun th[data-col="municipio"]', "aria-sort") == "ascending"
    assert pg.locator("#tab-mun th[aria-sort]").count() == 1
    assert "em ordem crescente" in pg.inner_text("#ordem-mun")
    # uma lista só, com centenas de municípios: escolher pela seta, sem passar por cada forma do mapa
    assert pg.locator("#sel-mun option").count() > 600
    pg.focus("#sel-mun")
    pg.keyboard.press("ArrowDown")
    escolhido = pg.evaluate('document.querySelector("#sel-mun").selectedOptions[0].textContent')
    assert pg.inner_text("#lateral h2") == escolhido.rsplit(" (", 1)[0]
    assert pg.locator("path.mun.sel").count() == 1
    assert pg.evaluate("document.activeElement.id") == "sel-mun"


def test_dica_do_mapa_nao_apaga_a_do_foco_e_fecha_com_esc(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    pg.focus("#kpis .info")
    texto_foco = pg.inner_text("#tooltip")
    # mesma instância do módulo que a página usa (mesmo endereço)
    pg.evaluate('import("/static/js/componentes/dica.js").then((m) => m.mostrarDica("<b>Município</b>", 50, 50))')
    pg.wait_for_timeout(300)  # o temporizador de saída do mouse não pode trazer a dica do foco por cima
    assert pg.inner_text("#tooltip") == "Município"
    pg.keyboard.press("Escape")  # 1.4.13: a dica do mapa também se dispensa
    assert not pg.evaluate(DICA_ABERTA)
    pg.evaluate('import("/static/js/componentes/dica.js")'
                '.then((m) => { m.mostrarDica("<b>Município</b>", 50, 50); m.esconderDica(); })')
    assert pg.evaluate(DICA_ABERTA) and pg.inner_text("#tooltip") == texto_foco  # o mouse saiu do mapa: volta a do foco


def test_esc_na_dica_do_mapa_vale_ate_trocar_de_municipio(abrir):  # noqa: F811
    # o mapa chama mostrarDica a cada movimento do mouse: o Esc não pode ser desfeito no mesmo município
    # (&#39; é o apóstrofo que o esc() põe em nomes como "Olho d'Água"; o navegador o reescreve no innerHTML)
    pg = abrir("visao-geral", NOTEBOOK)
    mostrar = 'import("/static/js/componentes/dica.js").then((m) => m.mostrarDica("<b>{}</b>&#39;", 50, 50))'
    pg.evaluate(mostrar.format("A"))
    pg.keyboard.press("Escape")
    pg.evaluate(mostrar.format("A"))
    assert not pg.evaluate(DICA_ABERTA)
    pg.evaluate(mostrar.format("B"))  # outro município: a dica volta
    assert pg.evaluate(DICA_ABERTA) and pg.inner_text("#tooltip") == "B'"
    pg.keyboard.press("Escape")
    pg.evaluate('import("/static/js/componentes/dica.js").then((m) => m.esconderDica())')  # o mouse saiu do município
    pg.evaluate(mostrar.format("B"))
    assert pg.evaluate(DICA_ABERTA)


def test_seta_na_lista_de_municipio_nao_apaga_a_escolha(abrir):  # noqa: F811
    # no Chrome e no Edge, a seta com a lista fechada já aplica a opção: com município escolhido,
    # ela só pode acrescentar outro município, nunca trocar a escolha por uma regional
    pg = abrir("mapa", NOTEBOOK)
    primeiro = pg.locator('#f-mun optgroup[label="Municípios"] option').first.get_attribute("value")
    antigo = pg.query_selector("#f-mun")
    pg.select_option("#f-mun", primeiro)
    pg.wait_for_function("el => !el.isConnected", arg=antigo)
    assert pg.locator("#f-mun optgroup").count() == 0  # sem regionais enquanto há município escolhido
    pg.focus("#f-mun")
    antigo = pg.query_selector("#f-mun")
    pg.keyboard.press("ArrowDown")
    pg.wait_for_function("el => !el.isConnected", arg=antigo)
    escolhidos = pg.locator("[data-tirar-mun]")
    assert escolhidos.count() == 2 and escolhidos.first.get_attribute("data-tirar-mun") == primeiro
    assert "reg=" not in pg.url
    assert pg.evaluate("document.activeElement.id") == "f-mun"
    pg.wait_for_function('document.querySelector("#aviso-mun").textContent.includes("acrescentado ao filtro")')
    assert pg.get_attribute("#aviso-mun", "aria-live") == "polite"
    assert "2 municípios escolhidos" in pg.inner_text("#aviso-mun")
    antigo = pg.query_selector("#f-mun")
    pg.click("#limpar-mun")  # "Tirar todos" traz as regionais de volta
    pg.wait_for_function("el => !el.isConnected", arg=antigo)
    assert pg.locator('#f-mun optgroup[label="Regionais de saúde"]').count() == 1
