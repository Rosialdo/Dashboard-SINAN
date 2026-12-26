"""Tela "Dados e exportação": tabela paginada e download em Excel/CSV."""

from __future__ import annotations

import io
from typing import Annotated, Literal

import pandas as pd
from fastapi import APIRouter, Query, Request
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

from ... import consultas as cq
from ... import rotulos
from .. import cache, servicos
from ..filtros import Filtros
from ..respostas import ErroUsuario, anexo, erro, json_resp, registros

router = APIRouter(tags=["Dados e exportação"])

POR_PAGINA = 50
LIMITE_EXCEL = 1_000_000  # o Excel aceita no máximo 1.048.576 linhas por planilha
CSV = "text/csv"
SO_LOCAL = "Não disponível na versão publicada do painel."
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _csv(df: pd.DataFrame) -> bytes:
    # ";" e "," decimal: abre direto no Excel em português; BOM para os acentos
    return df.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")


def nome_arquivo(f: cq.Filtro) -> str:
    return f"sinan_{f.agravo}_{f.ano_ini}-{f.ano_fim}" + (f"_sem{f.sem_ini}-{f.sem_fim}" if f.sem_ini else "")


@router.get("/registros", summary="Registros (fichas) filtrados, 50 por página")
def api_registros(request: Request, ctx: Filtros, pagina: Annotated[int, Query(ge=0)] = 0):
    if request.app.state.publico:
        return erro(SO_LOCAL, 403)
    f = ctx.filtro
    # paginação feita no próprio DuckDB: só 50 linhas saem do disco por vez
    total = cache.memo(("total_regs", f), lambda: cq.total_registros(f))
    trecho = cq.registros(f, limite=POR_PAGINA, inicio=pagina * POR_PAGINA)
    trecho = servicos.trocar_codigos_municipio(servicos.textos_simples(trecho))
    return json_resp({"total": total, "pagina": pagina, "por_pagina": POR_PAGINA, "linhas": registros(trecho)})


