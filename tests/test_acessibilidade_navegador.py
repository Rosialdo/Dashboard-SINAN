"""Teclado e leitor de tela (N10, ISSUE #39), no navegador de verdade: Playwright com o Chrome instalado.

Reaproveita o servidor e o navegador de test_primeira_tela.py (sem Chrome, pula; com CI definida, falha).
A amostra tem SP: a lista de municípios do mapa passa de 600 nomes.
"""

from urllib.parse import parse_qs, urlparse

from test_primeira_tela import NOTEBOOK, abrir, endereco, escolher, navegador  # noqa: F401 (fixtures)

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


# ---------------------------------------------------------------- N21 (ISSUE #42): clicar no gráfico para filtrar

def _abrir_piramide(abrir):  # noqa: F811
    pg = abrir("perfil", NOTEBOOK)
    pg.wait_for_selector("#g-pir .main-svg")
    pg.wait_for_selector("#g-pir-tabela .botao-filtro", state="attached")
    return pg


def _clicar_barra_com_casos(pg):
    """Clica no meio da maior barra feminina da pirâmide (o Plotly recebe o clique pela camada de arrasto)."""
    caixa = pg.evaluate("""() => {
      const barras = [...document.querySelectorAll("#g-pir .trace.bars")[1].querySelectorAll(".point path")];
      const r = barras.map((p) => p.getBoundingClientRect()).sort((a, b) => b.width - a.width)[0];
      return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
    }""")
    pg.mouse.click(caixa["x"], caixa["y"])
    pg.wait_for_selector("#desfazer-clique")


def test_clique_na_piramide_filtra_e_desfaz(abrir):  # noqa: F811
    pg = _abrir_piramide(abrir)
    assert "faixa=" not in pg.evaluate("location.hash")
    _clicar_barra_com_casos(pg)
    assert "faixa=" in pg.evaluate("location.hash")
    assert "Filtro aplicado: faixa etária de" in pg.inner_text(".filtro-clique")
    pg.click("#desfazer-clique")
    assert "faixa=" not in pg.evaluate("location.hash")
    assert pg.locator(".filtro-clique").count() == 0


def test_clique_do_mouse_e_anunciado_numa_regiao_viva_fixa(abrir):  # noqa: F811
    # o aviso nasce com a tela redesenhada, e leitores de tela não anunciam região viva que já nasce preenchida
    pg = _abrir_piramide(abrir)
    assert pg.get_attribute("#anuncio", "role") == "status"
    _clicar_barra_com_casos(pg)
    pg.wait_for_function('document.querySelector("#anuncio").textContent.startsWith("Filtro aplicado: faixa etária de")')
    assert pg.text_content("#anuncio") == pg.text_content("#texto-clique")
    assert pg.get_attribute(".filtro-clique", "role") is None  # senão o mesmo texto seria anunciado duas vezes
    pg.click("#desfazer-clique")
    pg.wait_for_selector(".filtro-clique", state="detached")
    assert pg.text_content("#anuncio") == ""  # quem ler a página até o fim não ouve um filtro que já saiu


def test_filtrar_pela_tabela_do_grafico_com_teclado(abrir):  # noqa: F811
    pg = _abrir_piramide(abrir)
    pg.click("#g-pir-tabela summary")
    botao = pg.locator("#g-pir-tabela .botao-filtro").first
    faixa = botao.inner_text()
    # o nome do botão é só o da linha (é o cabeçalho lido em cada célula); a ação vai na descrição
    assert botao.get_attribute("aria-label") is None
    descricao = pg.text_content(f'#{botao.get_attribute("aria-describedby")}')
    assert descricao == "Filtra o painel por faixa etária (anos)"
    botao.focus()
    pg.keyboard.press("Enter")
    pg.wait_for_selector("#desfazer-clique")
    assert f"faixa={faixa}" in pg.evaluate("decodeURIComponent(location.hash)")
    assert pg.evaluate("document.activeElement.id") == "desfazer-clique"
    assert pg.text_content("#anuncio") == ""  # o foco no Desfazer já lê o aviso pela descrição: não anuncia duas vezes
    pg.keyboard.press("Space")
    pg.wait_for_selector(".filtro-clique", state="detached")
    assert "faixa=" not in pg.evaluate("location.hash")
    assert pg.evaluate("document.activeElement.id") == "pagina"


