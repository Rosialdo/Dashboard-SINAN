"""Contagens de 1 a 4 de variáveis sensíveis no site publicado (ISSUE #53)."""

import itertools
from collections import defaultdict

import pytest

from sinan.api.privacidade import MENOS_DE_5, NAO_MOSTRADO, cortar


def linhas(**casos):
    return [{"valor": v, "casos": n} for v, n in casos.items()]


def resumo(ls):
    return {r["valor"]: r.get("oculto", r["casos"]) for r in ls}


@pytest.mark.parametrize("casos", [{}, {"a": 0, "b": 5}, {"a": 5}, {"a": 900, "b": 0, "c": 7}])
def test_sem_valor_pequeno_nada_muda(casos):
    assert cortar(linhas(**casos)) == linhas(**casos)


@pytest.mark.parametrize("n, texto", [(0, 0), (1, MENOS_DE_5), (4, MENOS_DE_5), (5, 5)])
def test_limites(n, texto):
    assert resumo(cortar(linhas(a=500, b=100, c=n)))["c"] == texto


def test_um_pequeno_esconde_tambem_a_segunda_menor():
    assert resumo(cortar(linhas(a=500, b=100, c=2, d=0))) == {
        "a": 500, "d": 0, "b": NAO_MOSTRADO, "c": MENOS_DE_5}


def test_complemento_que_nao_basta_leva_mais_um():
    # 1 + 5 = 6: como "não mostrado" é pelo menos 5, só haveria uma solução
    assert resumo(cortar(linhas(a=500, b=100, c=5, d=1))) == {
        "a": 500, "b": NAO_MOSTRADO, "c": NAO_MOSTRADO, "d": MENOS_DE_5}


def test_varios_pequenos():
    assert resumo(cortar(linhas(a=500, b=3, c=2))) == {"a": 500, "b": MENOS_DE_5, "c": MENOS_DE_5}  # soma 5: serve
    # soma 2: cada um seria 1
    assert resumo(cortar(linhas(a=500, b=100, c=1, d=1)))["b"] == NAO_MOSTRADO


@pytest.mark.parametrize("casos", [{"a": 3}, {"a": 2, "b": 1}, {"a": 5, "b": 1}])
def test_total_pequeno_nao_mostra_o_quadro(casos):
    assert cortar(linhas(**casos)) is None


def test_escondidas_no_fim_sem_revelar_o_tamanho():
    um = cortar(linhas(z=500, y=100, c=4, b=1, a=3, w=2))
    assert [r["valor"] for r in um] == ["z", "y", "a", "b", "c", "w"]
    assert all(r["casos"] is None for r in um if "oculto" in r)


def test_nao_altera_a_entrada():
    entrada = linhas(a=500, b=100, c=2)
    cortar(entrada)
    assert entrada == linhas(a=500, b=100, c=2)


@pytest.mark.parametrize("categorias", [2, 3, 4])
def test_nenhuma_tabela_publicada_tem_uma_so_solucao(categorias):
    """Força bruta: quem conhece a regra e o total ainda fica com pelo menos 2 valores para cada número cortado."""
    nomes, teto = "abcd"[:categorias], 14 if categorias == 4 else 26
    por_saida = defaultdict(list)
    for v in itertools.product(range(teto), repeat=categorias):
        saida = cortar([{"valor": n, "casos": c} for n, c in zip(nomes, v, strict=True)])
        por_saida[sum(v), None if saida is None else tuple(sorted(resumo(saida).items(), key=str))].append(v)
    for (total, saida), originais in por_saida.items():
        if total >= teto:  # acima disso a enumeração não tem todas as tabelas possíveis
            continue
        for i, n in enumerate(nomes):
            if saida is None or dict(saida)[n] == MENOS_DE_5:
                assert len({o[i] for o in originais}) >= 2, (total, saida, originais)
