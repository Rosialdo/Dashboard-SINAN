"""Cálculos usados por mais de uma rota (indicadores, municípios, variáveis da ficha)."""

from __future__ import annotations

import logging
import re
from dataclasses import replace
from datetime import date, timedelta

import duckdb
import numpy as np
import pandas as pd

from .. import agravos as cat
from .. import config, processar, rotulos
from .. import consultas as cq
from ..processar import (
    CAMPOS_HOSP,
    FAIXAS,
    SEXO,
    data_dos_arquivos,
    semana_epidemiologica,
    tem_obito_em_investigacao,
)
from ..tabnet import VariavelDef, ler_cnv, ler_def
from . import cache, privacidade
from .respostas import registros

log = logging.getLogger(__name__)

# ------------------------------------------------------------- privacidade
# no site publicado, com um município escolhido, estas informações não aparecem:
# num município pequeno elas poderiam identificar a pessoa (decisão de 19/11/2026)
CAMPOS_SENSIVEIS = {"CS_GESTANT", "DOENCA_TRA", "EVOLUCAO", "TPALTA_N", "SITUA_ENCE", *CAMPOS_HOSP,
                    # os mesmos assuntos com outro nome, em algumas fichas (docs/plans/issue-53.md): hospitalização...
                    "ATE_HOSPIT", "CS_HOSPITA", "STHOSPITAL", "TRA_HOSP", "TPUNIHOSP",
                    "CS_TIPO", "ATENDIMENT", "TPATENDE", "REGIME", "ENC_SAUDE",  # ...com a resposta "hospitalar"
                    "CONS_GRAV", "CONS_ABORT", "PROC_ABORT", "CIRCUNSTAN", "TP_CAUSA",  # ...gestação e aborto
                    "SITUA_9_M", "SITUA_12_M", "CON_AUTOPS",  # ...evolução (tuberculose e hantavirose)
                    "LAB_CELEBR", "LAB_MEDULA", "LAB_INTEST",  # ...e a amostra colhida depois da morte (paralisia flácida)
                    "REL_TRAB", "REL_CAT",  # ...e relação com o trabalho (violência)
                    "POP_IMIG"}  # pessoa imigrante, na tuberculose (decisão de 25/12/2026, ISSUE #116)
# na intoxicação, comunicação de acidente de trabalho e exposição no trabalho; nas outras fichas com CAT todo caso é do trabalho
SENSIVEIS_NO_AGRAVO = {("IEXO", "CAT"), ("IEXO", "LOC_EXPO"),
                       ("BOTU", "STVENTILA"), ("HANT", "TRA_MECANI"),  # ventilação mecânica: só com a pessoa internada
                       ("VIOL", "REL_PATRAO"), ("VIOL", "VIOL_INFAN")}  # agressor patrão ou chefe e trabalho infantil
# HIV, aids e sífilis (ISSUE #125): quase toda a ficha é sensível, então a lista é a do que continua exato no estado
CAMPOS_EXATOS_HIV_SIFILIS = {"NU_IDADE_N", "CS_SEXO", "CS_RACA", "CS_ESCOL_N", "CS_ZONA", "CLASSI_FIN"}
# quadros dessas fichas que repetem outro com as respostas agrupadas de outro jeito: a diferença entre os dois daria o
# número escondido. Fica um de cada grupo: a forma de infecção resumida, a idade da mãe em faixas e a evolução
CNV_REPETE = {"clascatn.cnv", "iddetmaenet.cnv", "grupo1a.cnv"}
CAMPOS_REPETEM = {"ANTRELSE_N", "ANT_REL_N", "ANT_DROGA", "ANT_HEMOLF", "ANT_T_HEMO", "ANTTRANS_M", "ANT_TRANS_", "ANT_ACIDEN",
                  "ANT_TRASMI", "ANT_PERINA", "ANT_INVEST",  # respostas de que sai a forma de infecção
                  "DEF_DIAGNO", "EVO_DIAG",  # o critério de óbito, que já está no critério de confirmação
                  "EVO_DIAG_N", "CRI_ABORTO",  # aborto e natimorto da sífilis congênita, que já estão na evolução
                  "CRI_PARCEI", "CRI_MAE",  # tratamento do parceiro e da mãe, que têm pergunta própria
                  "TPESQPAR", "TPMOTPARC"}  # "não realizado" e o motivo: já estão em "Parceiro tratado"
# em alguns agravos, outros campos têm resposta que cita morte ("Declaração de Óbito", "Pós óbito")
_CITA_MORTE = re.compile(r"[óo]bito|morte|necr[óo]psia", re.I)
AVISO_PRIVACIDADE = ("Não mostrado no recorte por município, regional de saúde ou Distrito Federal (que tem um só município), "
                     "para proteger a privacidade das pessoas.")
AVISO_REPETE = "Não mostrado no site publicado: comparado com outro quadro desta ficha, poderia revelar números pequenos."
AVISO_RARO = ("Não mostrado: nesta pergunta, alguma resposta tem de 1 a 4 casos com estes filtros. Em HIV, aids e sífilis, o "
              "site publicado esconde o quadro inteiro, para proteger a privacidade das pessoas.")
AVISO_TOTAL = ("Em HIV, aids e sífilis, o site publicado só mostra o total de casos por município, e os de 1 a 4 aparecem como "
               "“menos de 5”. As outras informações não aparecem no recorte por município, regional de saúde ou Distrito Federal, nem "
               "quando ele está junto com outro estado e tem de 1 a 4 casos ou é o único com casos.")
AVISO_POUCOS = "Não mostrado: há poucos casos com estes filtros, e os números poderiam identificar pessoas."


def sem_sensiveis(ind: dict) -> dict:
    """Indicadores sem óbitos (nem os em investigação), letalidade e hospitalização."""
    # a variação das semanas, com o total anual mostrado, recalcularia a contagem parcial do município
    return {**ind, "obitos": None, "obitos_investigacao": None, "letalidade": None, "hospitalizados": None,
            "hosp_informado": 0, "variacao": None}


def sensivel(agravo: str, campo: str) -> bool:
    """O campo está nas listas ou, na ficha deste agravo, tem resposta que cita morte (decisão de 23/12/2026)."""
    if agravo in cat.TOTAL_PROTEGIDO:
        return campo not in CAMPOS_EXATOS_HIV_SIFILIS
    return campo in CAMPOS_SENSIVEIS or (agravo, campo) in SENSIVEIS_NO_AGRAVO or any(
        _CITA_MORTE.search(r) for v in variaveis_da_ficha(agravo) if v.campo == campo for r in ler_cnv(v.cnv).rotulos)


def quadro_repetido(ctx, v: VariavelDef) -> bool:
    """No site publicado, o quadro entregaria o número escondido em outro da mesma ficha."""
    return ctx.protegido and (v.campo in CAMPOS_REPETEM or v.cnv.lower() in CNV_REPETE)


def totais_protegidos(ctx) -> dict[str, dict]:
    """{município: {"casos", "oculto"?}} de todos os municípios da área, como o site publicado pode mostrar.

    A conta é feita por UF inteira, sem olhar os municípios escolhidos: escolher um município só repete o que o mapa do
    estado mostra, e o total da UF não entrega um número escondido."""
    return cache.memo(("totais_protegidos", replace(ctx.filtro, municipios=(), ufs=()), ctx.area),
                      lambda: {k: v for uf in sorted(set(ctx.area)) for k, v in _totais_da_uf(ctx.filtro, uf).items()})


