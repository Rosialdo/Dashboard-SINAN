#!/usr/bin/env bash
# Gerencia o painel publicado na VPS (Docker Compose). Rode "scripts/painel.sh ajuda".
# Códigos de saída: 0 tudo certo, 1 falha, 2 uso errado. Servem para monitoramento.
set -euo pipefail

cd "$(dirname "$0")/.."

IMAGEM=sinan-painel:atual
ANTERIOR=sinan-painel:anterior
ESPERA=(--wait --wait-timeout 180)

ajuda() {
  cat <<'FIM'
Uso: scripts/painel.sh <comando>

  status                       mostra se o painel está no ar, memória, tamanho dos dados e a data da última atualização
  iniciar                      liga o painel
  parar                        desliga o painel (os dados ficam guardados)
  reiniciar                    desliga e liga de novo, relendo o .env
  logs [painel|proxy] [-f]     mostra as últimas mensagens (-f continua acompanhando)
  atualizar-dados [--forcar]   baixa os dados do DATASUS agora (--forcar baixa tudo de novo)
  implantar                    baixa a versão nova do código, troca o painel e volta para a anterior se der errado
  conferir                     confere se esta máquina está pronta para o painel (rode antes da primeira implantação)
  ajuda                        mostra esta lista
FIM
}

falha() { echo "ERRO: $*" >&2; exit 1; }
uso() { echo "ERRO: $*" >&2; ajuda >&2; exit 2; }

# valor de uma variável do .env, sem aspas, espaços nem o \r de arquivos salvos no Windows
ler_env() { sed -n "s/^$1=//p" .env | tail -n 1 | tr -d "\r\"' "; }

exigir_env() {
  [[ -f .env ]] || falha "Arquivo .env não encontrado. Crie com: cp .env.exemplo .env e preencha o domínio."
  docker compose version > /dev/null 2>&1 || falha "Docker Compose v2 não encontrado. Instale o Docker com o plugin compose."
}

# texto curto de estado de um serviço; vazio se o container não existir
estado() {
  local id
  id=$(docker compose ps -q "$1" 2> /dev/null || true)
  [[ -n "$id" ]] || { echo "desligado"; return; }
  docker inspect -f "$2" "$id" 2> /dev/null || echo "desconhecido"
}

atualizado_em() {
  docker compose exec -T painel python -c \
    "import json, urllib.request; print(json.load(urllib.request.urlopen('http://127.0.0.1:8501/api/meta', timeout=5))['atualizado_em'] or 'nunca')" \
    2> /dev/null || echo "não disponível"
}

cmd_status() {
  docker compose ps --format 'table {{.Service}}\t{{.Status}}' || echo "não disponível"
  echo
  local ids
  ids=$(docker compose ps -q 2> /dev/null || true)
  if [[ -n "$ids" ]]; then
    # shellcheck disable=SC2086  # um id por palavra
    docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' $ids || echo "uso de CPU e memória: não disponível"
  fi
  echo
  echo "Tamanho dos dados: $(docker compose exec -T painel du -sh /dados 2> /dev/null | cut -f1 || echo 'não disponível')"
  echo "Última atualização dos dados: $(atualizado_em)"

  local saude proxy
  saude=$(estado painel '{{.State.Health.Status}}')
  proxy=$(estado proxy '{{.State.Status}}')
  [[ "$saude" == healthy ]] || falha "O painel está fora do ar (saúde: $saude)."
  [[ "$proxy" == running ]] || falha "O proxy está fora do ar (estado: $proxy)."
  echo "Tudo no ar."
}

subir() {
  docker compose up -d "${ESPERA[@]}" "$@" || falha "O painel não ficou pronto. Veja: scripts/painel.sh logs painel"
}

avisar_endereco() {
  echo "Painel no ar em https://$(ler_env SINAN_HOSTS)"
  [[ "$(atualizado_em)" != nunca ]] || echo "Ainda não há dados. Rode: scripts/painel.sh atualizar-dados"
}

