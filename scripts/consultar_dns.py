"""Pergunta os IPs (A e AAAA) de um domínio direto a servidores DNS.

Usado pelo "scripts/painel.sh conferir": a resposta não passa pelo /etc/hosts nem pelo systemd-resolved
da máquina, que respondem o nome da própria VPS mesmo sem registro no DNS público. Só biblioteca padrão.

Uso: python consultar_dns.py <domínio> <servidor DNS>...
Imprime os IPs separados por espaço (nada se o domínio não existe). Sai com 3 se nenhum servidor respondeu.
"""

from __future__ import annotations

import random
import socket
import struct
import sys

TIPOS = {1: socket.AF_INET, 28: socket.AF_INET6}  # A e AAAA


def pergunta(nome: str, tipo: int, ident: int) -> bytes:
    rotulos = b"".join(bytes([len(p)]) + p.encode("idna") for p in nome.strip(".").split("."))
    return struct.pack(">HHHHHH", ident, 0x0100, 1, 0, 0, 0) + rotulos + b"\0" + struct.pack(">HH", tipo, 1)


def _pular_nome(r: bytes, o: int) -> int:
    while True:
        n = r[o]
        if n == 0:
            return o + 1
        if n >= 0xC0:  # ponteiro de compressão: 2 bytes e fim do nome
            return o + 2
        o += n + 1


def ips_da_resposta(r: bytes) -> set[str]:
    """IPs dos registros A/AAAA. Domínio inexistente devolve vazio; outro erro do servidor levanta OSError."""
    rcode = r[3] & 0x0F
    if rcode == 3:
        return set()
    if rcode != 0:
        raise OSError(f"o servidor DNS respondeu com erro {rcode}")
    qd, an = struct.unpack(">HH", r[4:8])
    o = 12
    for _ in range(qd):
        o = _pular_nome(r, o) + 4
    ips = set()
    for _ in range(an):
        o = _pular_nome(r, o)
        tipo, _classe, _ttl, n = struct.unpack(">HHIH", r[o:o + 10])
        o += 10
        if tipo in TIPOS:
            ips.add(socket.inet_ntop(TIPOS[tipo], r[o:o + n]))
        o += n
    return ips


def consultar(nome: str, servidor: str, porta: int = 53, espera: float = 5) -> set[str]:
    ips = set()
    with socket.socket(socket.AF_INET6 if ":" in servidor else socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(espera)
        for tipo in TIPOS:
            ident = random.randrange(65536)
            s.sendto(pergunta(nome, tipo, ident), (servidor, porta))
            while True:  # ignora respostas atrasadas de outra pergunta
                r = s.recv(4096)
                if r[:2] == struct.pack(">H", ident):
                    break
            ips |= ips_da_resposta(r)
    return ips


def main(argv: list[str]) -> int:
    nome, servidores = argv[0], argv[1:]
    for servidor in servidores:
        try:
            ips = consultar(nome, servidor)
        except OSError:
            continue
        print(" ".join(sorted(ips)))
        return 0
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