def _totais_da_uf(f: cq.Filtro, uf: str) -> dict[str, dict]:
    d = cq.por_municipio(replace(f, municipios=(), ufs=(uf,)))
    casos = dict(zip(d["cod6"], d["casos"].astype(int), strict=True))
    linhas = [{"valor": c, "casos": casos.get(c, 0)} for c in cq.municipios_da_uf([uf])["cod6"]]
    if len(linhas) == 1:  # o DF: sem outro município para esconder junto, o total da UF também não aparece
        poucos = 0 < linhas[0]["casos"] < privacidade.MINIMO
        linhas = [{**linhas[0], "casos": None, "oculto": privacidade.MENOS_DE_5}] if poucos else linhas
    else:
        # com um só município com casos, os zeros dos outros diriam que o ano, o sexo e tudo o mais do estado são dele
        cortadas = None if sum(r["casos"] > 0 for r in linhas) == 1 else privacidade.cortar(linhas)
        linhas = [{**r, "casos": None, "oculto": privacidade.NAO_MOSTRADO} for r in linhas] if cortadas is None else cortadas
    return {r["valor"]: r for r in linhas}


def restrito(ctx) -> bool:
    """``ctx.restrito`` ou, nos agravos com o total protegido, uma área que inclui o DF com 1 a 4 casos (o total dela menos
    os municípios da outra UF o entregaria) ou só com casos no DF (os números da área seriam os dele)."""
    if ctx.restrito or not ctx.protegido:
        return ctx.restrito
    unicos = [m[0] for uf in set(ctx.area) if len(m := cq.municipios_da_uf([uf])["cod6"].tolist()) == 1]
    # nas três contagens: os indicadores do topo mostram todas ao mesmo tempo
    for c in ("todas", "confirmados", "provaveis") if unicos else ():
        totais = totais_protegidos(replace(ctx, filtro=replace(ctx.filtro, contagem=c)))
        com_casos = {m for m, r in totais.items() if r["casos"] != 0}
        if any(totais[m]["casos"] is None or com_casos == {m} for m in unicos):
            return True
    return False


def _indicadores_protegidos(ctx, ind: dict) -> dict:
    """Só o total de casos do recorte, se todos os municípios dele estiverem à mostra no mapa, e a incidência."""
    totais = totais_protegidos(ctx)
    casos = [totais.get(m, {"casos": None}) for m in set(ctx.filtro.municipios) or totais]
    soma = None if any(r["casos"] is None for r in casos) else sum(r["casos"] for r in casos)
    texto = casos[0].get("oculto", privacidade.NAO_MOSTRADO) if len(casos) == 1 else privacidade.NAO_MOSTRADO
    novo = {**sem_sensiveis(dict.fromkeys(ind)), "n_anos": ind["n_anos"]}
    contagens = {"notificacoes": "todas", "confirmados": "confirmados", "provaveis": "provaveis"}
    ocultos = {}
    # sem confirmação na ficha, notificações e casos são o mesmo número
    iguais = cat.obter(ctx.filtro.agravo).todos_casos
    for chave in ("casos", *contagens):
        if chave != "casos" and not iguais and contagens[chave] != ctx.filtro.contagem:
            ocultos[chave] = privacidade.NAO_MOSTRADO
        elif soma is None:
            ocultos[chave] = texto
        else:
            novo[chave] = soma
    if soma is not None:
        pop = cq.populacao(ctx.filtro, list(ctx.area)) if incidencia_disponivel(ctx.filtro) else 0.0
        novo["incidencia"] = soma * 1e5 / pop if pop else None
    else:
        ocultos["incidencia"] = privacidade.NAO_MOSTRADO
    ocultos["ultima_notificacao"] = privacidade.NAO_MOSTRADO
    return {**novo, "ocultos": ocultos}


def quadro_sensivel(ctx, linhas: list[dict]) -> list[dict] | None:
    """Linhas de um quadro de variável sensível como podem ser mostradas; None quando o quadro não aparece."""
    if ctx.restrito:
        return None
    # o corte deixaria uma conta de menos se o complemento saísse exato em outro quadro ("Não se aplica" da gestante e o
    # total de homens): aqui o quadro inteiro some, e não sobra número de onde subtrair
    if ctx.protegido and any(0 < r["casos"] < privacidade.MINIMO for r in linhas):
        return None
    return privacidade.cortar(linhas) if ctx.publico else linhas


def _escondidas(f: cq.Filtro, coluna: str, base: str) -> tuple[set[str] | None, dict[str, int]]:
    """Respostas que o indicador calculado sobre a contagem ``base`` não pode repetir ao lado do quadro do filtro:
    as escondidas num dos dois quadros e as que diferem de 1 a 4 entre eles. None se um dos dois não aparece ou se os
    totais, sempre à mostra, diferem de 1 a 4: com tão poucas fichas de diferença, um quadro entrega o outro.
    Devolve também os números do quadro do filtro."""
    quadros = [contagem(replace(f, contagem=c), coluna) for c in (f.contagem, base)]
    cortados = [privacidade.cortar(q) for q in quadros]
    a, b = ({r["valor"]: r["casos"] for r in q} for q in quadros)
    if None in cortados or 0 < abs(sum(a.values()) - sum(b.values())) < privacidade.MINIMO:
        return None, a
    return {r["valor"] for q in cortados for r in q if "oculto" in r} | {
        v for v in a.keys() | b.keys() if 0 < abs(a.get(v, 0) - b.get(v, 0)) < privacidade.MINIMO}, a


def proteger_indicadores(ctx, ind: dict) -> dict:
    """Indicadores como podem ser mostrados. No site publicado, os que repetem uma linha escondida dos quadros de
    evolução ou hospitalização viram None, com o texto em ``ocultos``."""
    if not ctx.publico:
        return ind
    if ctx.protegido and restrito(ctx):
        return _indicadores_protegidos(ctx, ind)
    if ctx.restrito:
        return sem_sensiveis(ind)
    ind, ocultos = dict(ind), {}

    def esconder(chave: str, coluna: str, base: str, da_linha) -> set[str] | None:
        escondidas, quadro = _escondidas(ctx.filtro, coluna, base)
        n = ind[chave]
        if n is None:
            return escondidas
        if escondidas is None:  # nem o zero: mostrar só ele diria que nos outros casos não é zero
            ocultos[chave] = privacidade.NAO_MOSTRADO
        elif 0 < n < privacidade.MINIMO:
            # ao lado de um quadro que conta mais fichas e mostra 5 ou mais, "menos de 5" daria um piso para o número
            maior = sum(q for v, q in quadro.items() if da_linha(v)) >= privacidade.MINIMO
            ocultos[chave] = privacidade.NAO_MOSTRADO if maior else privacidade.MENOS_DE_5
        elif n and any(da_linha(v) for v in escondidas):
            ocultos[chave] = privacidade.NAO_MOSTRADO
        else:
            return escondidas
        ind[chave] = None
        return escondidas

    # os indicadores contam sempre os confirmados (em investigação: os prováveis), qualquer que seja a contagem do filtro
    esconder("obitos", "evolucao_caso", "confirmados", processar.e_obito)
    esconder("obitos_investigacao", "evolucao_caso", "provaveis", processar.e_obito_em_investigacao)
    if "obitos" in ocultos:
        ind["letalidade"], ocultos["letalidade"] = None, privacidade.NAO_MOSTRADO
    # sem resposta nem no quadro do filtro não há o que esconder, e a tela mostra outro indicador no lugar
    if ind["hosp_informado"] or any(r["valor"] in ("Sim", "Não") for r in contagem(ctx.filtro, "hospitalizado")):
        hosp = esconder("hospitalizados", "hospitalizado", "confirmados", lambda v: v == "Sim")
        if hosp is None or hosp:  # a base é Sim + Não: entregaria o que falta
            ind["hosp_informado"] = None
    if ind["variacao"]:  # com os óbitos do ano à mostra, a variação entrega os do ano anterior até a mesma semana
        ind["variacao"] = {**ind["variacao"], "obitos": None}
    return {**ind, "ocultos": ocultos}


