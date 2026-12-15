"""scripts/painel.sh com um docker e um git falsos (anotam as chamadas num arquivo)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(sys.platform == "win32" or shutil.which("bash") is None, reason="precisa de bash")

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "painel.sh"

DOCKER_FALSO = r"""#!/bin/sh
echo "$*" >> "$FALSO_LOG"
if [ -n "$FALSO_DOCKER_FALHA" ]; then echo "$FALSO_DOCKER_FALHA" >&2; exit 1; fi
case "$*" in
  "version -f"*) echo "$FALSO_DOCKER_VER" ;;
  "compose version --short") echo "$FALSO_COMPOSE_VER" ;;
  "info -f"*) echo /var/lib/docker ;;
  "ps -q --filter publish="*) [ -n "$FALSO_PAINEL_NO_AR" ] && echo abc123 ;;
  "compose run --rm --no-deps -T --entrypoint python atualizar - "*)
    [ -n "$FALSO_DNS_MUDO" ] && exit 3; echo "${FALSO_DNS_PUBLICO-$FALSO_IP_DNS}" ;;
  "compose run --rm --no-deps -T --entrypoint python atualizar"*) [ -e "$FALSO_FTP_FALHA" ] && exit "$(cat "$FALSO_FTP_FALHA")" ;;
  *State.Health.Status*) echo "$FALSO_SAUDE" ;;
  *State.Status*) echo running ;;
  "compose ps -q"*) echo abc123 ;;
  "compose run --rm -T atualizar"*) [ -e "$FALSO_RUN_FALHA" ] && exit 1 ;;
  "image inspect"*) [ -e "$FALSO_SEM_IMAGEM" ] && exit 1 ;;
  "compose up"*) if [ -e "$FALSO_UP_FALHA" ]; then rm -f "$FALSO_UP_FALHA"; exit 1; fi ;;
esac
exit 0
"""

# programas do sistema usados pelo "conferir"; o nome com que foi chamado escolhe a resposta
SISTEMA_FALSO = r"""#!/bin/sh
nome=$(basename "$0")
eval "sem=\${FALSO_SEM_$(echo "$nome" | tr a-z A-Z)+x}"
[ -n "$sem" ] && exit 127
case "$nome" in
  uname) echo "$FALSO_ARQ" ;;
  systemctl) echo "$FALSO_SYSTEMCTL"; [ "$FALSO_SYSTEMCTL" = enabled ] || exit 1 ;;
  readlink) echo "$FALSO_FUSO" ;;
  free) printf 'total used free\nMem: %s 100 100\nSwap: 0 0 0\n' "$FALSO_MEM_MB" ;;
  df) printf 'Avail\n  %sG\n' "$FALSO_DISCO_GB" ;;
  getent)
    case "$1" in
      group) [ -n "$FALSO_GRUPO" ] || exit 2; echo "$FALSO_GRUPO" ;;
      passwd) echo "$FALSO_PASSWD" ;;
      *) [ -n "$FALSO_IP_DNS" ] || exit 2; for ip in $FALSO_IP_DNS; do echo "$ip     STREAM $2"; echo "$ip     DGRAM"; done ;;
    esac ;;
  hostname) echo "$FALSO_IPS_LOCAIS " ;;  # o hostname -I de verdade termina com espaço
  ss) [ -n "$FALSO_PORTA_USADA" ] && echo "LISTEN 0 4096 0.0.0.0:80 0.0.0.0:*" ;;
