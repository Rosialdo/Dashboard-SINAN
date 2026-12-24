"""Arquivos de implantação com Docker (Dockerfile, compose, scripts do servidor)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]


def _estagio_final() -> str:
    texto = (RAIZ / "Dockerfile").read_text(encoding="utf-8")
    return texto[texto.rindex("\nFROM ") :]


def test_imagem_final_sem_compilador_e_sem_root():
    final = _estagio_final()
    assert "USER sinan" in final
    assert "WORKDIR /app" in final
    for proibido in ("uv sync", "gcc", "build-essential"):
        assert proibido not in final


def test_imagem_usa_lock_sem_dev():
    assert "uv sync --frozen --no-dev --no-install-project" in (RAIZ / "Dockerfile").read_text(encoding="utf-8")


def test_imagem_nao_guarda_ip():
    cmd = [linha for linha in _estagio_final().splitlines() if linha.startswith("CMD")]
    assert cmd and "--no-access-log" in cmd[0]



def _caddyfile() -> str:
    return (RAIZ / "deploy" / "caddy" / "Caddyfile").read_text(encoding="utf-8")


def _bloco_caddy(texto: str, inicio: str) -> str:
    """Conteúdo do bloco ``{ ... }`` que abre depois de ``inicio`` (placeholders como {remote_host} se anulam)."""
    abre = texto.index("{", texto.index(inicio) + len(inicio))
    nivel = 0
    for i in range(abre, len(texto)):
        nivel += {"{": 1, "}": -1}.get(texto[i], 0)
        if nivel == 0:
            return texto[abre + 1:i]
    raise ValueError(f"bloco {inicio!r} sem fechamento")


def _segundos(valor: str) -> int:
    return int(valor[:-1]) * {"s": 1, "m": 60}[valor[-1]]


def test_proxy_nao_guarda_ip():
    # avisos do reverse_proxy, erros do http e bloqueios do limite de pedidos registram o IP de quem acessou
    texto = _caddyfile()
    globais = _bloco_caddy(texto, "")  # o primeiro bloco do arquivo são as opções globais
    linha = next(linha for linha in globais.splitlines() if "exclude" in linha)
    assert "log default {" in globais
    assert {"http.handlers.reverse_proxy", "http.log.error", "http.handlers.rate_limit"} <= set(linha.split())
    assert "log {" not in texto[texto.index(globais) + len(globais):]  # nenhum log de acesso no site


def test_porta_80_so_redireciona_com_os_mesmos_tempos_limite():
    # o redirecionamento automático do Caddy ignora as opções "servers"; um site http:// explícito as recebe
    http = _bloco_caddy(_caddyfile(), "http://{$SINAN_HOSTS}")
    linhas = [lin.split("#")[0].strip() for lin in http.strip().splitlines()]
    assert [lin for lin in linhas if lin] == ["header -Server", "redir https://{host}{uri} permanent"]


def test_nenhuma_resposta_mostra_o_nome_do_proxy():
    # o site HTTPS e o redirecionamento da porta 80 tiram o cabeçalho "Server: Caddy"
    texto = _caddyfile()
    assert "header -Server" in _bloco_caddy(texto, "http://{$SINAN_HOSTS}")
    assert "-Server" in _bloco_caddy(_bloco_caddy(texto, "\n{$SINAN_HOSTS}"), "header").split()

def _cabecalho_caddy(nome: str) -> str:
    """Valor de um cabeçalho do bloco ``header`` do site HTTPS."""
    site = _bloco_caddy(_caddyfile(), "\n{$SINAN_HOSTS}")
    for linha in _bloco_caddy(site, "header").splitlines():
        partes = linha.strip().split(None, 1)
        if partes and partes[0] == nome:
            return partes[1].strip('"')
    raise AssertionError(f"cabeçalho {nome} ausente no Caddyfile")


def test_proxy_politica_de_conteudo_so_aceita_codigo_do_painel():
    csp = {d.split()[0]: d.split()[1:] for d in _cabecalho_caddy("Content-Security-Policy").split(";") if d.strip()}
    # scripts: só arquivos do próprio painel; nada embutido, nada de fora, sem eval
    assert csp["script-src"] == ["'self'"]
    assert csp["default-src"] == ["'self'"]
    for diretiva in ("connect-src", "font-src"):
        assert csp[diretiva] == ["'self'"], diretiva
    assert csp["object-src"] == ["'none'"] and csp["frame-ancestors"] == ["'none'"]
    assert csp["base-uri"] == ["'none'"]
    # imagens dos gráficos (Plotly.toImage) e ícones em data:
    assert set(csp["img-src"]) == {"'self'", "data:", "blob:"}
    todas = " ".join(" ".join(v) for v in csp.values())
    assert "http" not in todas and "*" not in todas  # nenhum site de fora liberado


def test_proxy_desliga_recursos_do_navegador_sem_uso():
    politica = _cabecalho_caddy("Permissions-Policy")
    for recurso in ("camera", "microphone", "geolocation"):
        assert f"{recurso}=()" in politica


def test_limite_api_continua():
    zona = _bloco_caddy(_caddyfile(), "zone api")
    assert "path /api/*" in zona and "key {remote_host}" in zona
    assert "events 100" in zona and "window 10s" in zona


def test_limite_geral_cobre_o_resto_do_site():
    zona = _bloco_caddy(_caddyfile(), "zone geral")
    assert "not path /api/*" in zona and "key {remote_host}" in zona
    assert int(zona.split("events")[1].split()[0]) >= 200  # ao menos 3 recargas da página (66 pedidos cada)
    assert "window 10s" in zona


def test_proxy_corta_conexoes_lentas():
    tempos = _bloco_caddy(_caddyfile(), "timeouts")
    valores = dict(lin.split() for lin in tempos.splitlines() if lin.strip() and not lin.strip().startswith("#"))
    assert _segundos(valores["read_header"]) <= 10
    assert _segundos(valores["read_body"]) <= 10
    assert _segundos(valores["idle"]) <= 120
    assert _segundos(valores["write"]) >= 120  # plotly.min.js (vários MB) em celular lento


def test_proxy_limita_tamanhos():
    texto = _caddyfile()
    assert "max_header_size 16KB" in _bloco_caddy(texto, "servers")
    assert "max_size 1MB" in _bloco_caddy(texto, "request_body")


def test_dockerignore_deixa_fora_segredos_e_dados():
    linhas = [l.strip() for l in (RAIZ / ".dockerignore").read_text(encoding="utf-8").splitlines()]
    uteis = [l for l in linhas if l and not l.startswith("#")]
    assert uteis[0] == "*"
    excecoes = {l[1:].rstrip("/") for l in uteis if l.startswith("!")}
    assert not excecoes & {".env", "dados", ".venv", ".git", "tests", "docs"}


# ---------------------------------------------------------------- compose

SEM_DOCKER = pytest.mark.skipif(shutil.which("docker") is None, reason="sem Docker")
SEM_BASH_FLOCK = pytest.mark.skipif(
    sys.platform == "win32" or not (shutil.which("bash") and shutil.which("flock")), reason="precisa de bash e flock")


def _compose_config(tmp_path: Path, env: str) -> subprocess.CompletedProcess:
    arq = tmp_path / ".env"
    arq.write_text(env, encoding="utf-8")
    ambiente = {k: v for k, v in os.environ.items() if not k.startswith("SINAN_")}
    return subprocess.run(
        ["docker", "compose", "--profile", "ferramentas", "--env-file", str(arq), "config", "--format", "json"],
        cwd=RAIZ, env=ambiente, capture_output=True, text=True)


@pytest.fixture
def compose(tmp_path):
    r = _compose_config(tmp_path, "SINAN_HOSTS=painel.exemplo.br\n")
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def _alvos(servico: dict) -> dict[str, str]:
    return {v["target"]: v["source"] for v in servico.get("volumes", [])}


@SEM_DOCKER
def test_compose_painel_so_na_rede_interna(compose):
    p = compose["services"]["painel"]
    assert not p.get("ports")
    assert set(p["networks"]) == {"interna"}
    assert compose["networks"]["interna"]["internal"] is True
    assert p["restart"] == "unless-stopped"
    assert p.get("mem_limit")
    assert _alvos(p)["/dados"] == "dados"
    assert any("/api/meta" in parte for parte in p["healthcheck"]["test"])
    assert p["environment"]["SINAN_MODO"] == "publico"
    assert p["environment"]["SINAN_DADOS"] == "/dados"
    assert p["environment"]["SINAN_HOSTS"] == "painel.exemplo.br"


@SEM_DOCKER
def test_compose_proxy_unica_porta_aberta(compose):
    com_portas = {nome for nome, s in compose["services"].items() if s.get("ports")}
    assert com_portas == {"proxy"}
    assert sorted(p["published"] for p in compose["services"]["proxy"]["ports"]) == ["443", "80"]


@SEM_DOCKER
def test_compose_atualizar_so_sob_demanda(compose):
    a = compose["services"]["atualizar"]
    assert a["profiles"] == ["ferramentas"]
    assert a["image"] == compose["services"]["painel"]["image"] == "sinan-painel:atual"
    assert a["pull_policy"] == "never"
    assert a["entrypoint"] == ["bash", "scripts/atualizar_servidor.sh"]
    assert _alvos(a)["/dados"] == "dados"
    assert set(a["networks"]) == {"default"}


@SEM_DOCKER
def test_compose_logs_com_rotacao(compose):
    for nome in ("painel", "atualizar", "proxy"):
        assert compose["services"][nome]["logging"]["options"] == {"max-size": "10m", "max-file": "3"}, nome


@SEM_DOCKER
def test_compose_sem_dominio_falha(tmp_path):
    r = _compose_config(tmp_path, "")
    assert r.returncode != 0
    assert "SINAN_HOSTS" in r.stderr


# ---------------------------------------------------------------- atualização

SCRIPT = RAIZ / "scripts" / "atualizar_servidor.sh"


def test_atualizacao_baixa_historico_do_canal():
    from sinan.api.servicos import CANAL_ANOS
    texto = SCRIPT.read_text(encoding="utf-8")
    m = re.search(r'--anos "\$\(\(ANO - (\d+)\)\)-\$ANO"', texto)
    assert m, "o script precisa calcular a janela de anos a partir de ANO"
    # o canal do ano anterior (filtro até lá, ou alerta em janeiro) usa CANAL_ANOS anos antes dele
    assert int(m.group(1)) == CANAL_ANOS + 1
    assert "flock -n" in texto
    assert "UV" not in texto


def _rodar_atualizacao(tmp_path: Path) -> subprocess.CompletedProcess:
    bin_ = tmp_path / "bin"
    bin_.mkdir(exist_ok=True)
    falso = bin_ / "python"
    falso.write_text("#!/bin/sh\necho baixando\nexit 3\n", encoding="utf-8")
    falso.chmod(0o755)
    dados = tmp_path / "dados"
    dados.mkdir(exist_ok=True)
    ambiente = {**os.environ, "PATH": f"{bin_}{os.pathsep}{os.environ['PATH']}", "SINAN_DADOS": str(dados)}
    return subprocess.run(["bash", str(SCRIPT)], env=ambiente, capture_output=True, text=True, timeout=30)


@SEM_BASH_FLOCK
def test_atualizacao_registra_fim_mesmo_com_erro(tmp_path):
    r = _rodar_atualizacao(tmp_path)
    assert r.returncode == 3, r.stderr
    assert "baixando" in r.stdout
    log = (tmp_path / "dados" / "atualizacao.log").read_text(encoding="utf-8")
    assert "início" in log
    assert "fim (código 3)" in log


@SEM_BASH_FLOCK
def test_atualizacao_recusa_execucao_dupla(tmp_path):
    (tmp_path / "dados").mkdir()
    trava = tmp_path / "dados" / ".atualizando"
    outro = subprocess.Popen(["flock", str(trava), "sleep", "5"])
    try:
        for _ in range(50):  # espera o outro processo pegar a trava
            if subprocess.run(["flock", "-n", str(trava), "true"]).returncode != 0:
                break
            time.sleep(0.05)
        r = _rodar_atualizacao(tmp_path)
    finally:
        outro.kill()
        outro.wait()
    assert r.returncode == 1
    assert "Já existe uma atualização em andamento." in r.stderr
