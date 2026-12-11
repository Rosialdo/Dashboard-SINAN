"""scripts/consultar_dns.py: pergunta A/AAAA direto ao servidor DNS, sem /etc/hosts nem o nome da máquina."""

from __future__ import annotations

import importlib.util
import socket
import struct
import threading
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location("consultar_dns", Path(__file__).resolve().parents[1] / "scripts" / "consultar_dns.py")
dns = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dns)


def _resposta(pergunta: bytes, registros: list[tuple[int, bytes]], rcode: int = 0) -> bytes:
    """Resposta com a mesma pergunta e os registros pedidos, com o nome comprimido (ponteiro para o byte 12)."""
    cabecalho = pergunta[:2] + struct.pack(">HHHHH", 0x8180 | rcode, 1, len(registros), 0, 0)
    corpo = b"".join(b"\xc0\x0c" + struct.pack(">HHIH", tipo, 1, 60, len(dado)) + dado for tipo, dado in registros)
    return cabecalho + pergunta[12:] + corpo


def test_le_ipv4_ipv6_e_pula_cname():
    p = dns.pergunta("painel.exemplo.br", 1, 7)
    cname = b"\x03www\xc0\x0c"
    r = _resposta(p, [(5, cname), (1, socket.inet_pton(socket.AF_INET, "200.1.2.3")),
                      (28, socket.inet_pton(socket.AF_INET6, "2001:db8::9"))])
    assert dns.ips_da_resposta(r) == {"200.1.2.3", "2001:db8::9"}


def test_dominio_inexistente_nao_tem_ips():
    p = dns.pergunta("nao-existe.exemplo.br", 1, 7)
    assert dns.ips_da_resposta(_resposta(p, [], rcode=3)) == set()


def test_erro_do_servidor_e_falta_de_resposta():
    p = dns.pergunta("painel.exemplo.br", 1, 7)
    with pytest.raises(OSError):
        dns.ips_da_resposta(_resposta(p, [], rcode=2))  # SERVFAIL: tentar outro servidor


@pytest.fixture
def servidor_dns():
    """Servidor DNS de mentira em 127.0.0.1 que responde 200.1.2.3 para A e nada para AAAA."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 0))
    s.settimeout(5)

    def responder():
        try:
            for _ in range(2):
                pergunta, origem = s.recvfrom(512)
                tipo = struct.unpack(">H", pergunta[-4:-2])[0]
                registros = [(1, socket.inet_aton("200.1.2.3"))] if tipo == 1 else []
                s.sendto(_resposta(pergunta, registros), origem)
        except OSError:
            pass

    threading.Thread(target=responder, daemon=True).start()
    yield s.getsockname()[1]
    s.close()


def test_consulta_de_verdade_por_udp(servidor_dns):
    assert dns.consultar("painel.exemplo.br", "127.0.0.1", porta=servidor_dns) == {"200.1.2.3"}


def test_servidor_mudo_e_erro():
    mudo = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    mudo.bind(("127.0.0.1", 0))
    with pytest.raises(OSError):
        dns.consultar("painel.exemplo.br", "127.0.0.1", porta=mudo.getsockname()[1], espera=0.2)
    mudo.close()


def test_main_sem_servidor_que_responda_sai_3(capsys):
    assert dns.main(["painel.exemplo.br"]) == 3
