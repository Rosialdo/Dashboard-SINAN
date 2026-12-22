"""Rotas da API, um arquivo por assunto. Cada um expõe um ``router`` (APIRouter)."""

from . import atencao, dados, meta, painel, registros, tabulacao, variaveis

ROUTERS = [meta.router, painel.router, atencao.router, variaveis.router, registros.router, tabulacao.router,
           dados.router]