esac
exit 0
"""
SISTEMA = ("uname", "systemctl", "readlink", "free", "df", "getent", "hostname", "ss")
VPS_BOA = {"FALSO_ARQ": "x86_64", "FALSO_SYSTEMCTL": "enabled", "FALSO_FUSO": "/usr/share/zoneinfo/America/Boa_Vista",
           "FALSO_MEM_MB": "8000", "FALSO_DISCO_GB": "50", "FALSO_GRUPO": "docker:x:999:rock", "FALSO_IP_DNS": "200.1.2.3",
           "FALSO_IPS_LOCAIS": "200.1.2.3 10.0.0.5", "FALSO_PORTA_USADA": "", "FALSO_DOCKER_VER": "27.3.1",
           "FALSO_COMPOSE_VER": "2.29.7", "FALSO_DOCKER_FALHA": "", "FALSO_PAINEL_NO_AR": "", "FALSO_DNS_MUDO": "",
           "FALSO_PASSWD": "rock:x:1000:1000::/home/rock:/bin/bash"}


class Projeto:
    def __init__(self, raiz: Path) -> None:
        self.raiz = raiz
        self.log = raiz / "chamadas.log"
        self.sem_imagem = raiz / "sem_imagem"
        self.up_falha = raiz / "up_falha"
        self.run_falha = raiz / "run_falha"
        self.ftp_falha = raiz / "ftp_falha"
        resolv = raiz / "resolv.conf"
        resolv.write_text("nameserver 127.0.0.53\nnameserver fe80::1%3\nnameserver 200.9.0.53\n", encoding="utf-8")
        (raiz / "scripts").mkdir()
        shutil.copy(SCRIPT, raiz / "scripts" / "painel.sh")
        shutil.copy(SCRIPT.with_name("consultar_dns.py"), raiz / "scripts")
        bin_ = raiz / "bin"
        bin_.mkdir()
        for nome, texto in (("docker", DOCKER_FALSO), ("git", '#!/bin/sh\necho "git $*" >> "$FALSO_LOG"\nexit 0\n')):
            (bin_ / nome).write_text(texto, encoding="utf-8")
            (bin_ / nome).chmod(0o755)
        for nome in SISTEMA:
            (bin_ / nome).write_text(SISTEMA_FALSO, encoding="utf-8")
            (bin_ / nome).chmod(0o755)
        self.ambiente = {**os.environ, "PATH": f"{bin_}{os.pathsep}{os.environ['PATH']}", "FALSO_LOG": str(self.log),
                         "FALSO_SAUDE": "healthy", "FALSO_SEM_IMAGEM": str(self.sem_imagem), "FALSO_UP_FALHA": str(self.up_falha),
                         "FALSO_RUN_FALHA": str(self.run_falha), "FALSO_FTP_FALHA": str(self.ftp_falha),
                         "PAINEL_RESOLV_CONF": str(resolv), **VPS_BOA}

    def env(self, texto: str = "SINAN_HOSTS=painel.exemplo.br\n") -> None:
        (self.raiz / ".env").write_bytes(texto.encode())

    def rodar(self, *args: str, **extra: str) -> subprocess.CompletedProcess:
        return subprocess.run(["bash", str(self.raiz / "scripts" / "painel.sh"), *args], env={**self.ambiente, **extra},
                              capture_output=True, text=True, timeout=30)

    def chamadas(self) -> list[str]:
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []


def _saida(r: subprocess.CompletedProcess) -> str:
    return r.stdout + r.stderr


def _em_ordem(linhas: list[str], trechos: list[str]) -> bool:
    i = 0
    for linha in linhas:
        if i < len(trechos) and trechos[i] in linha:
            i += 1
    return i == len(trechos)


@pytest.fixture
def projeto(tmp_path):
    return Projeto(tmp_path)


def test_recusa_sem_env(projeto):
    r = projeto.rodar("status")
    assert r.returncode == 1
    assert "cp .env.exemplo .env" in _saida(r)
    assert not [c for c in projeto.chamadas() if c.startswith("compose")]


def test_ajuda_sem_env(projeto):
    r = projeto.rodar("ajuda")
    assert r.returncode == 0
    for sub in ("status", "iniciar", "parar", "reiniciar", "logs", "atualizar-dados", "implantar", "conferir"):
        assert sub in r.stdout


def test_subcomando_desconhecido(projeto):
    projeto.env()
    r = projeto.rodar("voar")
    assert r.returncode == 2
    assert "atualizar-dados" in _saida(r)


def test_status_saudavel_sai_0(projeto):
    projeto.env()
    r = projeto.rodar("status")
    assert r.returncode == 0, _saida(r)


def test_status_painel_fora_do_ar(projeto):
    projeto.env()
    r = projeto.rodar("status", FALSO_SAUDE="unhealthy")
    assert r.returncode == 1
    assert "fora do ar" in _saida(r)


def test_atualizar_dados_repassa_forcar(projeto):
    projeto.env()
    assert projeto.rodar("atualizar-dados", "--forcar").returncode == 0
    assert "compose run --rm -T atualizar --forcar" in projeto.chamadas()
    assert projeto.rodar("atualizar-dados", "--anos", "2020").returncode == 2


def test_atualizar_dados_sem_imagem(projeto):
    projeto.env()
    projeto.sem_imagem.touch()
    r = projeto.rodar("atualizar-dados")
    assert r.returncode == 1
    assert "scripts/painel.sh iniciar" in _saida(r)
    assert not [c for c in projeto.chamadas() if c.startswith("compose run")]


def test_atualizacao_com_erro_mostra_o_registro(projeto):
    # no cron a saída normal vai para /dev/null: o fim do registro precisa ir para a saída de erro
    projeto.env()
    projeto.run_falha.touch()
    r = projeto.rodar("atualizar-dados")
    assert r.returncode == 1
    assert "falhou" in r.stderr
    assert any("--entrypoint tail atualizar" in c and "/dados/atualizacao.log" in c for c in projeto.chamadas())


def test_implantar_volta_a_imagem_anterior(projeto):
    projeto.env("SINAN_HOSTS=painel.exemplo.br\nSINAN_RAMO=develop\n")
    projeto.up_falha.touch()
    r = projeto.rodar("implantar")
    assert r.returncode == 1
    assert "versão anterior" in _saida(r)
    chamadas = projeto.chamadas()
    assert _em_ordem(chamadas, ["pull --ff-only origin develop", "tag sinan-painel:atual sinan-painel:anterior",
                                "compose build", "tag sinan-painel:anterior sinan-painel:atual"])
    assert not [c for c in chamadas if "image prune" in c]


def test_implantar_limpa_imagens_quando_da_certo(projeto):
    projeto.env('SINAN_HOSTS=painel.exemplo.br\r\nSINAN_RAMO="develop"\r\n')
    r = projeto.rodar("implantar")
    assert r.returncode == 0, _saida(r)
    chamadas = projeto.chamadas()
    assert any("pull --ff-only origin develop" in c for c in chamadas)
    assert chamadas[-1] == "image prune -f"


def test_implantar_recusa_ramo_estranho(projeto):
    projeto.env("SINAN_HOSTS=painel.exemplo.br\nSINAN_RAMO=teste\n")
    r = projeto.rodar("implantar")
    assert r.returncode == 1
    assert "'teste'" in _saida(r)
    assert not [c for c in projeto.chamadas() if "pull" in c]


def _linha(r: subprocess.CompletedProcess, trecho: str) -> str:
    return next(linha for linha in r.stdout.splitlines() if trecho in linha)


def test_conferir_vps_boa_sai_0(projeto):
    projeto.env()
    r = projeto.rodar("conferir")
    assert r.returncode == 0, _saida(r)
    assert "FALHA" not in r.stdout
    assert "Resultado: 0 falha(s)" in r.stdout


def test_conferir_docker_antigo(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_DOCKER_VER="23.0.6", FALSO_COMPOSE_VER="2.19.1")
    assert r.returncode == 1
    assert "23.0.6" in r.stdout and "2.19.1" in r.stdout
    assert r.stdout.count("FALHA") >= 2


def test_conferir_sem_docker_continua(projeto):
    r = projeto.rodar("conferir", FALSO_DOCKER_FALHA="1")
    assert r.returncode == 1
    assert _linha(r, "Docker: ").startswith("FALHA")
    assert "Fuso" in r.stdout and "Resultado:" in r.stdout  # os outros itens saíram


def test_conferir_arquitetura_estranha(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_ARQ="armv7l")
    assert r.returncode == 1
    assert _linha(r, "armv7l").startswith("FALHA")


def test_conferir_arm_e_aviso(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_ARQ="aarch64")
    assert r.returncode == 0, _saida(r)
    assert _linha(r, "aarch64").startswith("AVISO")


def test_conferir_docker_nao_liga_sozinho(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_SYSTEMCTL="disabled")
    assert r.returncode == 1
    assert _linha(r, "systemctl enable docker").startswith("FALHA")
    assert "Resultado:" in r.stdout  # systemctl sair 1 não matou o script


def test_conferir_pouca_memoria_disco_e_fuso_sao_avisos(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_MEM_MB="2000", FALSO_DISCO_GB="5", FALSO_FUSO="/usr/share/zoneinfo/Etc/UTC")
    assert r.returncode == 0, _saida(r)  # avisos não impedem
    for trecho in ("3,25 GB", "GB livres", "Etc/UTC"):
        assert _linha(r, trecho).startswith("AVISO")


def test_conferir_mostra_grupo_docker(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_GRUPO="docker:x:999:ana,beto")
    assert "ana,beto" in r.stdout and "root" in r.stdout


def test_conferir_sem_comandos_do_sistema(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_SEM_SYSTEMCTL="1", FALSO_SEM_READLINK="1", FALSO_SEM_SS="1")
    assert "Resultado:" in r.stdout
    for item in ("Docker liga sozinho", "Fuso"):
        assert "não deu para conferir" in _linha(r, item)


def test_conferir_nao_mexe_em_nada(projeto):
    projeto.env()
    projeto.rodar("conferir")
    proibidos = ("compose up", "compose down", "compose build", "tag ", "prune", "pull")
    assert not [c for c in projeto.chamadas() if any(p in c for p in proibidos)]


def test_conferir_dns_nao_resolve(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_IP_DNS="")
    assert r.returncode == 1
    assert _linha(r, "painel.exemplo.br").startswith("FALHA")


def test_conferir_dns_outro_ip_e_aviso(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_IP_DNS="200.9.9.9")
    assert r.returncode == 0, _saida(r)
    linha = _linha(r, "200.9.9.9")
    assert linha.startswith("AVISO") and "(ela tem 200.1.2.3 10.0.0.5)" in linha


def test_conferir_dns_do_etc_hosts(projeto):
    # Debian e cloud-init põem o nome da máquina no /etc/hosts como 127.0.1.1: não é o DNS público
    projeto.env()
    projeto.sem_imagem.touch()  # sem imagem, a consulta é feita nesta máquina
    r = projeto.rodar("conferir", FALSO_IP_DNS="127.0.1.1", FALSO_IPS_LOCAIS="127.0.1.1 200.1.2.3")
    assert r.returncode == 1
    assert _linha(r, "/etc/hosts").startswith("FALHA")


def test_conferir_sem_env_falha_no_dns(projeto):
    r = projeto.rodar("conferir")
    assert r.returncode == 1
    assert _linha(r, "cp .env.exemplo .env").startswith("FALHA")


def test_conferir_porta_do_proprio_painel_e_aviso(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_PORTA_USADA="1", FALSO_PAINEL_NO_AR="1")
    assert r.returncode == 0, _saida(r)
    assert _linha(r, "Porta 80").startswith("AVISO")
    assert "normal se o painel já estiver no ar" in _linha(r, "Porta 443")


def test_conferir_porta_de_outro_programa_e_falha(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_PORTA_USADA="1")
    assert r.returncode == 1
    assert _linha(r, "Porta 80").startswith("FALHA")


def test_conferir_sem_ss(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_SEM_SS="1")
    assert "não deu para conferir" in _linha(r, "Porta 80")  # ss ausente não pode virar "livre"


def test_conferir_sem_docker_nao_culpa_a_imagem(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_DOCKER_FALHA="1")
    assert "o Docker não respondeu" in _linha(r, "FTP")
    assert "iniciar" not in _linha(r, "FTP")


def test_conferir_ftp_pelo_container_de_atualizacao(projeto):
    projeto.env()
    assert projeto.rodar("conferir").returncode == 0
    log = projeto.log.read_text(encoding="utf-8")  # o comando Python ocupa várias linhas
    assert "--entrypoint python atualizar" in log and "FTP_PASTAS" in log
    projeto.ftp_falha.write_text("3")  # 3: o Python não alcançou o FTP
    r = projeto.rodar("conferir")
    assert r.returncode == 1
    assert "porta 21" in _linha(r, "FTP")


def test_conferir_ftp_sem_imagem_e_aviso(projeto):
    projeto.env()
    projeto.sem_imagem.touch()
    r = projeto.rodar("conferir")
    assert r.returncode == 0, _saida(r)
    assert "scripts/painel.sh iniciar" in _linha(r, "FTP")
    assert not [c for c in projeto.chamadas() if c.startswith("compose run")]


def test_conferir_porta_ocupada_sem_docker_nao_culpa_outro_programa(projeto):
    # usuário fora do grupo docker com o painel no ar: o docker-proxy ocupa as portas
    projeto.env()
    r = projeto.rodar("conferir", FALSO_DOCKER_FALHA="1", FALSO_PORTA_USADA="1")
    linha = _linha(r, "Porta 80")
    assert linha.startswith("AVISO") and "outro programa" not in linha


def test_conferir_ftp_erro_do_compose_nao_e_firewall(projeto):
    projeto.env()
    projeto.ftp_falha.write_text("1")
    r = projeto.rodar("conferir")
    linha = _linha(r, "FTP")
    assert linha.startswith("AVISO") and "firewall" not in linha and "código 1" in linha


def test_conferir_ftp_pula_sem_sinan_hosts(projeto):
    projeto.env("SINAN_RAMO=main\n")
    r = projeto.rodar("conferir")
    assert "não deu para conferir" in _linha(r, "FTP")
    assert not [c for c in projeto.chamadas() if c.startswith("compose run")]


def test_conferir_dns_com_um_ip_de_fora_e_aviso(projeto):
    # um AAAA antigo apontando para outra máquina derruba o certificado (o Let's Encrypt prefere IPv6)
    projeto.env()
    r = projeto.rodar("conferir", FALSO_IP_DNS="200.1.2.3 2001:db8::9")
    linha = _linha(r, "Domínio")
    assert linha.startswith("AVISO") and "2001:db8::9" in linha


def test_conferir_dns_so_no_etc_hosts_com_ip_publico(projeto):
    # o nome resolve nesta máquina (/etc/hosts ou systemd-resolved), mas não existe no DNS: sem certificado HTTPS
    projeto.env()
    r = projeto.rodar("conferir", FALSO_DNS_PUBLICO="")
    assert r.returncode == 1
    assert _linha(r, "Domínio").startswith("FALHA")
    assert any("--entrypoint python atualizar - painel.exemplo.br 200.9.0.53" in c for c in projeto.chamadas())


def test_conferir_dns_sem_imagem_so_avisa(projeto):
    # antes do primeiro iniciar não há container para consultar o DNS: a resposta local não comprova nada
    projeto.env()
    projeto.sem_imagem.touch()
    r = projeto.rodar("conferir")
    linha = _linha(r, "Domínio")
    assert linha.startswith("AVISO") and "iniciar" in linha


def test_conferir_grupo_docker_inclui_grupo_principal(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_GRUPO="docker:x:999:ana", FALSO_PASSWD="deploy:x:1001:999::/home/deploy:/bin/sh")
    linha = _linha(r, "Grupo docker")
    assert "ana" in linha and "deploy" in linha


def test_conferir_grupo_docker_sem_consulta_e_aviso(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_GRUPO="")
    linha = _linha(r, "Grupo docker")
    assert linha.startswith("AVISO") and "ninguém" not in linha


def test_conferir_dns_sem_resposta_e_aviso(projeto):
    projeto.env()
    r = projeto.rodar("conferir", FALSO_DNS_MUDO="1")
    linha = _linha(r, "Domínio")
    assert linha.startswith("AVISO") and "200.9.0.53" in linha


def test_conferir_docker_mostra_o_motivo(projeto):
    projeto.env()
    erro = "permission denied while trying to connect to the Docker daemon socket at unix:///var/run/docker.sock"
    r = projeto.rodar("conferir", FALSO_DOCKER_FALHA=erro)
    linha = _linha(r, "Docker: ")
    assert linha.startswith("FALHA") and "permission denied" in linha and "newgrp docker" in linha


def test_conferir_docker_desligado_manda_iniciar(projeto):
    projeto.env()
    for erro in ("Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?",
                 "failed to connect to the docker API at unix:///var/run/docker.sock; check if the daemon is running"):
        r = projeto.rodar("conferir", FALSO_DOCKER_FALHA=erro)
        assert "sudo systemctl start docker" in _linha(r, "Docker: ")