# ------------------------------------------------------------- indicadores
def indicadores(f: cq.Filtro, area: tuple[str, ...]) -> dict:
    """Números do topo das telas: notificações, casos, incidência, letalidade..."""
    ind = cq.indicadores(f)
    # sem população que corresponda aos casos (sexo, faixa, notificação) não há incidência
    pop = cq.populacao(f, list(area)) if incidencia_disponivel(f) else 0.0
    casos = ind["notificacoes"] if f.contagem == "todas" else ind[f.contagem]
    ind["casos"] = casos
    ind["incidencia"] = casos * 1e5 / pop if pop else None
    ind["letalidade"] = 100 * ind["obitos"] / ind["confirmados"] if ind["confirmados"] else None
    if not tem_obito_em_investigacao(f.agravo):  # sem a categoria na ficha, "0" enganaria
        ind["obitos_investigacao"] = None
    ind["n_anos"] = f.ano_fim - f.ano_ini + 1
    ind["variacao"] = variacao_ano_anterior(f, area)
    return ind


def fim_semana_epi(ano: int, semana: int) -> date:
    """Último dia (sábado) da semana epidemiológica; a semana 1 é a que contém 4 de janeiro."""
    j4 = date(ano, 1, 4)
    return j4 - timedelta(days=(j4.weekday() + 1) % 7) + timedelta(days=7 * semana - 1)


def variacao_ano_anterior(f: cq.Filtro, area: tuple[str, ...]) -> dict | None:
    """Variação % do último ano do filtro sobre as mesmas semanas epidemiológicas de notificação do anterior.

    Usa o ano de notificação, como os quadros: cada arquivo do DATASUS traz todas as notificações do
    seu ano, então bastam os dois arquivos. None sem semana de referência no ano, sem os dois
    arquivos ou com zero no anterior."""
    y = f.ano_fim
    d = data_referencia(f.agravo)
    if d is None:
        return None
    s = semana_referencia(d)
    if s["ano"] < y:  # o ano escolhido ainda não tem semana terminada
        return None
    if not {y - 1, y} <= set(cq.anos_notificacao_cobertos(f.agravo, ufs_da_serie(f, area))):
        return None
    if s["ano"] > y:  # ano encerrado: compara o ano inteiro
        semana, cortes = 53, [(y - 1, None), (y, None)]
    else:
        semana, cortes = s["semana"], [(y - 1, fim_semana_epi(y - 1, s["semana"])), (y, s["fim"])]
    corte = semana  # notificadas até o fim desta semana (53: o ano inteiro)
    ini, semana = f.sem_ini or 1, min(semana, f.sem_fim or 53)  # com intervalo, só as semanas dele
    if semana < ini:  # a semana de referência ainda não chegou ao intervalo
        return None
    df = cq.totais_por_ano(replace(filtro_da_serie(f, area), ano_ini=y - 1, ano_fim=y), cortes)
    tot = df.set_index("ano").reindex([y - 1, y], fill_value=0)
    out = {"ano": y, "ano_anterior": y - 1, "semana_ini": ini, "semana": semana,
           "intervalo": f.sem_ini is not None, "semana_corte": corte}
    for col in ("notificacoes", "confirmados", "obitos"):
        antes, agora = int(tot.at[y - 1, col]), int(tot.at[y, col])
        out[col] = 100 * (agora - antes) / antes if antes else None
    return out


# ------------------------------------------------------------- municípios
def taxa_suavizada(casos: pd.Series, pa: pd.Series) -> pd.Series:
    """Incidência por 100 mil hab./ano suavizada pelo método bayesiano empírico (Marshall, 1991)."""
    c = pd.to_numeric(casos, errors="coerce").astype(float)
    p = pd.to_numeric(pa, errors="coerce").astype(float)
    ok = np.isfinite(p) & (p > 0) & np.isfinite(c)
    if not ok.any():
        return pd.Series(float("nan"), index=casos.index)
    c, p = c[ok], p[ok]
    m = c.sum() / p.sum()  # taxa média da área
    r = c / p
    s2 = (p * (r - m) ** 2).sum() / p.sum()
    a = max(s2 - m / (p.sum() / len(p)), 0.0)
    peso = a / (a + m / p) if m > 0 else 0.0 * p  # m == 0: evita 0/0
    out = pd.Series(float("nan"), index=casos.index)
    out[ok] = (m + peso * (r - m)) * 1e5
    return out


def incidencia_disponivel(f: cq.Filtro) -> bool:
    """A população do denominador é a de residência, por sexo e faixa: não vale na notificação, com sexo
    ignorado nem com sexo ou faixa num período fora dos anos do arquivo de população por sexo e idade."""
    if not f.por_residencia:
        return False
    if not (f.sexo or f.faixas):
        return True
    ini, fim = cq.anos_populacao_sexo_idade()
    return (set(f.sexo) <= set(SEXO.values()) and set(f.faixas) <= set(FAIXAS)
            and ini <= f.ano_ini and f.ano_fim <= fim)


def texto_grupo(f: cq.Filtro) -> str:
    """Complemento de "população" quando ela é a do grupo filtrado (" do mesmo sexo"...)."""
    if f.sexo and f.faixas:
        return " do mesmo sexo e faixa etária"
    return " do mesmo sexo" if f.sexo else " da mesma faixa etária" if f.faixas else ""


def suavizada_disponivel(f: cq.Filtro) -> bool:
    """A suavização também precisa da população de toda a área: não vale com município escolhido."""
    return incidencia_disponivel(f) and not f.municipios


def proteger_municipios(ctx, t: pd.DataFrame) -> pd.DataFrame:
    """Tabela por município como o site publicado pode mostrar em HIV, aids e sífilis: números escondidos com o texto em
    ``oculto``, no fim e por nome (a posição não revela o tamanho), e sem a suavizada, que usa os casos de todos."""
    if not ctx.protegido:
        return t
    totais = totais_protegidos(ctx)
    t = t.assign(casos=t["cod6"].map(lambda c: totais[c]["casos"]).astype("Int64"),
                 oculto=t["cod6"].map(lambda c: totais[c].get("oculto")), incidencia_suavizada=None)
    t["incidencia"] = t["casos"].astype("Float64") * 1e5 / t["pa"].where(t["pa"] > 0) if incidencia_disponivel(ctx.filtro) else None
    return t.sort_values(["casos", "municipio", "cod6"], ascending=[False, True, True], na_position="last")


def tabela_municipios(f: cq.Filtro, area: tuple[str, ...]) -> pd.DataFrame:
    """Todos os municípios da área (inclusive os sem casos), com casos e incidência."""
    return municipios_com_pa(f, area).drop(columns="pa")