def test_mudar_pela_barra_esconde_o_aviso(abrir):  # noqa: F811
    pg = _abrir_piramide(abrir)
    _clicar_barra_com_casos(pg)
    pg.click("#mais-btn")
    pg.click('[data-faixa][aria-pressed="true"]')  # tira pela barra a faixa que o clique pôs
    pg.wait_for_selector("#g-pir .main-svg")
    assert "faixa=" not in pg.evaluate("location.hash")
    assert pg.locator(".filtro-clique").count() == 0


def test_filtrar_municipio_pelo_mapa_mostra_aviso(abrir):  # noqa: F811
    pg = abrir("mapa", NOTEBOOK)
    pg.wait_for_selector("#sel-mun option:nth-child(2)", state="attached")
    pg.select_option("#sel-mun", index=1)
    pg.click("#ver-perfil")
    pg.wait_for_selector("#desfazer-clique")
    assert "mun=" in pg.evaluate("location.hash")
    assert "Filtro aplicado: município de" in pg.inner_text(".filtro-clique")
    assert pg.evaluate("document.activeElement.id") == "desfazer-clique"  # o painel lateral some no redesenho
    pg.click("#desfazer-clique")
    pg.wait_for_selector(".filtro-clique", state="detached")
    assert "mun=" not in pg.evaluate("location.hash")


def test_filtrar_municipio_pelo_mapa_com_regional_escolhida(abrir):  # noqa: F811
    # o município entra no lugar da regional (nunca os dois); o Desfazer volta à regional
    pg = abrir("mapa", NOTEBOOK)
    regional = pg.locator('#f-mun optgroup[label="Regionais de saúde"] option').first.get_attribute("value")
    escolher(pg, regional)
    pg.wait_for_selector("#sel-mun option:nth-child(2)", state="attached")
    cod = pg.eval_on_selector("#sel-mun", "el => el.options[1].value")
    pg.select_option("#sel-mun", cod)
    with pg.expect_request(lambda r: "/api/mapa?" in r.url) as pedido:
        pg.click("#ver-perfil")
    assert parse_qs(urlparse(pedido.value.url).query)["mun"] == [cod]
    pg.wait_for_selector("#desfazer-clique")
    assert f"mun={cod}" in pg.evaluate("location.hash") and "reg=" not in pg.evaluate("location.hash")
    pg.click("#desfazer-clique")
    pg.wait_for_selector(".filtro-clique", state="detached")
    assert f"reg={regional[2:]}" in pg.evaluate("location.hash") and "mun=" not in pg.evaluate("location.hash")


def test_clique_sem_mudanca_nao_cria_aviso(abrir):  # noqa: F811
    pg = _abrir_piramide(abrir)
    pg.click("#g-pir-tabela summary")
    faixa = pg.locator("#g-pir-tabela .botao-filtro").first.inner_text()
    pg.click("#mais-btn")
    pg.click(f'[data-faixa="{faixa}"]')  # a faixa escolhida pela barra
    pg.wait_for_selector("#g-pir-tabela .botao-filtro", state="attached")
    pg.click("#g-pir-tabela summary")
    pg.locator("#g-pir-tabela .botao-filtro").first.click()  # a mesma faixa pelo gráfico: nada muda
    pg.wait_for_timeout(300)
    assert pg.locator(".filtro-clique").count() == 0


def test_botao_da_tabela_filtra_depois_de_trocar_o_tema(abrir):  # noqa: F811
    pg = _abrir_piramide(abrir)
    pg.click('[data-tema="dark"]')
    pg.wait_for_timeout(800)  # o redesenho troca a tabela inteira
    pg.click("#g-pir-tabela summary")
    pg.locator("#g-pir-tabela .botao-filtro").first.focus()
    pg.keyboard.press("Enter")
    pg.wait_for_selector("#desfazer-clique")
    assert "faixa=" in pg.evaluate("location.hash")


def test_ano_com_um_ano_so_no_periodo_nao_filtra(abrir):  # noqa: F811
    # a amostra de teste só tem 2006: com um ano só no período, o gráfico por ano não oferece filtro
    pg = abrir("visao-geral", NOTEBOOK)
    pg.wait_for_selector("#g-ano-tabela table", state="attached")
    assert pg.locator("#g-ano-tabela .botao-filtro").count() == 0
    assert not pg.evaluate('document.querySelector("#g-ano").classList.contains("filtra")')


