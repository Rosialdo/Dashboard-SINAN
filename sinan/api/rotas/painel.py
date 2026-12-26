"""Telas de análise: visão geral, mapa e perfil dos casos."""

from __future__ import annotations

from fastapi import APIRouter

from ... import consultas as cq
from .. import cache, servicos
from ..filtros import Filtros
from ..respostas import json_resp, registros

router = APIRouter(tags=["Painel"])


@router.get("/qualidade", summary="Prazos de notificação, digitação, investigação e encerramento")
def api_qualidade(ctx: Filtros):
    if ctx.protegido and servicos.restrito(ctx):
        return json_resp({"notificacoes": None, "referencia": None, "prazos": [], "aviso": servicos.AVISO_TOTAL})
    q = servicos.qualidade(ctx)
    if ctx.publico:  # por unidade são contagens pequenas, que podem identificar pessoas: nem são calculadas
        return json_resp(q)
    f = ctx.filtro
    return json_resp({**q, "unidades": servicos.qualidade_por_unidade(ctx), "anos_sem_classificacao": [
        a for a in cq.anos_sem_coluna(f.agravo, "CLASSI_FIN") if f.ano_ini <= a <= f.ano_fim]})


@router.get("/visao", summary="Indicadores e curvas por semana, mês e ano")
def api_visao(ctx: Filtros):
    f = ctx.filtro

    def calcular():
        ind, ano = servicos.proteger_indicadores(ctx, servicos.indicadores(f, ctx.area)), cq.por_ano(f)
        restrito = servicos.restrito(ctx)
        canal, motivo = (None, None) if restrito else servicos.canal_endemico(f, ctx.area)
        if ctx.publico:  # nenhuma tela usa os óbitos por ano, e eles entregariam contagens pequenas
            ano = ano.drop(columns="obitos")
        return {
            "indicadores": ind,
            # com município escolhido, a contagem semanal é pequena demais para o site publicado
            "semana": None if restrito else registros(servicos.curva_semanal(f, ctx.area)),
            "canal": canal,
            # até que semana cada ano está completo: na tabela "Ver em tabela", zero antes e "sem dado" depois
            "semanas_encerradas": None if restrito else servicos.semanas_encerradas(f, ctx.area),
            "semanas_incompletas": None if restrito else servicos.semanas_incompletas(f, ctx.area),
            "canal_motivo": motivo,
            "contagens_ocultas": restrito,
            **({"aviso": servicos.AVISO_TOTAL} if ctx.protegido and restrito else {}),
            "ano": None if ctx.protegido and restrito else registros(ano),
            "mes": None if restrito else registros(cq.por_mes(f)),  # idem: contagem mensal pequena demais
        }
    return json_resp(cache.memo(("visao", ctx), calcular))