def tabela_regionais(f: cq.Filtro, area: tuple[str, ...]) -> pd.DataFrame:
    """Uma linha por regional de saúde da área, somando os seus municípios."""
    return somar_por_regional(municipios_com_pa(f, area), incidencia_disponivel(f))


def somar_por_regional(t: pd.DataFrame, incidencia: bool) -> pd.DataFrame:
    """Soma casos, óbitos e população dos municípios de cada regional; a incidência é a soma dos casos sobre
    a soma das pessoas-ano (como a do município), vazia se faltar a população de algum município."""
    completa = lambda s: s.sum(min_count=len(s))  # noqa: E731 - um NaN deixa a soma vazia
    r = (t.groupby(["regional_cod", "regional", "uf"], as_index=False)
         .agg(municipios=("cod6", "size"), casos=("casos", "sum"), obitos=("obitos", "sum"),
              populacao=("populacao", completa), pa=("pa", completa)))
    r["incidencia"] = r["casos"] * 1e5 / r["pa"].where(r["pa"] > 0) if incidencia else None
    return r.drop(columns="pa").sort_values(["casos", "regional_cod"], ascending=[False, True])


def municipios_com_pa(f: cq.Filtro, area: tuple[str, ...]) -> pd.DataFrame:
    dados = cq.por_municipio(f)
    base = cq.municipios_da_uf(list(area)).drop(columns="cod7", errors="ignore")  # cod7 só serve ao link do InfoDengue
    if f.municipios:
        base = base[base["cod6"].isin(f.municipios)]
    t = base.merge(dados.drop(columns=["municipio", "uf", "populacao", "incidencia"]), on="cod6", how="left")
    t[["casos", "obitos"]] = t[["casos", "obitos"]].fillna(0).astype(int)
    # sem incidência, a coluna de população mostra a total, não a de um grupo sem taxa
    t = t.merge(cq.populacao_municipios(f if incidencia_disponivel(f) else replace(f, sexo=(), faixas=())),
                on="cod6", how="left")
    # sem população: vazio, não infinito
    t["incidencia"] = t["casos"] * 1e5 / t["pa"].where(t["pa"] > 0) if incidencia_disponivel(f) else None
    t["incidencia_suavizada"] = taxa_suavizada(t["casos"], t["pa"]) if suavizada_disponivel(f) else None
    return t.sort_values(["casos", "incidencia", "cod6"], ascending=[False, False, True])


# ------------------------------------------------------------- canal endêmico


def anos_epi_cobertos(anos_notificacao: list[int]) -> list[int]:
    """Anos epidemiológicos Y com Y e Y+1 baixados (parte dos casos de Y chega em janeiro de Y+1)."""
    ok = set(anos_notificacao)
    return sorted(y for y in ok if y + 1 in ok)


CANAL_ANOS = 7          # anos anteriores usados como histórico
CANAL_MINIMO = 5        # menos anos válidos que isso: sem canal
CANAL_EPIDEMICO = 1.5   # ano com total acima disso x mediana é epidêmico


def anos_do_canal(totais: pd.DataFrame, ano_ref: int, cobertos: list[int] | pd.DataFrame) -> pd.DataFrame:
    """Anos do histórico de cada série, marcando os epidêmicos; só séries com anos suficientes."""
    cob = pd.DataFrame({"ano_epi": cobertos}) if isinstance(cobertos, list) else cobertos
    grupos = [c for c in cob.columns if c != "ano_epi"]
    ch = grupos or ["_g"]
    cob = cob.assign(_g=0) if not grupos else cob
    cand = cob[cob["ano_epi"] < ano_ref].sort_values([*ch, "ano_epi"]).groupby(ch).tail(CANAL_ANOS)
    tot = totais.assign(_g=0) if not grupos else totais
    cand = cand.merge(tot[[*ch, "ano_epi", "casos"]], on=[*ch, "ano_epi"], how="left")
    cand["casos"] = cand["casos"].fillna(0)
    med = cand.groupby(ch)["casos"].transform("median")  # uma vez, sobre os candidatos iniciais
    cand["excluido"] = (med > 0) & (cand["casos"] > CANAL_EPIDEMICO * med)
    validos = (~cand["excluido"]).groupby([cand[c] for c in ch]).transform("sum")
    cand = cand[validos >= CANAL_MINIMO]
    return cand[[*grupos, "ano_epi", "excluido"]].sort_values([*grupos, "ano_epi"]).reset_index(drop=True)


def faixa_esperada(semana: pd.DataFrame, anos: pd.DataFrame,
                   semanas: tuple[int, ...] = tuple(range(1, 54))) -> pd.DataFrame:
    """Quartis (lineares) dos casos por semana nos anos usados de cada série; semana sem registro vale 0."""
    grupos = [c for c in anos.columns if c not in ("ano_epi", "excluido")]
    ch = grupos or ["_g"]
    usados = anos.loc[~anos["excluido"], [*grupos, "ano_epi"]]
    if usados.empty:  # sem histórico suficiente
        return pd.DataFrame(columns=[*grupos, "sem_epi", "q1", "mediana", "q3"])
    sem = semana.assign(_g=0) if not grupos else semana
    usados = usados.assign(_g=0) if not grupos else usados
    calc = sorted({min(w, 52) for w in semanas})  # a 53 usa a faixa da 52
    base = usados.merge(pd.DataFrame({"sem_epi": calc}), how="cross")
    base = base.merge(sem[[*ch, "ano_epi", "sem_epi", "casos"]], on=[*ch, "ano_epi", "sem_epi"], how="left")
    base["casos"] = base["casos"].fillna(0)
    q = base.groupby([*ch, "sem_epi"])["casos"].quantile([0.25, 0.5, 0.75], interpolation="linear").unstack()
    q.columns = ["q1", "mediana", "q3"]
    q = q.reset_index().rename(columns={"sem_epi": "_s"})
    pedidas = pd.DataFrame({"sem_epi": list(semanas), "_s": [min(w, 52) for w in semanas]})
    q = q.merge(pedidas, on="_s").drop(columns="_s")
    return q[[*grupos, "sem_epi", "q1", "mediana", "q3"]].sort_values([*grupos, "sem_epi"]).reset_index(drop=True)


def ufs_da_serie(f: cq.Filtro, area: tuple[str, ...]) -> tuple[str, ...]:
    """UFs que a contagem da série cobre: as escolhidas, as dos municípios escolhidos ou a área."""
    if f.ufs:
        return f.ufs
    if f.municipios:
        return tuple(sorted({config.UFS[m[:2]] for m in f.municipios if m[:2] in config.UFS}))
    return area


def filtro_da_serie(f: cq.Filtro, area: tuple[str, ...]) -> cq.Filtro:
    """Sem UF nem município, restringe à área cuja cobertura é conferida."""
    return f if f.ufs or f.municipios else replace(f, ufs=area)


def curva_semanal(f: cq.Filtro, area: tuple[str, ...]) -> pd.DataFrame:
    """Casos por semana dos anos do período. Sem intervalo de semanas, conta como a faixa histórica: as fichas de cada
    ano notificadas do ano anterior (semana 1, em dezembro) ao seguinte, nos arquivos baixados."""
    fs = filtro_da_serie(f, area)
    if f.sem_ini is not None:  # com intervalo só vale a ficha notificada no ano da semana
        return cq.por_semana(fs)
    # sem o arquivo do próprio ano, as poucas fichas dele que estão no arquivo vizinho pareceriam o ano inteiro
    baixados = cq.anos_notificacao_cobertos(f.agravo, ufs_da_serie(f, area))
    sem = cq.por_semana(replace(fs, ano_ini=f.ano_ini - (f.ano_ini in baixados),
                                ano_fim=f.ano_fim + (f.ano_fim in baixados), ate_ano_seguinte=True))
    return sem[sem["ano_epi"].between(f.ano_ini, f.ano_fim)]


