"""Tela "Tabulação cruzada": casos por duas variáveis. Só no modo local (o cruzamento gera contagens muito pequenas)."""

from __future__ import annotations

import unicodedata

import pandas as pd
from fastapi import APIRouter

from ... import consultas as cq
from ... import rotulos
from ...processar import FAIXAS
from ...tabnet import ler_cnv
from .. import servicos
from ..filtros import Filtros
from ..respostas import ErroUsuario, anexo, json_resp
from .registros import CSV, _csv, nome_arquivo

router = APIRouter(tags=["Tabulação cruzada"])

SOMA_ANOS = " (cada semana soma os anos do período)"
LIMITE_COLUNAS = 100
LIMITE_CELULAS = 50_000  # cabe município x semana de qualquer UF


def _sem_acento(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


def _eixo(f: cq.Filtro, id_: str):
    """(nome na tela, coluna dos dados, função código -> rótulo oficial, rótulos na ordem oficial)."""
    if id_ == "mun":
        nomes = servicos.nomes_municipios()
        return (f"Município de {'residência' if f.por_residencia else 'notificação'}", f.col_mun,
                lambda s: s.map(lambda c: nomes.get(c, f"Código {c}" if c else "")), sorted(nomes.values(), key=_sem_acento))
    if id_ == "semana":
        return "Semana epidemiológica", "sem_epi", lambda s: s, [str(n) for n in range(1, 54)]
    if id_ == "faixa":
        return "Faixa etária", "faixa_etaria", lambda s: s, FAIXAS
    nome = {str(v["id"]): v["nome"] for v in servicos.lista_variaveis(f.agravo)}.get(id_)
    if nome is None:
        raise ErroUsuario("Escolha uma variável da lista para as linhas e outra para as colunas.")
    v = servicos.variaveis(f.agravo)[int(id_)]
    conv = ler_cnv(v.cnv)
    return nome, v.campo, lambda s: conv.mapear(s.replace("", None), v.inicio), conv.rotulos


def _rotular(valores: pd.Series, traduzir, oficiais: list[str]) -> tuple[pd.Series, list[str]]:
    """Rótulo amigável de cada valor e os rótulos na ordem oficial, com "Não informado" no fim."""
    rotulo = traduzir(valores)
    ordem = rotulo.map({r: i for i, r in enumerate(oficiais)}).fillna(len(oficiais))
    # "1-4" viraria 1º de abril ao abrir o CSV no Excel
    nome = rotulo.map(rotulos.valor_simples).astype(str).str.replace(r"^(\d+)-(\d+)$", r"\1 a \2", regex=True)
    ordem[nome == rotulos.NAO_INFORMADO] = len(oficiais) + 1
    pares = pd.DataFrame({"ordem": ordem, "nome": nome}).sort_values(["ordem", "nome"])
    return nome, pares["nome"].unique().tolist()


def _tabela(f: cq.Filtro, linha: str, coluna: str) -> tuple[str, str, pd.DataFrame]:
    """Nomes das duas variáveis e a tabela de casos (só linhas e colunas com algum caso)."""
    if linha == coluna:
        raise ErroUsuario("Escolha duas variáveis diferentes: uma para as linhas e outra para as colunas.")
    nome_l, campo_l, *trad_l = _eixo(f, linha)
    nome_c, campo_c, *trad_c = _eixo(f, coluna)
    d = cq.cruzamento(f, campo_l, campo_c)
    d["linha"], linhas = _rotular(d["linha"], *trad_l)
    d["coluna"], colunas = _rotular(d["coluna"], *trad_c)
    if len(colunas) > LIMITE_COLUNAS or len(linhas) * len(colunas) > LIMITE_CELULAS:
        raise ErroUsuario(f"A tabela ficaria grande demais: {len(linhas)} linhas e {len(colunas)} colunas (o limite é de "
                          f"{LIMITE_COLUNAS} colunas e {LIMITE_CELULAS // 1000} mil células). Troque a variável das linhas ou das "
                          "colunas, ou filtre por UF, município ou período.")
    t = d.groupby(["linha", "coluna"])["casos"].sum().unstack(fill_value=0).reindex(index=linhas, columns=colunas)
    return nome_l, nome_c, t


@router.get("/tabulacao", summary="Casos por duas variáveis, com totais")
def api_tabulacao(ctx: Filtros, linha: str, coluna: str):
    nome_l, nome_c, t = _tabela(ctx.filtro, linha, coluna)
    totais = t.sum()
    return json_resp({"linha": nome_l, "coluna": nome_c, "colunas": t.columns.tolist(),
                      "linhas": [{"rotulo": r, "casos": casos, "total": sum(casos)}
                                 for r, casos in zip(t.index, t.values.tolist(), strict=True)],
                      "totais": totais.tolist(), "total": int(totais.sum())})


def _texto_no_excel(rotulo: str) -> str:
    return f"'{rotulo}" if rotulo.startswith(("=", "+", "-", "@")) else rotulo


@router.get("/tabulacao/exportar", summary="Baixa a tabela cruzada em CSV")
def api_exportar_tabulacao(ctx: Filtros, linha: str, coluna: str):
    nome_l, nome_c, t = _tabela(ctx.filtro, linha, coluna)
    # "= 15" e "++" são rótulos oficiais, e o Excel os leria como fórmula ou número
    t = t.rename(index=_texto_no_excel, columns=_texto_no_excel)
    if linha == "semana":
        nome_l += SOMA_ANOS
    if coluna == "semana":
        nome_c += SOMA_ANOS
    t["Total"] = t.sum(axis=1)
    t.loc["Total"] = t.sum()
    return anexo(_csv(t.rename_axis(f"{nome_l} / {nome_c}").reset_index()),
                 f"{nome_arquivo(ctx.filtro)}_tabulacao.csv", CSV)