@router.get("/exportar", summary="Baixa os dados filtrados (Excel ou CSV)")
def api_exportar(request: Request, ctx: Filtros,
                 formato: Literal["xlsx", "csv", "csv_completo", "municipios", "regionais", "unidades"] = "xlsx"):
    if request.app.state.publico and formato not in ("municipios", "regionais"):
        return erro(SO_LOCAL, 403)  # fichas individuais não saem do servidor publicado
    f, area = ctx.filtro, ctx.area
    nome = nome_arquivo(f)

    if formato == "municipios":
        colunas = ["municipio", "uf", "regional", "casos", "incidencia", "incidencia_suavizada", "obitos", "populacao"]
        t = servicos.proteger_municipios(ctx, servicos.municipios_com_pa(f, area))
        if ctx.protegido:
            t["casos"] = t["casos"].astype(object).where(t["oculto"].isna(), t["oculto"])
        t = t[colunas]
        unid = _unidade_incidencia(f)
        do_grupo = servicos.texto_grupo(f) if servicos.incidencia_disponivel(f) else ""
        t.columns = ["Município", "UF", "Regional de saúde", "Casos", f"Incidência {unid}",
                     f"Incidência suavizada {unid}", "Óbitos", f"População média{do_grupo}"]
        if ctx.publico:  # privacidade: óbitos por município não saem do site publicado
            t = t.drop(columns="Óbitos")
        if ctx.protegido:
            t = t.drop(columns=f"Incidência suavizada {unid}")
        return anexo(_csv(t), f"{nome}_municipios.csv", CSV)

    if formato == "regionais":
        if ctx.protegido:
            raise ErroUsuario("Em HIV, aids e sífilis, a soma por regional de saúde não é mostrada no site publicado, para "
                              "proteger a privacidade das pessoas.")
        if f.municipios:  # como no /api/mapa: o nome da regional com os números de parte dela enganaria
            raise ErroUsuario("A soma por regional de saúde só existe sem município escolhido no filtro.")
        unid = _unidade_incidencia(f)
        do_grupo = servicos.texto_grupo(f) if servicos.incidencia_disponivel(f) else ""
        t = servicos.tabela_regionais(f, area)[["regional", "uf", "municipios", "casos", "incidencia", "obitos", "populacao"]]
        t.columns = ["Regional de saúde", "UF", "Municípios", "Casos", f"Incidência {unid}", "Óbitos",
                     f"População média{do_grupo}"]
        if ctx.publico:  # mesma regra da tabela por município
            t = t.drop(columns="Óbitos")
        return anexo(_csv(t), f"{nome}_regionais.csv", CSV)

    if formato == "unidades":
        unidades = servicos.qualidade_por_unidade(ctx)
        if unidades is None:
            raise ErroUsuario("Os arquivos desta doença não trazem o código da unidade que notificou.")
        colunas = {"unidade": "Unidade notificadora (código CNES)", "nome": "Nome da unidade", "municipio": "Município da unidade",
                   "em_aberto_60": "Fichas em aberto há mais de 60 dias", "notificacoes": "Notificações"}
        for id_, nome_prazo in (("notificacao", "Notificação"), ("digitacao", "Digitação"),
                                ("investigacao", "Investigação"), ("encerramento", "Encerramento")):
            colunas |= {f"{id_}_no_prazo": f"{nome_prazo}: fichas no prazo", f"{id_}_base": f"{nome_prazo}: fichas avaliáveis",
                        f"{id_}_pct": f"{nome_prazo} no prazo (%)"}
        t = pd.DataFrame(unidades, columns=list(colunas)).rename(columns=colunas)
        sem_unidade = t.iloc[:, 0].isna()
        t.iloc[:, 0] = t.iloc[:, 0].fillna(rotulos.NAO_INFORMADO)
        t["Nome da unidade"] = t["Nome da unidade"].fillna("Nome não disponível").mask(sem_unidade, rotulos.NAO_INFORMADO)
        textos = list(t.columns[:3])
        t[textos] = t[textos].replace(ILLEGAL_CHARACTERS_RE, "", regex=True)  # caractere de controle derruba a gravação
        buf = io.BytesIO()  # Excel, e não CSV: ao abrir um CSV, o Excel tiraria os zeros à esquerda do código
        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            t.to_excel(w, index=False, sheet_name="por_unidade")
            for linha in w.sheets["por_unidade"].iter_rows(min_row=2, max_col=len(textos)):
                for celula in linha:
                    celula.data_type = "s"  # sem isso, um código como "=1+1" viraria fórmula
        return anexo(buf.getvalue(), f"{nome}_unidades.xlsx", XLSX)

    completo = formato == "csv_completo"
    df = cq.registros(f, limite=LIMITE_EXCEL if formato == "xlsx" else None, todas_colunas=completo)
    df = servicos.trocar_codigos_municipio(servicos.textos_simples(df))

    if formato == "xlsx":
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            df.to_excel(w, index=False, sheet_name="registros")
            unid = _unidade_incidencia(f)
            servicos.tabela_municipios(f, area).rename(columns={
                "incidencia": f"Incidência {unid}", "incidencia_suavizada": f"Incidência suavizada {unid}",
            }).to_excel(w, index=False, sheet_name="por_municipio")
            cq.por_semana(f).to_excel(w, index=False, sheet_name="por_semana")
            cq.por_ano(f).to_excel(w, index=False, sheet_name="por_ano")
        return anexo(buf.getvalue(), f"{nome}.xlsx", XLSX)

    sufixo = "_completo" if completo else ""
    return anexo(_csv(df), f"{nome}{sufixo}.csv", CSV)


def _unidade_incidencia(f) -> str:
    """Mesmo texto da tela (web/js/nucleo/incidencia.js): com semanas, a incidência é a acumulada no
    intervalo, não uma taxa anual; com vários anos, a média por ano dessas semanas."""
    if not f.sem_ini:
        return "por 100 mil hab./ano"
    uma = f.sem_ini == f.sem_fim
    sem = f"semana {f.sem_ini}" if uma else f"semanas {f.sem_ini} a {f.sem_fim}"
    if f.ano_fim > f.ano_ini:
        return f"por 100 mil hab., média por ano {'da' if uma else 'das'} {sem}"
    return f"por 100 mil hab., {sem}"