def canal_endemico(f: cq.Filtro, area: tuple[str, ...]) -> tuple[dict | None, str | None]:
    """(canal, motivo): faixa esperada por semana; sem ela, "sem_cobertura" (menos de 5 anos
    anteriores baixados) ou "poucos_anos_validos" (menos de 5 depois de tirar os epidêmicos)."""
    ano = f.ano_fim
    baixados = cq.anos_notificacao_cobertos(f.agravo, ufs_da_serie(f, area))
    candidatos = sorted(a for a in anos_epi_cobertos(baixados) if a < ano)[-CANAL_ANOS:]  # ano sem dado não vira zero
    if len(candidatos) < CANAL_MINIMO:
        return None, "sem_cobertura"
    # sem o intervalo de semanas: os anos epidêmicos são escolhidos pelo total do ano (regra do canal)
    vizinhos = f.sem_ini is None  # mesma regra de curva_semanal
    sem = cq.por_semana(replace(filtro_da_serie(f, area), ano_ini=min(candidatos) - vizinhos, ano_fim=ano,
                                sem_ini=None, sem_fim=None, ate_ano_seguinte=vizinhos))
    tot = sem.groupby("ano_epi", as_index=False)["casos"].sum()
    anos = anos_do_canal(tot, ano, candidatos)
    faixa = faixa_esperada(sem, anos)
    if faixa.empty:
        return None, "poucos_anos_validos"
    if f.sem_ini is not None:
        # como a curva filtrada, só fichas com a semana no ano da notificação; 1 a 53 porque a 53 usa a faixa da 52
        sem = cq.por_semana(replace(filtro_da_serie(f, area), ano_ini=min(candidatos), ano_fim=ano, sem_ini=1, sem_fim=53))
        faixa = faixa_esperada(sem, anos, tuple(range(f.sem_ini, f.sem_fim + 1)))
    return {"ano": ano, "ano_coberto": ano in baixados,
            "anos": [int(a) for a in anos.loc[~anos["excluido"], "ano_epi"]],
            "excluidos": [int(a) for a in anos.loc[anos["excluido"], "ano_epi"]],
            "semanas": registros(faixa)}, None


# ------------------------------------------------------------- alerta por município
def data_referencia(agravo: str) -> date | None:
    """A mais antiga entre a data dos arquivos e a última notificação (a que existir)."""
    if not cq.tem_dados(agravo):  # sem arquivo baixado não há semana de referência
        return None
    # o max(data_notificacao) lê o agravo inteiro; a chave do cache já muda com o inventário
    return cache.memo(("data_referencia", agravo), lambda: min(
        (d for d in (data_dos_arquivos(agravo), cq.ultima_notificacao(agravo)) if d), default=None))


def semana_referencia(data: date) -> dict:
    """Semana epidemiológica (domingo a sábado) que contém ``data`` menos 7 dias: já terminou no calendário."""
    d = pd.Timestamp(data - timedelta(days=7))
    ano, semana = semana_epidemiologica(pd.Series([d]))
    inicio = (d - pd.Timedelta(days=(d.day_of_week + 1) % 7)).date()
    return {"ano": int(ano.iloc[0]), "semana": int(semana.iloc[0]), "inicio": inicio, "fim": inicio + timedelta(days=6)}


def semanas_do_ano(ano: int) -> int:
    """Número da última semana epidemiológica de ``ano`` (52 ou 53)."""
    a, s = semana_epidemiologica(pd.Series(pd.date_range(f"{ano}-12-25", f"{ano}-12-31")))
    return int(s[a == ano].max())


def semanas_encerradas(f: cq.Filtro, area: tuple[str, ...]) -> dict[str, int]:
    """{ano epidemiológico: última semana com contagem completa} na série semanal do recorte.

    Até essa semana, semana sem linha teve zero casos (a consulta só devolve semanas com casos); depois dela, ainda
    não chegou. Fica de fora o ano sem os arquivos de notificação necessários: ali a falta de linha não é zero.
    Com intervalo de semanas só contam fichas com a semana no ano da notificação: basta o arquivo do próprio ano;
    se ele foi gerado antes de o ano acabar, vale até a última semana encerrada nele."""
    d = data_referencia(f.agravo)
    if d is None:
        return {}
    ref = semana_referencia(d)
    baixados = cq.anos_notificacao_cobertos(f.agravo, ufs_da_serie(f, area))
    cobertos, limite = set(anos_epi_cobertos(baixados)), {}
    if f.sem_ini is not None:
        cobertos, inv = set(baixados), processar.ler_inventario()
        for a in baixados:
            gerado = processar.data_do_arquivo(inv.get(f"{f.agravo}_{a}", {}))  # sem data, não há como saber
            if gerado and gerado.year <= a:  # as últimas semanas não chegaram: mesma regra de ``data_referencia``
                fim = semana_referencia(min(gerado, cq.ultima_notificacao(f.agravo, a) or gerado))
                limite[a] = fim["semana"] if fim["ano"] == a else 0
    r = {a: semanas_do_ano(a) for a in range(f.ano_ini, min(f.ano_fim, ref["ano"] - 1) + 1) if a in cobertos}
    ref_coberta = semana_coberta(ref, d, baixados) if f.sem_ini is None else ref["ano"] in cobertos
    if f.ano_ini <= ref["ano"] <= f.ano_fim and ref_coberta:
        r[ref["ano"]] = ref["semana"]
    r = {a: min(s, limite.get(a, 53), f.sem_fim or 53) for a, s in r.items()}
    return {str(a): s for a, s in r.items() if s}


SEMANAS_INCOMPLETAS = 4  # regra fixa: a maior parte das fichas é digitada até 4 semanas depois dos sintomas


def semanas_incompletas(f: cq.Filtro, area: tuple[str, ...]) -> dict | None:
    """A semana da data de referência (mesmo em curso) e as 3 anteriores: ainda recebem fichas atrasadas.

    Só as do ano epidemiológico dessa data e do intervalo do filtro: o eixo da curva é o mesmo para todos os anos, e
    a semana 52 do ano anterior seria lida como a deste. None sem semana a marcar, se falta na área o arquivo de
    notificação dela (não é atraso) ou se o ano já estava fechado quando o arquivo foi gerado."""
    d = data_referencia(f.agravo)
    if d is None:
        return None
    dias = pd.Series([pd.Timestamp(d - timedelta(weeks=k)) for k in reversed(range(SEMANAS_INCOMPLETAS))])
    anos, sem = semana_epidemiologica(dias)
    ano = int(anos.iloc[-1])
    inicio = d - timedelta(days=(d.weekday() + 1) % 7)  # domingo
    if not f.ano_ini <= ano <= f.ano_fim or not semana_coberta(
            {"inicio": inicio}, d, cq.anos_notificacao_cobertos(f.agravo, ufs_da_serie(f, area))):
        return None
    # arquivo gerado depois de janeiro do ano seguinte já recebeu as fichas atrasadas; sem data, não há como saber
    gerado = processar.data_do_arquivo(processar.ler_inventario().get(f"{f.agravo}_{d.year}", {}))
    if gerado and gerado > date(d.year + 1, 1, 31):
        return None
    semanas = [int(s) for s in sem[(anos == ano) & sem.between(f.sem_ini or 1, f.sem_fim or 53)]]
    return {"ano": ano, "semanas": semanas} if semanas else None


