"""Faixa com os parâmetros do Ministério (scripts/comparar_canal.py), com números feitos à mão."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd
import pytest

_spec = importlib.util.spec_from_file_location("comparar_canal", Path(__file__).resolve().parents[1] / "scripts" / "comparar_canal.py")
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)


def _serie(valores: dict[int, dict[int, int]]) -> pd.DataFrame:
    """{ano: {semana: casos}} -> ano_epi, sem_epi, casos."""
    return pd.DataFrame([(a, s, c) for a, sem in valores.items() for s, c in sem.items()],
                        columns=["ano_epi", "sem_epi", "casos"])


def _semana(faixa: pd.DataFrame, s: int) -> tuple[float, float, float]:
    r = faixa[faixa["sem_epi"] == s].iloc[0]
    return r["q1"], r["mediana"], r["q3"]


def test_quartil_exc_igual_planilha():
    anos = list(range(2018, 2025))
    # o mesmo valor nas 52 semanas: a média móvel não muda nada
    f = cc.faixa_ministerio(_serie({a: dict.fromkeys(range(1, 53), i + 1) for i, a in enumerate(anos)}), anos)
    assert _semana(f, 20) == pytest.approx((2, 4, 6))  # o linear daria 2,5 e 5,5


def test_janela_de_cinco_semanas():
    anos = list(range(2018, 2025))
    f = cc.faixa_ministerio(_serie({a: {10: 10} for a in anos}), anos)
    for s in range(8, 13):
        assert _semana(f, s) == pytest.approx((2, 2, 2))
    assert _semana(f, 7) == (0, 0, 0) and _semana(f, 13) == (0, 0, 0)


def test_janela_no_inicio_do_ano():
    anos = list(range(2018, 2025))
    f = cc.faixa_ministerio(_serie({a: {1: 6} for a in anos}), anos)
    assert _semana(f, 1) == pytest.approx((2, 2, 2))      # média das semanas 1 a 3
    assert _semana(f, 3) == pytest.approx((1.2, 1.2, 1.2))  # média das semanas 1 a 5


def test_sem_excluir_anos():
    anos = list(range(2020, 2025))
    valores = {a: dict.fromkeys(range(1, 53), 1) for a in anos[:4]} | {2024: dict.fromkeys(range(1, 53), 100)}
    f = cc.faixa_ministerio(_serie(valores), anos)
    assert _semana(f, 20) == pytest.approx((1, 1, 50.5))  # o painel tiraria 2024 e ficaria 1 a 1


def test_incidencia():
    # 10 casos por semana em todo ano; a população dobra a cada ano: 100, 50, 25... por 100 mil
    anos = list(range(2020, 2025))
    pop = {a: 10_000 * 2 ** i for i, a in enumerate(anos)}
    f = cc.faixa_ministerio(_serie({a: dict.fromkeys(range(1, 53), 10) for a in anos}), anos, pop)
    # valores 6,25 / 12,5 / 25 / 50 / 100; QUARTIL.EXC em 1,5, 3 e 4,5
    assert _semana(f, 20) == pytest.approx((9.375, 25, 75))


def test_incidencia_sem_populacao_de_um_ano_avisa():
    anos = list(range(2020, 2025))
    with pytest.raises(AssertionError):
        cc.faixa_ministerio(_serie({a: {1: 1} for a in anos}), anos, {2020: 1000})


def test_semana_53_usa_a_52():
    anos = list(range(2018, 2025))
    f = cc.faixa_ministerio(_serie({a: dict.fromkeys(range(1, 53), i + 1) for i, a in enumerate(anos)}), anos)
    assert len(f) == 53 and _semana(f, 53) == _semana(f, 52)