cmd_logs() {
  local servico="" seguir=()
  for a in "$@"; do
    case "$a" in
      painel | proxy) servico=$a ;;
      -f) seguir=(-f) ;;
      *) uso "Opção desconhecida para logs: $a" ;;
    esac
  done
  docker compose logs --tail 200 "${seguir[@]}" ${servico:+"$servico"}
}

cmd_atualizar_dados() {
  local extra=()
  case "${1:-}" in
    "") ;;
    --forcar) extra=(--forcar) ;;
    *) uso "Opção desconhecida para atualizar-dados: $1" ;;
  esac
  [[ $# -le 1 ]] || uso "atualizar-dados aceita só --forcar."
  docker image inspect "$IMAGEM" > /dev/null 2>&1 \
    || falha "A imagem do painel ainda não existe. Rode primeiro: scripts/painel.sh iniciar"
  if ! docker compose run --rm -T atualizar "${extra[@]}"; then
    # no cron a saída normal vai para /dev/null: o fim do registro vai para a saída de erro (e-mail do cron)
    docker compose run --rm --no-deps -T --entrypoint tail atualizar -n 30 /dados/atualizacao.log >&2 || true
    falha "A atualização dos dados falhou. As últimas linhas do registro estão acima."
  fi
}

cmd_implantar() {
  local ramo
  ramo=$(ler_env SINAN_RAMO)
  ramo=${ramo:-main}
  [[ "$ramo" == main || "$ramo" == develop ]] || falha "SINAN_RAMO inválido no .env: '$ramo'. Use main ou develop."
  [[ -z "$(git status --porcelain)" ]] || falha "Há arquivos alterados nesta pasta. Guarde ou desfaça as mudanças antes de implantar."

  git fetch origin "$ramo"
  git switch "$ramo"
  git pull --ff-only origin "$ramo" || falha "Não foi possível baixar a versão nova do código."

  if docker image inspect "$IMAGEM" > /dev/null 2>&1; then
    docker tag "$IMAGEM" "$ANTERIOR"
  fi
  docker compose build
  if docker compose up -d "${ESPERA[@]}"; then
    avisar_endereco
    docker image prune -f > /dev/null  # só imagens sem nome; a anterior fica para a próxima volta
    return
  fi
  # shortcut: a volta troca só a imagem; compose.yaml e Caddyfile ficam na versão nova do git. Se a mudança for neles, volte o commit à mão.
  docker tag "$ANTERIOR" "$IMAGEM"
  docker compose up -d "${ESPERA[@]}" painel || true
  falha "A versão nova não ficou saudável. O painel voltou para a versão anterior. Veja: scripts/painel.sh logs painel"
}

# --- conferir: só olha a máquina; cada item vira uma linha OK, AVISO ou FALHA ---
falhas=0
avisos=0
docker_ok=1

marcar() {
  local nivel=$1
  shift
  printf '%-6s %s\n' "$nivel" "$*"
  case "$nivel" in
    FALHA) falhas=$((falhas + 1)) ;;  # ((falhas++)) com 0 sai 1 e o set -e encerraria o script
    AVISO) avisos=$((avisos + 1)) ;;
  esac
}