def janela_pendencias(s: dict) -> tuple[int, int]:
    """Anos de notificação a consultar para a semana ``s``: o anterior e o dela (o seguinte se for a 53)."""
    return (s["ano"] - 1, s["ano"] + 1) if s["semana"] == 53 else (s["ano"] - 1, s["ano"])


def semana_coberta(s: dict, data_ref: date, anos_notificacao: list[int]) -> bool:
    """Todos os anos de notificação em que caem fichas da semana estão baixados."""
    return set(range(s["inicio"].year, data_ref.year + 1)) <= set(anos_notificacao)


def semana_no_intervalo(f: cq.Filtro, semana: int) -> bool:
    """A semana está no intervalo de semanas do filtro (sem intervalo, qualquer uma)."""
    return f.sem_ini is None or f.sem_ini <= semana <= f.sem_fim


def nivel_alerta(casos: pd.Series, q1: pd.Series, q3: pd.Series) -> pd.Series:
    """"acima" (casos > q3), "abaixo" (casos < q1) ou "dentro" da faixa histórica."""
    return pd.Series(np.select([casos > q3, casos < q1], ["acima", "abaixo"], "dentro"), index=casos.index)


def alerta_municipios(f: cq.Filtro, area: tuple[str, ...]) -> tuple[dict | None, pd.DataFrame]:
    """(semana de referência, nível de cada município da área). Sem nível, ``alerta`` é None e ``alerta_motivo`` diz por
    quê, como em ``canal_endemico``; se nenhum município tem histórico, a semana é None."""
    colunas = ["cod6", "casos_semana", "q1", "esperado_ate", "alerta", "alerta_motivo", "faixa_zero"]
    vazio = (None, pd.DataFrame(columns=colunas))
    data = data_referencia(f.agravo)
    if data is None:
        return vazio
    s = semana_referencia(data)
    ano, sem = s["ano"], s["semana"]
    if not f.ano_ini <= ano <= f.ano_fim or not semana_no_intervalo(f, sem):
        return vazio
    f = replace(f, sem_ini=None, sem_fim=None)  # o histórico da semana usa o ano inteiro, como o canal
    base = cq.municipios_da_uf(list(area))
    if f.municipios:
        base = base[base["cod6"].isin(f.municipios)]
    baixados = {uf: cq.anos_notificacao_cobertos(f.agravo, (uf,)) for uf in base["uf"].unique()}
    por_uf = pd.DataFrame([(uf, a) for uf, b in baixados.items() for a in anos_epi_cobertos(b)],
                          columns=["uf", "ano_epi"])
    cobertos = base[["cod6", "uf"]].merge(por_uf, on="uf")[["cod6", "ano_epi"]]
    cand = cobertos[cobertos["ano_epi"] < ano]
    anos_na_uf = base["cod6"].map(cand.groupby("cod6").size()).fillna(0)
    base = base.assign(falta=np.where(anos_na_uf < CANAL_MINIMO, "sem_cobertura", "poucos_anos_validos"))
    sem_nivel = None, base.rename(columns={"falta": "alerta_motivo"}).reindex(columns=colunas)
    if cand.empty:
        return sem_nivel
    # a consulta começa no menor candidato de todas as UFs: ano não consultado não pode virar zero
    menor = int(cand.sort_values(["cod6", "ano_epi"]).groupby("cod6").tail(CANAL_ANOS)["ano_epi"].min())
    fh = replace(f, ano_ini=menor, ano_fim=ano, contagem="provaveis")
    semanas = (52, 53) if sem == 53 else (sem,)
    hist = cq.semana_por_municipio(fh, semanas)
    anos = anos_do_canal(cq.totais_por_municipio(fh), ano, cobertos)
    faixa = faixa_esperada(hist, anos, semanas=(sem,))
    if faixa.empty:
        return sem_nivel
    atual = cq.semana_por_municipio(replace(f, ano_ini=s["inicio"].year, ano_fim=ano + 1, contagem="provaveis"), (sem,))
    atual = atual[(atual["ano_epi"] == ano) & (atual["sem_epi"] == sem)][["cod6", "casos"]]
    r = base[["cod6", "uf", "falta"]].merge(faixa[["cod6", "q1", "q3"]], on="cod6", how="left").merge(atual, on="cod6", how="left")
    semana_ok = r["uf"].map({uf: semana_coberta(s, data, b) for uf, b in baixados.items()}).astype(bool)
    # 0 só vale com a semana baixada; sem o arquivo, falta de dado não pode virar zero
    r["casos"] = r["casos"].fillna(0).astype(int).astype(object).where(semana_ok, None)
    ok = r["q3"].notna() & semana_ok
    r["alerta_motivo"] = pd.Series(np.select([r["q3"].isna(), ~semana_ok], [r["falta"], "semana_nao_baixada"], ""),
                                   index=r.index).astype(object).where(lambda m: m != "", None)
    r["alerta"] = pd.Series(np.where(ok, nivel_alerta(r["casos"].fillna(0), r["q1"], r["q3"]), None), index=r.index, dtype=object)
    r["faixa_zero"] = ok & (r["q3"] == 0)
    r = r.rename(columns={"casos": "casos_semana", "q3": "esperado_ate"})
    return s, r[colunas].sort_values("cod6").reset_index(drop=True)


# ------------------------------------------------------------- exige atenção
_ORDEM_ESTADO = {"acima": 0, "dentro": 1, "abaixo": 1, "sem_historico": 2, "sem_dados_periodo": 3, "erro": 4}


def _item_sem_nivel(a: str, estado: str, semana: dict | None = None, motivo: str | None = None,
                    arquivo: dict | None = None) -> dict:
    return {"agravo": a, "nome": cat.obter(a).nome, "semana": semana, "estado": estado, "motivo_historico": motivo,
            "casos": None, "esperado_ate": None, "faixa_zero": False, "municipios_acima": [], "em_aberto_60": None,
            "arquivo": arquivo}