def test_clique_no_ano_filtra_o_periodo_com_ano_numero(abrir):  # noqa: F811
    # a amostra só tem 2006: um 2007 de mentira na lista do agravo dá um período de dois anos ao gráfico por ano
    pg = abrir("visao-geral", NOTEBOOK)
    pg.evaluate('import("/static/js/nucleo/filtros.js")'
                '.then((f) => { f.agravoAtual().anos.push(2007); f.mudarFiltro({ ini: 2006, fim: 2007 }); })')
    pg.wait_for_selector("#g-ano-tabela .botao-filtro", state="attached", timeout=20000)
    pg.click("#g-ano-tabela summary")
    pg.locator('#g-ano-tabela .botao-filtro[data-filtro="2006"]').press("Enter")
    pg.wait_for_selector("#desfazer-clique")
    assert "ini=2006&fim=2006" in pg.evaluate("location.hash")
    # o eixo é texto ("2006"): se o filtro guardasse texto, normalizarFiltros voltaria ao período padrão
    assert pg.evaluate('import("/static/js/nucleo/estado.js").then((e) => [e.estado.f.ini, e.estado.f.fim])') == [2006, 2006]
    assert "ano 2006" in pg.inner_text(".filtro-clique")
    pg.keyboard.press("Enter")
    pg.wait_for_selector(".filtro-clique", state="detached")
    assert "ini=2006&fim=2007" in pg.evaluate("location.hash")


def test_clique_do_mouse_abaixo_da_dobra_traz_o_aviso_para_a_tela(abrir):  # noqa: F811
    # o gráfico por ano fica abaixo da curva semanal: sem rolar, a página mudaria sem a pessoa ver o aviso
    pg = abrir("visao-geral", NOTEBOOK)
    pg.evaluate('import("/static/js/nucleo/filtros.js")'
                '.then((f) => { f.agravoAtual().anos.push(2007); f.mudarFiltro({ ini: 2006, fim: 2007 }); })')
    pg.wait_for_selector("#g-ano.filtra .main-svg", timeout=20000)
    pg.locator("#g-ano").scroll_into_view_if_needed()
    pg.wait_for_timeout(300)
    assert pg.evaluate("scrollY") > 0
    ponto = pg.evaluate('(() => { const r = document.querySelector("#g-ano .point path").getBoundingClientRect();'
                        ' return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()')
    pg.mouse.click(ponto["x"], ponto["y"])
    pg.wait_for_selector("#desfazer-clique")
    pg.wait_for_selector("#g-ano .main-svg", timeout=20000)
    pg.wait_for_timeout(500)
    caixa = pg.evaluate('(() => { const r = document.querySelector(".filtro-clique").getBoundingClientRect();'
                        ' return [r.top, r.bottom, innerHeight]; })()')
    assert 0 <= caixa[0] and caixa[1] <= caixa[2]


def _celular_na_piramide(navegador, endereco):  # noqa: F811
    """Contexto de tela de toque na pirâmide e o centro da maior barra feminina."""
    ctx = navegador.new_context(viewport={"width": 390, "height": 750}, has_touch=True, is_mobile=True)
    pg = ctx.new_page()
    pg.goto(f"{endereco}/?tema=light#/perfil")
    pg.wait_for_selector("#g-pir .main-svg", timeout=20000)
    assert pg.evaluate('matchMedia("(hover: none)").matches')
    pg.locator("#g-pir").scroll_into_view_if_needed()
    ponto = pg.evaluate("""() => {
      const barras = [...document.querySelectorAll("#g-pir .trace.bars")[1].querySelectorAll(".point path")];
      const r = barras.map((p) => p.getBoundingClientRect()).sort((a, b) => b.width - a.width)[0];
      return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
    }""")
    return ctx, pg, ponto


def _toque_so_mostra_o_valor(pg, ponto):
    pg.touchscreen.tap(ponto["x"], ponto["y"])
    pg.wait_for_timeout(400)
    assert pg.locator(".filtro-clique").count() == 0 and "faixa=" not in pg.evaluate("location.hash")
    assert "Toque de novo para filtrar" in pg.locator("#g-pir .hoverlayer").text_content()