# 0 se a versão $1 for igual ou mais nova que $2
versao_minima() { [[ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -n 1)" == "$2" ]]; }

conferir_maquina() {
  local v rc dir
  v=$(uname -m 2> /dev/null || true)
  case "$v" in
    x86_64) marcar OK "Arquitetura: $v" ;;
    aarch64) marcar AVISO "Arquitetura: $v. Em ARM, confira a descompressão dos .dbc depois do primeiro atualizar-dados." ;;
    *) marcar FALHA "Arquitetura: '$v' não é suportada. Use uma máquina x86_64 ou aarch64." ;;
  esac

  local erro=""
  if v=$(docker version -f '{{.Server.Version}}' 2> "$tmp_erro") && [[ -n "$v" ]]; then
    if versao_minima "$v" 24; then marcar OK "Docker: versão $v"; else marcar FALHA "Docker: versão $v. Precisa da 24 ou mais nova."; fi
  else
    docker_ok=0
    erro=$(grep -v '^$' "$tmp_erro" | tail -n 1 || true)
    case "$erro" in
      *"permission denied"*)
        marcar FALHA "Docker: sem permissão ($erro). Ponha o usuário no grupo: sudo usermod -aG docker \$USER, e depois saia e entre de novo na sessão (ou rode: newgrp docker)." ;;
      *"daemon running"* | *"daemon is running"* | *"Cannot connect"*)
        marcar FALHA "Docker: o serviço está desligado ($erro). Rode: sudo systemctl start docker" ;;
      "")
        if command -v docker > /dev/null 2>&1; then
          marcar FALHA "Docker: o comando docker existe, mas não informou a versão do servidor. Pode não ser o Docker (Podman, por exemplo)."
        else
          marcar FALHA "Docker: não encontrado. Instale o Docker Engine."
        fi ;;
      *) marcar FALHA "Docker: não respondeu ($erro)." ;;
    esac
  fi

  v=$(docker compose version --short 2> /dev/null || true)
  v=${v#v}
  v=${v%%+*}  # o pacote do Ubuntu mostra 2.24.6+ds1-...
  if [[ -z "$v" ]]; then
    marcar FALHA "Compose: não encontrado. Instale o plugin compose v2 (2.20 ou mais novo)."
  elif versao_minima "$v" 2.20; then
    marcar OK "Compose: versão $v"
  else
    marcar FALHA "Compose: versão $v. Precisa da 2.20 ou mais nova."
  fi

  rc=0
  v=$(systemctl is-enabled docker 2> /dev/null) || rc=$?  # sai 1 quando está desligado
  if [[ "$v" == enabled ]]; then
    marcar OK "Docker liga sozinho: sim"
  elif [[ $rc -eq 127 || -z "$v" ]]; then
    marcar AVISO "Docker liga sozinho: não deu para conferir"
  else
    marcar FALHA "Docker liga sozinho: não ($v). Sem isso o painel não volta depois de reiniciar a máquina. Rode: sudo systemctl enable docker"
  fi

  v=$(free -m 2> /dev/null | awk '/^Mem:/ {print $2}') || true
  if [[ ! "$v" =~ ^[0-9]+$ ]]; then
    marcar AVISO "Memória: não deu para conferir"
  elif ((v >= 3584)); then
    marcar OK "Memória: $v MB"
  else
    marcar AVISO "Memória: $v MB. Os limites somam 3,25 GB (painel 1 GB, atualização 2 GB, proxy 256 MB)."
  fi

  dir=/
  if [[ $docker_ok -eq 1 ]]; then dir=$(docker info -f '{{.DockerRootDir}}' 2> /dev/null || echo /); fi
  v=$(df -BG --output=avail "$dir" 2> /dev/null | tail -n 1 | tr -dc '0-9') || true
  # shortcut: 10 GB é estimativa; ajuste depois de medir os .dbc e Parquet da primeira carga nacional
  if [[ -z "$v" ]]; then
    marcar AVISO "Disco: não deu para conferir"
  elif ((v >= 10)); then
    marcar OK "Disco: $v GB livres em $dir"
  else
    marcar AVISO "Disco: $v GB livres em $dir. Os .dbc nacionais e os dados prontos podem precisar de mais."
  fi

  v=$(readlink /etc/localtime 2> /dev/null) || true
  v=${v##*zoneinfo/}
  if [[ -z "$v" ]]; then
    marcar AVISO "Fuso: não deu para conferir"
  elif [[ "$v" == America/Boa_Vista ]]; then
    marcar OK "Fuso: $v"
  else
    marcar AVISO "Fuso: $v. O cron do README roda segunda às 3h neste fuso, não no de Boa Vista."
  fi

  local grupo gid
  if ! grupo=$(getent group docker 2> /dev/null); then
    marcar AVISO "Grupo docker: não deu para conferir quem está nele (quem está tem poder de root na máquina)."
  else
    gid=$(cut -d: -f3 <<< "$grupo")
    # o 4º campo só tem quem está no grupo como extra; quem o tem como grupo principal vem do passwd
    v=$( { cut -d: -f4 <<< "$grupo" | tr ',' '\n'; getent passwd 2> /dev/null | awk -F: -v g="$gid" '$4 == g {print $1}'; } \
      | sed '/^$/d' | sort -u | paste -sd, -) || true
    marcar OK "Grupo docker: quem está nele tem poder de root na máquina: ${v:-ninguém}"
  fi
}

conferir_dominio() {
  local dominio="" ips locais ip
  [[ -f .env ]] && dominio=$(ler_env SINAN_HOSTS)
  if [[ -z "$dominio" ]]; then
    marcar FALHA "Domínio: o .env não tem SINAN_HOSTS. Crie com: cp .env.exemplo .env e preencha o domínio."
    return
  fi
  locais=$(hostname -I 2> /dev/null || true)
  locais=${locais% }  # o hostname -I termina com espaço
  local rc=0 pelo_dns=1
  # servidores DNS de verdade: o resolv.conf do systemd-resolved tem os de fora; o 127.0.0.53 dele responderia o /etc/hosts
  local arq=${PAINEL_RESOLV_CONF:-/run/systemd/resolve/resolv.conf} servidores=""  # PAINEL_RESOLV_CONF: só para os testes
  [[ -f "$arq" ]] || arq=/etc/resolv.conf
  servidores=$(awk '$1 == "nameserver" && $2 !~ /^127\./ && $2 != "::1" && $2 !~ /%/ {print $2}' "$arq" 2> /dev/null || true)
  if [[ $docker_ok -eq 1 && -n "$servidores" ]] && docker image inspect "$IMAGEM" > /dev/null 2>&1; then
    # o programa vai pela entrada padrão: não precisa estar na imagem
    # shellcheck disable=SC2086  # um servidor por palavra
    ips=$(docker compose run --rm --no-deps -T --entrypoint python atualizar - "$dominio" $servidores \
      < scripts/consultar_dns.py 2> /dev/null) || rc=$?
    if [[ $rc -eq 3 ]]; then
      marcar AVISO "Domínio: nenhum servidor DNS respondeu ($(tr '\n' ' ' <<< "$servidores")). Confira de outro computador se $dominio aponta para esta VPS."
      return
    elif [[ $rc -ne 0 ]]; then
      marcar AVISO "Domínio: não deu para consultar o DNS (o Docker Compose saiu com o código $rc)."
      return
    fi
  else
    pelo_dns=0
    ips=$(getent ahosts "$dominio" 2> /dev/null | awk '{print $1}' | sort -u | tr '\n' ' ') || true
  fi
  ips=${ips% }
  if [[ -z "$ips" ]]; then
    marcar FALHA "Domínio: $dominio não foi encontrado no DNS. Crie o registro A/AAAA apontando para esta VPS antes do primeiro iniciar."
    return
  fi
  for ip in $ips; do
    if [[ "$ip" == 127.* || "$ip" == ::1 ]]; then
      marcar FALHA "Domínio: $dominio aponta para $ip, um endereço da própria máquina (costuma vir do /etc/hosts). Crie o registro A/AAAA no DNS."
      return
    fi
  done
  # todos os IPs precisam ser desta máquina: um AAAA antigo apontando para outra derruba o certificado
  local fora=""
  for ip in $ips; do
    [[ " $locais " == *" $ip "* ]] || fora="$fora $ip"
  done
  if [[ -n "$fora" ]]; then
    marcar AVISO "Domínio: $dominio aponta para${fora}, que não é desta máquina (ela tem ${locais:-nenhum IP encontrado}). Normal atrás de NAT; confira se é o IP público desta VPS."
  elif [[ $pelo_dns -eq 0 ]]; then
    marcar AVISO "Domínio: $dominio aponta para esta máquina ($ips), mas a consulta foi feita aqui e pode vir do /etc/hosts. Rode de novo depois do scripts/painel.sh iniciar para conferir no DNS."
  else
    marcar OK "Domínio: $dominio aponta para esta máquina ($ips)"
  fi
}

conferir_portas() {
  local p v
  for p in 80 443; do
    if ! v=$(ss -Hltn "sport = :$p" 2> /dev/null); then
      marcar AVISO "Porta $p: não deu para conferir"
    elif [[ -z "$v" ]]; then
      marcar OK "Porta $p: livre"
    elif [[ $docker_ok -eq 0 ]]; then
      marcar AVISO "Porta $p: em uso; não deu para saber se é o painel, porque o Docker não respondeu."
    elif [[ -n "$(docker ps -q --filter "publish=$p" 2> /dev/null || true)" ]]; then
      marcar AVISO "Porta $p: em uso pelo Docker; normal se o painel já estiver no ar."
    else
      marcar FALHA "Porta $p: outro programa usa a porta $p. Desligue-o antes do iniciar."
    fi
  done
}

conferir_ftp() {
  local rc=0
  if [[ $docker_ok -eq 0 ]]; then
    marcar AVISO "FTP do DATASUS: não deu para conferir: o Docker não respondeu."
  elif [[ ! -f .env || -z "$(ler_env SINAN_HOSTS)" ]]; then
    marcar AVISO "FTP do DATASUS: não deu para conferir sem o SINAN_HOSTS no .env."
  elif ! docker image inspect "$IMAGEM" > /dev/null 2>&1; then
    marcar AVISO "FTP do DATASUS: a imagem do painel ainda não existe. Rode de novo depois do scripts/painel.sh iniciar."
  else
    # o nlst usa as portas passivas, como o download de verdade, e roda na mesma rede do serviço atualizar;
    # o código 3 separa "sem rede" de um erro do próprio Compose
    local erro
    erro=$(docker compose run --rm --no-deps -T --entrypoint python atualizar -c \
      "import ftplib, sys
from sinan.config import FTP_HOST, FTP_PASTAS
try:
    f = ftplib.FTP(FTP_HOST, timeout=20); f.login(); f.nlst(FTP_PASTAS['final']); f.quit()
except ftplib.all_errors:
    sys.exit(3)" 2>&1 > /dev/null) || rc=$?
    case $rc in
      0) marcar OK "FTP do DATASUS: acessível" ;;
      3) marcar FALHA "FTP do DATASUS: sem acesso ao ftp.datasus.gov.br (porta 21 e portas passivas). Libere a saída no firewall." ;;
      *) marcar AVISO "FTP do DATASUS: não deu para rodar o teste (o Docker Compose saiu com o código $rc): ${erro##*$'\n'}" ;;
    esac
  fi
}