def atencao_item(a: str, ctx) -> dict:
    """Nível da semana de referência do agravo ``a`` no recorte de ``ctx`` (sem ocultar contagens)."""
    d = data_referencia(a)
    if d is None:
        return _item_sem_nivel(a, "sem_dados_periodo")
    s = semana_referencia(d)
    f = replace(ctx.filtro, agravo=a, ano_ini=s["ano"], ano_fim=s["ano"], contagem="provaveis", sem_ini=None,
                sem_fim=None)
    if not semana_coberta(s, d, cq.anos_notificacao_cobertos(a, ufs_da_serie(f, ctx.area))):
        return _item_sem_nivel(a, "sem_dados_periodo", s)
    # o último ano que a semana exige baixado; no inventário pode haver um mais novo, ainda sem fichas
    arquivo = {"ano": d.year, "data": processar.data_do_arquivo(processar.ler_inventario().get(f"{a}_{d.year}", {}))}
    ini, fim = janela_pendencias(s)
    disp = cache.memo(("classificacao", a, ini, fim), lambda: cq.classificacao_disponivel(a, ini, fim))  # lê o agravo inteiro
    if disp is None:  # inventário coberto, mas nenhuma ficha nos anos: 0 casos seria falso
        return _item_sem_nivel(a, "sem_dados_periodo", s, arquivo=arquivo)
    pend = cq.em_aberto_60(replace(filtro_da_serie(f, ctx.area), ano_ini=ini, ano_fim=fim), d) if disp else None
    canal, motivo = canal_endemico(f, ctx.area)
    if canal is None:
        return {**_item_sem_nivel(a, "sem_historico", s, motivo, arquivo), "em_aberto_60": pend}
    sem = curva_semanal(f, ctx.area)  # a mesma contagem da faixa
    casos = int(sem.loc[sem["sem_epi"] == s["semana"], "casos"].sum())
    faixa = next(x for x in canal["semanas"] if x["sem_epi"] == s["semana"])
    q1, q3 = faixa["q1"], faixa["q3"]
    nomes = nomes_municipios()
    al = alerta_municipios(f, ctx.area)[1]
    al = al[al["alerta"] == "acima"].sort_values(["casos_semana", "cod6"], ascending=[False, True])
    return {**_item_sem_nivel(a, str(nivel_alerta(pd.Series([casos]), pd.Series([q1]), pd.Series([q3])).iloc[0]), s, arquivo=arquivo),
            "casos": casos, "esperado_ate": float(q3), "faixa_zero": bool(q3 == 0),
            "municipios_acima": [{"cod6": r.cod6, "municipio": nomes.get(r.cod6, r.cod6),
                                  "casos_semana": int(r.casos_semana), "esperado_ate": float(r.esperado_ate),
                                  "faixa_zero": bool(r.faixa_zero)} for r in al.itertuples()],
            "em_aberto_60": pend}


def _sem_contagens(i: dict, restrito: bool) -> dict:
    """D7: no site publicado, o nível fica e o número por município não (nem o do item, com município)."""
    i = {**i, "municipios_acima": [{**m, "casos_semana": None, "esperado_ate": None}
                                   for m in sorted(i["municipios_acima"], key=lambda m: m["cod6"])]}
    if restrito:
        i.update(casos=None, esperado_ate=None, em_aberto_60=None)
    return i


def _item_restrito(ctx, i: dict) -> bool:
    """``restrito`` para o agravo do item, no ano da semana mostrada e no período das fichas em aberto."""
    if not i["semana"]:
        return ctx.restrito
    fim = i["semana"]["ano"]
    return any(restrito(replace(ctx, filtro=replace(ctx.filtro, agravo=i["agravo"], ano_ini=ini, ano_fim=fim, sem_ini=None,
                                                    sem_fim=None))) for ini in (fim, janela_pendencias(i["semana"])[0]))


def atencao(ctx) -> dict:
    """Agravos baixados com o nível da semana, os municípios acima do esperado e as pendências."""
    agravos = [a for a in cq.agravos_disponiveis() if not (ctx.publico and a in cat.SO_LOCAL)]
    # agravo, anos, semanas e contagem não valem
    recorte = replace(ctx.filtro, agravo="", ano_ini=0, ano_fim=0, contagem="", sem_ini=None, sem_fim=None)
    itens = []
    for a in agravos:
        try:
            itens.append(cache.memo(("atencao_item", a, recorte, ctx.area), lambda a=a: atencao_item(a, ctx)))
        except Exception:
            log.exception("Falha ao calcular o que exige atenção em %s", a)
            itens.append(_item_sem_nivel(a, "erro"))

    def ordem(i):  # no site publicado, ordenar pelo excesso entregaria os números escondidos
        excesso = i["casos"] - i["esperado_ate"] if i["estado"] == "acima" and not ctx.publico else 0
        return _ORDEM_ESTADO[i["estado"]], -excesso, i["agravo"]
    itens.sort(key=ordem)
    fora = []
    if ctx.publico:
        # em HIV, aids e sífilis, o nível da semana de um município pequeno já diria que há caso nele
        fora = [i["nome"] for i in itens if i["agravo"] in cat.TOTAL_PROTEGIDO and _item_restrito(ctx, i)]
        itens = [_sem_contagens({**i, "municipios_acima": []} if i["agravo"] in cat.TOTAL_PROTEGIDO else i, ctx.restrito)
                 for i in itens if i["nome"] not in fora]
    # o cabeçalho segue os níveis mostrados; sem nenhum, a semana mais recente que houver
    com_nivel = [i["semana"] for i in itens if i["semana"] and _ORDEM_ESTADO[i["estado"]] < 2]
    semanas = com_nivel or [i["semana"] for i in itens if i["semana"]]
    return {"semana": max(semanas, key=lambda s: (s["ano"], s["semana"]), default=None),
            "contagens_ocultas": ctx.publico, "contagem": "nao_descartadas",
            "contagem_texto": "notificações não descartadas", "itens": itens, "nao_mostrados": fora}


def nomes_municipios() -> dict[str, str]:
    """Código IBGE (6 dígitos) -> "Município (UF)"."""
    def calcular():
        df = cq._q("SELECT cod6, municipio || ' (' || uf || ')' n FROM mun")
        return dict(zip(df["cod6"], df["n"], strict=True))
    return cache.memo("nomes_mun", calcular)


def qualidade(ctx) -> dict:
    return cache.memo(("qualidade", ctx), lambda: cq.qualidade(ctx.filtro, data_dos_arquivos(ctx.filtro.agravo)))


def qualidade_por_unidade(ctx) -> list[dict] | None:
    """Tabela por unidade notificadora, com o nome dela (``None`` se não houver) e o do município, até a data dos quadros da tela.
    Fora do cache: com o Brasil inteiro são dezenas de milhares de linhas por filtro."""
    linhas = cq.qualidade_por_unidade(ctx.filtro, qualidade(ctx)["referencia"])
    nomes = nomes_municipios()
    unidades = {}
    try:
        if linhas:
            unidades = cq.nomes_unidades([u["unidade"] for u in linhas])
    except duckdb.Error:  # tabela ausente ou estragada: a tela e a planilha seguem só com os códigos
        log.exception("Falha ao ler os nomes das unidades de saúde")
    for u in linhas or []:
        u["nome"] = unidades.get(u["unidade"])
        cod = u.pop("mun_not")
        u["municipio"] = nomes.get(cod, cod)
    return linhas


def trocar_codigos_municipio(df: pd.DataFrame) -> pd.DataFrame:
    nomes = nomes_municipios()
    for col in ("mun_not", "mun_res"):
        if col in df:
            df[col] = df[col].map(lambda c: nomes.get(c, c))
    return df


# ------------------------------------------------------------- textos simples
# colunas derivadas que podem ter "Ign/Branco" e parecidos (ver rotulos.valor_simples)
COLS_TEXTO = ("sexo", "raca", "faixa_etaria", "classificacao", "situacao", "criterio_confirmacao",
              "evolucao_caso", "hospitalizado")


def simplificar(df: pd.DataFrame, ordenar: bool = True) -> pd.DataFrame:
    """Troca os rótulos de "sem resposta" por "Não informado" e soma os que viraram iguais."""
    if df.empty:
        return df
    df = df.assign(valor=df["valor"].map(rotulos.valor_simples))
    extras = {c: "min" for c in df.columns if c not in ("valor", "casos")}
    df = df.groupby("valor", as_index=False, sort=False).agg({"casos": "sum", **extras})
    return df.sort_values(["casos", "valor"], ascending=[False, True]) if ordenar else df


