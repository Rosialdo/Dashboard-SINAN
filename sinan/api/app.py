"""Monta a aplicação: rotas da API, erros, arquivos da interface e proteção local."""

from __future__ import annotations

import traceback
from pathlib import Path
from uuid import uuid4

import plotly
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from .. import config
from .. import consultas as cq
from .respostas import ErroUsuario, erro
from .rotas import ROUTERS, dados, tabulacao
from .seguranca import ProtecaoLocal

PASTA_WEB = config.RAIZ / "web"
PLOTLY_JS = Path(plotly.__file__).parent / "package_data" / "plotly.min.js"


class ArquivosInterface(StaticFiles):
    """Arquivos da pasta web/ sempre conferidos com o servidor ("no-cache").

    A interface tem vários módulos JavaScript: se o navegador guardasse alguns
    antigos depois de uma atualização, versões diferentes se misturariam.
    """

    def file_response(self, *args, **kwargs):
        resposta = super().file_response(*args, **kwargs)
        resposta.headers["Cache-Control"] = "no-cache"
        return resposta


# Mensagens do pydantic (em inglês) pelos tipos de erro que os parâmetros do painel podem gerar.
# Tipo desconhecido vira "valor inválido": melhor vago do que em inglês na tela.
_TRADUCOES = {
    "int_parsing": "precisa ser um número inteiro",
    "int_type": "precisa ser um número inteiro",
    "int_from_float": "precisa ser um número inteiro",
    "float_parsing": "precisa ser um número",
    "bool_parsing": "precisa ser verdadeiro ou falso",
    "bool_type": "precisa ser verdadeiro ou falso",
    "greater_than_equal": "precisa ser maior ou igual a {ge}",
    "greater_than": "precisa ser maior que {gt}",
    "less_than_equal": "precisa ser menor ou igual a {le}",
    "less_than": "precisa ser menor que {lt}",
    "literal_error": "precisa ser um destes valores: {expected}",
    "list_type": "precisa ser uma lista",
    "string_type": "precisa ser um texto",
    "missing": "não foi informado",
}
# erros do corpo inteiro: não há um campo para apontar
_TRADUCOES_CORPO = {
    "json_invalid": "O conteúdo enviado não é um JSON válido",
    "model_attributes_type": "O conteúdo enviado precisa ser um objeto JSON",
    "dict_type": "O conteúdo enviado precisa ser um objeto JSON",
}
# 400, 404 e 405 que o próprio FastAPI gera (corpo ilegível, endereço que não existe, método que a rota não aceita)
_MENSAGENS_HTTP = {
    400: "Não foi possível ler o conteúdo enviado.",
    404: "Endereço não encontrado.",
    405: "Este endereço não aceita esse tipo de pedido.",
}


def _nome_campo(loc: tuple) -> str:
    """("body", "anos", 0) -> "anos (item 1)"."""
    partes = [p for p in loc if p not in ("query", "body")]
    nome = ".".join(str(p) for p in partes if not isinstance(p, int))
    itens = [p for p in partes if isinstance(p, int)]
    return f"{nome} (item {itens[-1] + 1})" if nome and itens else nome


def _traduzir(e: dict) -> str:
    tipo = e.get("type", "")
    if tipo in _TRADUCOES_CORPO:
        return _TRADUCOES_CORPO[tipo]
    if tipo == "missing" and tuple(e.get("loc", ())) == ("body",):
        return "O conteúdo enviado está vazio"
    if tipo == "value_error":  # validadores do próprio painel: a mensagem já está em português
        msg = str(e.get("msg", "valor inválido")).removeprefix("Value error, ")
    else:
        ctx = {k: str(v).replace("' or '", "' ou '") for k, v in (e.get("ctx") or {}).items()}
        try:
            msg = _TRADUCOES[tipo].format(**ctx)
        except (KeyError, IndexError):
            msg = "valor inválido"
    campo = _nome_campo(tuple(e.get("loc", ())))
    return f"{campo}: {msg}" if campo else msg


def _mensagem_validacao(exc: RequestValidationError) -> str:
    """Erros de validação do FastAPI em português e numa linha só."""
    return "Parâmetro inválido. " + "; ".join(_traduzir(e) for e in exc.errors())


def criar_app() -> FastAPI:
    publico = config.publico()  # decidido uma vez: o modo não muda com o servidor rodando
    hosts = config.hosts_publicos() if publico else set()
    if publico and not hosts:
        raise RuntimeError("SINAN_MODO=publico exige SINAN_HOSTS com o domínio do painel, ex.: painel.prism.ufrr.br")
    app = FastAPI(
        title="Dashboard SINAN",
        description="API local do painel de doenças e agravos de notificação (SINAN/DATASUS).",
        # documentação interativa em /api/docs (precisa de internet para carregar o visual)
        # no modo publicado a lista de rotas não fica à mostra
        docs_url=None if publico else "/api/docs", redoc_url=None,
        openapi_url=None if publico else "/api/openapi.json",
    )
    app.state.publico = publico
    app.state.hosts = hosts

    for router in ROUTERS:
        # baixar e apagar dados: só no computador ou pelo cron do servidor; cruzar variáveis: contagens pequenas demais
        if publico and router in (dados.router, tabulacao.router):
            continue
        app.include_router(router, prefix="/api")

    # ---------------------------------------------------------------- erros
    @app.exception_handler(ErroUsuario)
    @app.exception_handler(cq.AgravoInvalido)
    async def _erro_usuario(_: Request, exc: Exception):
        return erro(str(exc), 400)

    @app.exception_handler(RequestValidationError)
    async def _erro_validacao(_: Request, exc: RequestValidationError):
        return erro(_mensagem_validacao(exc), 400)

    @app.exception_handler(StarletteHTTPException)
    async def _erro_http(_: Request, exc: StarletteHTTPException):
        mensagem = _MENSAGENS_HTTP.get(exc.status_code, "Não foi possível atender o pedido.")
        resposta = erro(mensagem, exc.status_code)
        resposta.headers.update(exc.headers or {})  # ex.: "Allow: GET" no 405
        return resposta

    @app.exception_handler(Exception)
    async def _erro_interno(_: Request, exc: Exception):
        if publico:
            codigo = uuid4().hex[:8]
            print(f"Erro interno, código {codigo}:")
            traceback.print_exception(exc)
            return erro(f"Erro interno (código {codigo}). Avise a equipe responsável pelo painel.", 500)
        traceback.print_exception(exc)  # os detalhes ficam na janela preta, não na tela
        return erro(f"Erro interno ({type(exc).__name__}: {exc}). Veja os detalhes na janela do dashboard.", 500)

    # ---------------------------------------------------------------- interface
    @app.get("/", include_in_schema=False)
    def pagina():
        return FileResponse(PASTA_WEB / "index.html", headers={"Cache-Control": "no-cache"})

    @app.get("/vendor/plotly.min.js", include_in_schema=False)
    def plotly_js():
        return FileResponse(PLOTLY_JS, headers={"Cache-Control": "max-age=86400"})

    app.mount("/static", ArquivosInterface(directory=PASTA_WEB), name="static")

    # ---------------------------------------------------------------- segurança
    app.add_middleware(ProtecaoLocal, hosts_extras=frozenset(hosts))
    return app


app = criar_app()