cmd_conferir() {
  tmp_erro=$(mktemp)
  trap 'rm -f "$tmp_erro"' EXIT
  conferir_maquina
  conferir_dominio
  conferir_portas
  conferir_ftp
  echo
  echo "Confira à mão: as portas 80 e 443 abertas no firewall do provedor da VPS, a saída para o Let's Encrypt e se há um proxy na frente da VPS (veja o README)."
  echo "Resultado: $falhas falha(s), $avisos aviso(s)."
  [[ $falhas -eq 0 ]] || exit 1
}

comando=${1:-ajuda}
[[ $# -gt 0 ]] && shift
case "$comando" in
  ajuda | -h | --help) ajuda; exit 0 ;;
  status | iniciar | parar | reiniciar | logs | atualizar-dados | implantar) exigir_env ;;
  conferir) ;;  # roda sem .env e sem Docker: a falta deles vira uma linha FALHA
  *) uso "Comando desconhecido: $comando" ;;
esac

case "$comando" in
  status) cmd_status ;;
  iniciar) subir; avisar_endereco ;;
  parar) docker compose down ;;  # nunca com -v: apagaria os dados e os certificados
  reiniciar) subir --force-recreate; avisar_endereco ;;
  logs) cmd_logs "$@" ;;
  atualizar-dados) cmd_atualizar_dados "$@" ;;
  implantar) cmd_implantar ;;
  conferir) cmd_conferir ;;
esac