def contagem(f: cq.Filtro, coluna: str, ignorar_confirmado: bool = False) -> list[dict]:
    return registros(simplificar(cq.contagem(f, coluna, ignorar_confirmado)))


def textos_simples(df: pd.DataFrame) -> pd.DataFrame:
    for col in COLS_TEXTO:
        if col in df:
            df[col] = df[col].map(rotulos.valor_simples)
    return df


# ------------------------------------------------------------- pessoas indígenas, imigrantes e infecção fora do Brasil
CIDADES_FRONTEIRA = {"140045", "140015"}  # Pacaraima e Bonfim (código do IBGE, 6 dígitos)


def _pct(parte: int, base: int) -> float | None:
    return round(100 * parte / base, 1) if base else None


def indigenas(f: cq.Filtro, area: tuple[str, ...]) -> dict | None:
    """Casos em pessoas indígenas, no total e por município; a base não conta raça/cor não informada."""
    r = cq.raca_por_municipio(f)
    if r is None:
        return None
    d, fora = r
    valor = d["valor"].map(rotulos.valor_simples)
    d["indigenas"] = d["casos"].where(valor.isin(["Indigena", "Indígena"]), 0)  # sem acento no TabNet
    d["nao_informado"] = d["casos"].where(valor == rotulos.NAO_INFORMADO, 0)
    campos = ["casos", "indigenas", "nao_informado"]
    # como na tabela do mapa: também os municípios da área sem nenhum caso
    base = cq.municipios_da_uf(list(area))["cod6"]
    if f.municipios:
        base = base[base.isin(f.municipios)]
    t = d.groupby("cod6")[campos].sum()
    t = t.reindex(t.index.union(base), fill_value=0).rename_axis("cod6").reset_index()
    t = t.sort_values(["indigenas", "casos", "cod6"], ascending=[False, False, True])
    nomes = nomes_municipios()

    def linha(casos: int, ind: int, sem: int) -> dict:
        return {"casos": int(casos), "indigenas": int(ind), "base": int(casos - sem), "pct": _pct(ind, casos - sem),
                "nao_informado": int(sem)}
    return {"total": linha(*(d[c].sum() for c in campos)), "anos_sem_campo": fora,
            "municipios": [{"cod6": m.cod6, "fronteira": m.cod6 in CIDADES_FRONTEIRA,
                            "municipio": nomes.get(m.cod6, f"Código {m.cod6}") if m.cod6 else "Município não informado",
                            **linha(m.casos, m.indigenas, m.nao_informado)} for m in t.itertuples()]}


def imigrantes(f: cq.Filtro) -> dict | None:
    """Casos em imigrantes, pela pergunta que só a ficha da tuberculose tem (1 Sim, 2 Não).
    Vazio, 0 e 9 (ignorado) são "não informado" e ficam fora da base."""
    r = cq.por_codigo(f, "POP_IMIG")
    if r is None:
        return None
    d, fora = r
    casos = d.set_index("codigo")["casos"]
    total, sim = int(casos.sum()), int(casos.get("1", 0))
    base = sim + int(casos.get("2", 0))
    return {"casos": total, "imigrantes": sim, "base": base, "pct": _pct(sim, base), "nao_informado": total - base,
            "anos_sem_campo": fora}


def pais_infeccao(f: cq.Filtro) -> dict | None:
    """Casos com provável infecção fora do Brasil, por país. Código vazio, 0 ou fora da tabela
    oficial é "não informado": nunca conta como infecção no Brasil."""
    r = cq.por_codigo(f, "COPAISINF")
    if r is None:
        return None
    d, fora = r
    pais = ler_cnv("paisnet.cnv").mapear(d["codigo"]).astype(str).str.upper()  # a tabela repete nomes ("MACAU", "Macau")
    # sem rótulo na tabela, o conversor devolve "Código N"; a tabela também tem um código "Não Informado"
    vazio = pais.str.startswith("CÓDIGO ") | (pais.map(rotulos.valor_simples) == rotulos.NAO_INFORMADO)
    d["pais"] = pais.mask(vazio)
    por_pais = d.groupby("pais", as_index=False)["casos"].sum()  # os não informados ficam fora
    ext = por_pais[por_pais["pais"] != "BRASIL"]
    total, base, fora_br = int(d["casos"].sum()), int(por_pais["casos"].sum()), int(ext["casos"].sum())
    return {"casos": total, "brasil": base - fora_br, "exterior": fora_br, "base": base, "pct": _pct(fora_br, base),
            "nao_informado": total - base, "anos_sem_campo": fora,
            "paises": registros(ext.sort_values(["casos", "pais"], ascending=[False, True]))}


# ------------------------------------------------------------- variáveis da ficha
# geografia já está no mapa e nos filtros; ID_AGRAVO é igual em todas as linhas do arquivo
_CAMPOS_FORA = {"ID_AGRAVO", "ID_MUNICIP", "ID_MN_RESI", "ID_UNIDADE", "SG_UF", "SG_UF_NOT",
                "ID_REGIONA", "ID_RG_RESI", "ID_PAIS"}
_CNV_FORA = ("munic", "uf", "regiao", "rmetri", "nhe", "anos", "meses", "semana", "trime", "mun", "capital")


def variaveis(agravo: str) -> list[VariavelDef]:
    """Variáveis do .def do TabNet que existem nos dados baixados.

    A posição nesta lista é o ``id`` usado pela interface.
    """
    existentes = set(cq.colunas(agravo))
    return [v for v in variaveis_da_ficha(agravo) if v.campo in existentes]


def variaveis_da_ficha(agravo: str) -> list[VariavelDef]:
    """Variáveis do .def do TabNet que a tela pode listar, existam ou não nos dados baixados."""
    lista = [v for v in ler_def(cat.obter(agravo).arquivo_def or "")
             if v.campo not in _CAMPOS_FORA and not v.cnv.lower().startswith(_CNV_FORA)]
    # a ficha genérica (notindivinet.def) traz uma versão do campo para cada doença
    # ("Evolução AIDS Adulto", "Clas. Fin. PFA"...); fica só a de "Outros Agravos"
    genericos = {v.campo for v in lista if "outros agravos" in v.rotulo.lower()}
    return [v for v in lista if v.campo not in genericos or "outros agravos" in v.rotulo.lower()]


def lista_variaveis(agravo: str) -> list[dict]:
    """Variáveis com nome amigável e grupo, já na ordem em que aparecem na tela."""
    vs = variaveis(agravo)
    itens = [{"id": i, "nome": rotulos.nome_amigavel(v.rotulo, v.campo, v.cnv),
              "grupo": rotulos.grupo(v.rotulo, v.campo), "rotulo": v.rotulo, "campo": v.campo}
             for i, v in enumerate(vs)]
    # dois itens com o mesmo nome: acrescenta o rótulo do TabNet para diferenciar
    repetidos: dict[str, int] = {}
    for it in itens:
        repetidos[it["nome"]] = repetidos.get(it["nome"], 0) + 1
    for it in itens:
        if repetidos[it["nome"]] > 1:
            it["nome"] = f"{it['nome']} – {it['rotulo']}"
    ordem = {g: i for i, g in enumerate(rotulos.GRUPOS)}
    preferido = {i for i, v in enumerate(vs) if v.cnv.lower() in rotulos.PREFERIDOS}
    return sorted(itens, key=lambda it: (ordem.get(it["grupo"], len(ordem)), it["id"] not in preferido, it["id"]))
