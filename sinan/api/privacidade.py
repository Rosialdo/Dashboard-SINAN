"""Corte das contagens de 1 a 4 de variáveis sensíveis no site publicado (decisão de 22/12/2026, ISSUE #53)."""

from __future__ import annotations

MINIMO = 5  # abaixo disso, e acima de zero, o número não sai do servidor
MENOS_DE_5 = "menos de 5"
NAO_MOSTRADO = "não mostrado"  # escondido só para proteger outro: no quadro, qualquer número a partir de 5


def _protegido(cortadas: list[int], complemento: list[int], a_mostra: list[int]) -> bool:
    """A soma das escondidas, que se calcula pelo total, serve para qualquer valor de 1 a 4 em cada cortada?

    Quem lê também sabe que cada complemento é pelo menos 5 e não passa do menor número à mostra."""
    soma, k, n = sum(cortadas) + sum(complemento), len(cortadas), len(complemento)
    teto = n * min(a_mostra, default=float("inf")) if n else 0
    return (k - 1) + MINIMO * n <= soma - (MINIMO - 1) and soma - 1 <= (MINIMO - 1) * (k - 1) + teto


def cortar(linhas: list[dict]) -> list[dict] | None:
    """Troca ``casos`` de 1 a 4 por None, com o texto em ``oculto``, e esconde as menores categorias restantes até
    não dar para chegar ao número pela diferença com o total. ``None``: nem assim protege, não mostre o quadro."""
    cortadas = [r for r in linhas if 0 < r["casos"] < MINIMO]
    if not cortadas:
        return linhas
    restantes = sorted((r for r in linhas if r["casos"] >= MINIMO), key=lambda r: (r["casos"], r["valor"]))
    for n in range(len(restantes) + 1):
        complemento, a_mostra = restantes[:n], restantes[n:]
        if _protegido(*([r["casos"] for r in g] for g in (cortadas, complemento, a_mostra))):
            break
    else:
        return None
    # no fim e em ordem alfabética: a posição na lista não pode revelar o tamanho
    escondidas = [{**r, "casos": None, "oculto": MENOS_DE_5 if r in cortadas else NAO_MOSTRADO}
                  for r in sorted(cortadas + complemento, key=lambda r: r["valor"])]
    return [r for r in linhas if r["casos"] == 0 or r in a_mostra] + escondidas