def test_no_toque_o_primeiro_toque_mostra_o_valor_e_o_segundo_filtra(navegador, endereco):  # noqa: F811
    ctx, pg, ponto = _celular_na_piramide(navegador, endereco)
    try:
        _toque_so_mostra_o_valor(pg, ponto)
        pg.touchscreen.tap(ponto["x"], ponto["y"])
        pg.wait_for_selector("#desfazer-clique")
        assert "faixa=" in pg.evaluate("location.hash")
    finally:
        ctx.close()


def test_no_toque_o_primeiro_toque_antigo_nao_vale_mais(navegador, endereco):  # noqa: F811
    # tocou, foi ler outra coisa e voltou à mesma barra: o toque de agora mostra o valor de novo, não filtra
    ctx, pg, ponto = _celular_na_piramide(navegador, endereco)
    try:
        _toque_so_mostra_o_valor(pg, ponto)
        pg.evaluate('document.querySelector("#g-pir")._tocado.t -= 60000')  # o primeiro toque foi há um minuto
        _toque_so_mostra_o_valor(pg, ponto)
        pg.touchscreen.tap(ponto["x"], ponto["y"])
        pg.wait_for_selector("#desfazer-clique")
    finally:
        ctx.close()


def test_dois_cliques_seguidos_desfazem_juntos(abrir):  # noqa: F811
    pg = _abrir_piramide(abrir)
    pg.evaluate('import("/static/js/nucleo/filtros.js")'
                '.then((f) => { f.agravoAtual().anos.push(2007); f.mudarFiltro({ ini: 2006, fim: 2007 }); })')
    pg.wait_for_selector("#g-pir .main-svg")
    pg.wait_for_selector("#g-pir-tabela .botao-filtro", state="attached")
    pg.click("#g-pir-tabela summary")
    pg.locator("#g-pir-tabela .botao-filtro").first.press("Enter")
    pg.wait_for_selector("#desfazer-clique")
    pg.evaluate('import("/static/js/nucleo/filtros.js").then((f) => f.filtrarPeloGrafico({ ini: 2006, fim: 2006 }, "ano 2006"))')
    texto = pg.inner_text(".filtro-clique")
    assert texto.startswith("Filtros aplicados: faixa etária de") and "e ano 2006" in texto
    pg.click("#desfazer-clique")
    pg.wait_for_selector(".filtro-clique", state="detached")
    hash_ = pg.evaluate("location.hash")
    assert "faixa=" not in hash_ and "ini=2006&fim=2007" in hash_  # os dois cliques voltam ao recorte de antes


# ---------------------------------------------------------------- N21 junto com o filtro por semanas (N20, ISSUE #41)

def test_tabela_da_curva_semanal_comeca_na_primeira_semana_escolhida(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    pg.evaluate('import("/static/js/nucleo/filtros.js").then((f) => f.mudarFiltro({ semini: 10, semfim: 20 }))')
    pg.wait_for_function('document.querySelector("#g-semana-tabela th[scope=row]")?.textContent === "10"', timeout=20000)


def test_clique_no_ano_mantem_as_semanas_escolhidas(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    pg.evaluate('import("/static/js/nucleo/filtros.js").then((f) => { f.agravoAtual().anos.push(2007);'
                ' f.mudarFiltro({ ini: 2006, fim: 2007, semini: 10, semfim: 20 }); })')
    pg.wait_for_selector("#g-ano-tabela .botao-filtro", state="attached", timeout=20000)
    pg.click("#g-ano-tabela summary")
    pg.locator('#g-ano-tabela .botao-filtro[data-filtro="2006"]').press("Enter")
    pg.wait_for_selector("#desfazer-clique")
    filtro = 'import("/static/js/nucleo/estado.js").then(({ estado: { f } }) => [f.ini, f.fim, f.semini, f.semfim])'
    assert pg.evaluate(filtro) == [2006, 2006, 10, 20]
    pg.keyboard.press("Enter")  # o foco está no Desfazer: volta só o período
    pg.wait_for_selector(".filtro-clique", state="detached")
    assert pg.evaluate(filtro) == [2006, 2007, 10, 20]