@router.get("/mapa", summary="Casos e incidência por município")
def api_mapa(ctx: Filtros):
    def calcular():
        ind = servicos.proteger_indicadores(ctx, servicos.indicadores(ctx.filtro, ctx.area))
        base = servicos.proteger_municipios(ctx, servicos.municipios_com_pa(ctx.filtro, ctx.area))
        tabela = base.drop(columns="pa")
        # por regional só sem município escolhido (com um recorte, a soma seria a do próprio recorte)
        # nem em HIV, aids e sífilis publicados: a soma da regional menos os municípios à mostra daria os escondidos
        regionais = None if ctx.filtro.municipios or ctx.protegido else servicos.somar_por_regional(
            base, servicos.incidencia_disponivel(ctx.filtro))
        if ctx.publico:  # óbitos por município, mesmo sem filtro, também é detalhe municipal
            tabela = tabela.drop(columns="obitos")
            regionais = None if regionais is None else regionais.drop(columns="obitos")
        if ctx.protegido:  # o nível da semana de um município pequeno já diria que há caso nele
            return {"indicadores": ind, "municipios": registros(tabela), "area": list(ctx.area), "regionais": None,
                    "semana_alerta": None, "contagem_alerta": "nao_descartadas", "contagens_ocultas": True,
                    "alerta_motivo_geral": "protegido", "alerta_ano_referencia": None, "alerta_semana_referencia": None}
        semana, alerta = servicos.alerta_municipios(ctx.filtro, ctx.area)
        alerta = alerta.drop(columns="q1").astype({"casos_semana": "Int64"})
        motivo_geral = ano_ref = sem_ref = None
        if semana is None:
            data = servicos.data_referencia(ctx.filtro.agravo)
            if data is None:
                motivo_geral = "sem_data"
            elif not ctx.filtro.ano_ini <= (ano := servicos.semana_referencia(data)["ano"]) <= ctx.filtro.ano_fim:
                motivo_geral, ano_ref = "fora_do_periodo", ano  # na virada, pode ser o ano anterior ao escolhido
            elif not servicos.semana_no_intervalo(ctx.filtro, sem := servicos.semana_referencia(data)["semana"]):
                motivo_geral, ano_ref, sem_ref = "fora_das_semanas", ano, sem
            else:
                motivos = alerta["alerta_motivo"].unique()
                motivo_geral = motivos[0] if len(motivos) == 1 else "motivos_diferentes" if len(motivos) else "sem_cobertura"
        if ctx.publico:  # D7: o nível e a faixa zero continuam; o número por município não
            alerta[["casos_semana", "esperado_ate"]] = None
        tabela = tabela.merge(alerta, on="cod6", how="left")
        return {"indicadores": ind, "municipios": registros(tabela), "area": list(ctx.area),
                "regionais": None if regionais is None else registros(regionais),
                "semana_alerta": semana, "contagem_alerta": "nao_descartadas", "contagens_ocultas": ctx.publico,
                "alerta_motivo_geral": motivo_geral, "alerta_ano_referencia": ano_ref,
                "alerta_semana_referencia": sem_ref}
    return json_resp(cache.memo(("mapa", ctx), calcular))


@router.get("/perfil", summary="Pirâmide etária, raça/cor, classificação, evolução...")
def api_perfil(ctx: Filtros):
    f = ctx.filtro

    def calcular():
        ind = servicos.indicadores(f, ctx.area)
        if ctx.protegido and servicos.restrito(ctx):
            return {"indicadores": servicos.proteger_indicadores(ctx, ind), "aviso": servicos.AVISO_TOTAL,
                    **dict.fromkeys(("piramide", "raca", "situacao", "classificacao", "evolucao", "criterio", "hospitalizado"))}
        criterio = servicos.contagem(f, "criterio_confirmacao")
        if servicos.sensivel(f.agravo, "CRITERIO"):  # ex.: difteria, com "Morte Pós Clínica Compatível"
            criterio = servicos.quadro_sensivel(ctx, criterio)
        # só no painel instalado: povo indígena, imigrante e país de infecção por município podem identificar a pessoa
        recortes = {} if ctx.publico else {"recortes": {
            "indigenas": servicos.indigenas(f, ctx.area), "imigrantes": servicos.imigrantes(f),
            "pais_infeccao": servicos.pais_infeccao(f)}}
        return {
            **recortes,
            "indicadores": servicos.proteger_indicadores(ctx, ind),
            "piramide": registros(cq.piramide(f)),
            "raca": servicos.contagem(f, "raca"),
            "situacao": servicos.contagem(f, "situacao", True),
            "classificacao": servicos.contagem(f, "classificacao", True),
            "evolucao": servicos.quadro_sensivel(ctx, servicos.contagem(f, "evolucao_caso")),
            "criterio": criterio,
            "hospitalizado": servicos.quadro_sensivel(ctx, servicos.contagem(f, "hospitalizado")),
        }
    return json_resp(cache.memo(("perfil", ctx), calcular))
