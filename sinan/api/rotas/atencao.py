"""Tela "Exige atenção esta semana"."""

from __future__ import annotations

from fastapi import APIRouter

from .. import servicos
from ..filtros import Filtros
from ..respostas import json_resp

router = APIRouter(tags=["Painel"])


@router.get("/atencao", summary="Agravos acima do esperado na semana, municípios e fichas em aberto")
def api_atencao(ctx: Filtros):
    return json_resp(servicos.atencao(ctx))
