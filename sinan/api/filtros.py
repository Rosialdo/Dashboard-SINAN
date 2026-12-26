"""Filtros do painel: lê os parâmetros da URL e monta o ``consultas.Filtro``.

As rotas recebem o resultado como dependência do FastAPI:

    def api_visao(ctx: Filtros): ...
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Annotated, Literal

from fastapi import Depends, Query, Request

from .. import agravos as cat
from .. import config
from .. import consultas as cq
from . import cache
from .respostas import ErroUsuario

ARBOVIROSES = {"DENG", "CHIK", "ZIKA"}  # as únicas com contagem de "casos prováveis"

UF_NOME = {"AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá", "BA": "Bahia", "CE": "Ceará",
           "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão",
           "MG": "Minas Gerais", "MS": "Mato Grosso do Sul", "MT": "Mato Grosso", "PA": "Pará",
           "PB": "Paraíba", "PE": "Pernambuco", "PI": "Piauí", "PR": "Paraná", "RJ": "Rio de Janeiro",
           "RN": "Rio Grande do Norte", "RO": "Rondônia", "RR": "Roraima", "RS": "Rio Grande do Sul",
           "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo", "TO": "Tocantins"}


@dataclass(frozen=True)
class Contexto:
    """Filtro da consulta + área usada no cálculo da população (UFs)."""
    filtro: cq.Filtro
    area: tuple[str, ...]
    publico: bool = False
    um_municipio: bool = False  # as UFs do recorte têm, juntas, um só município (o DF)

    @property
    def restrito(self) -> bool:
        """Site publicado com recorte municipal: variáveis sensíveis não aparecem (privacidade)."""
        return self.publico and (bool(self.filtro.municipios) or self.um_municipio)

    @property
    def protegido(self) -> bool:
        """Site publicado, agravo em que o próprio total por município é sensível (HIV, aids e sífilis)."""
        return self.publico and self.filtro.agravo in cat.TOTAL_PROTEGIDO


# o canal endêmico não depende do ano inicial: o servidor guarda mais anos sem a tela crescer
ANOS_PADRAO = 6

def lista(valor: str | None) -> tuple[str, ...]:
    """"RR,AM" -> ("RR", "AM")."""
    return tuple(x for x in (valor or "").split(",") if x)


def area_base() -> list[str]:
    """UFs escolhidas na tela "Baixar dados" (sem o "BR")."""
    return [u for u in config.carregar_config()["ufs"] if u in config.UFS.values()]


def um_municipio(ufs: tuple[str, ...]) -> bool:
    """As UFs do recorte têm um só município? Escolher o DF é o mesmo que escolher Brasília (ISSUE #109)."""
    base = [] if "BR" in config.carregar_config()["ufs"] else area_base()
    # uma UF de fora da base (ou que não existe) ao lado do DF quase não soma fichas: não tira a restrição
    recorte = [u for u in ufs if u in base] or list(ufs) or base
    return len(cq.municipios_da_uf(recorte)) == 1


def anos(agravo: str) -> list[int]:
    return cache.memo(("anos", agravo), lambda: cq.anos(agravo))


def ufs_presentes(agravo: str) -> list[str]:
    return cache.memo(("ufs", agravo), lambda: cq.ufs_presentes(agravo))


def so_local(request: Request, agravo: str) -> None:
    """No site publicado, bases que não são do SINAN (ex.: SRAG) não respondem."""
    if request.app.state.publico and agravo in cat.SO_LOCAL:
        raise ErroUsuario(f"{cat.nome(agravo)} só está disponível no painel instalado no computador.")


def semanas(ini: int | None, fim: int | None, publico: bool) -> tuple[int | None, int | None]:
    """Intervalo de semanas epidemiológicas do filtro; (None, None) é o ano inteiro."""
    # no site publicado, uma semana só daria a contagem semanal por município, que ali fica escondida
    if publico or (ini is None and fim is None):
        return None, None
    ini, fim = sorted((ini or 1, fim or 53))
    return (None, None) if (ini, fim) == (1, 53) else (ini, fim)


def contexto(
    request: Request,
    agravo: str = "DENG",
    ini: int | None = None,
    fim: int | None = None,
    contagem: Literal["confirmados", "provaveis", "todas"] = "confirmados",
    local: Literal["res", "not"] = "res",
    ufs: str = "",
    mun: str = "",
    sexo: str = "",
    faixa: str = "",
    semini: Annotated[int | None, Query(ge=1, le=53)] = None,
    semfim: Annotated[int | None, Query(ge=1, le=53)] = None,
) -> Contexto:
    """Dependência do FastAPI com os filtros comuns a todas as telas do painel."""
    agravo = cq.validar_agravo(agravo)
    so_local(request, agravo)
    disponiveis = anos(agravo)
    if not disponiveis:
        raise ErroUsuario(f"Não há dados de {cat.nome(agravo)} no computador.")
    fim = disponiveis[-1] if fim is None else fim
    if ini is None:  # a mesma regra da tela (normalizarFiltros, em web/js/nucleo/filtros.js)
        ini = next((a for a in disponiveis if a > fim - ANOS_PADRAO), disponiveis[0])
    if cat.obter(agravo).todos_casos:
        contagem = "todas"  # agravos sem confirmação: toda notificação é um caso
    elif contagem == "provaveis" and agravo not in ARBOVIROSES:
        contagem = "confirmados"
    f = cq.Filtro(agravo, min(ini, fim), max(ini, fim), local != "not",
                  lista(ufs), lista(mun), contagem, lista(sexo), lista(faixa),
                  *semanas(semini, semfim, request.app.state.publico))
    area = list(f.ufs) or area_base() or ufs_presentes(agravo)[:1]
    publico = request.app.state.publico
    return Contexto(f, tuple(area), publico, publico and um_municipio(f.ufs))


# atalho para as rotas: ``def api_visao(ctx: Filtros)``
Filtros = Annotated[Contexto, Depends(contexto)]
