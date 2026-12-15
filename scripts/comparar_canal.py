"""Compara a faixa histórica (canal endêmico) do painel com a do Ministério, para a validação da #30.

Análise avulsa: não é importado pelo painel e não muda nada nele. Da raiz do repositório:

    uv run python scripts/comparar_canal.py [ano] > /caminho/absoluto/canal_rr_2025.csv

O ano comparado é 2025 se não for informado; com 2026, a série de 5 anos é a do boletim 03/2026
(2021–2025).

Saída: linhas de comentário começando com "#" ("# motivo (série): ..." quando o painel não dá faixa,
"# anos (série): ..." quando dá) e depois um CSV por semana epidemiológica (cabeçalho e 53 linhas).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # o projeto não é pacote instalável

AGRAVO, UF, ANO = "DENG", "RR", 2025
PREFIXO_IBGE = "14"  # municípios de RR


def faixa_ministerio(semana: pd.DataFrame, anos: list[int], pop: dict[int, float] | None = None) -> pd.DataFrame:
    """Q1, mediana e Q3 por semana como na NT 01/2023: sem excluir anos, quartis do QUARTIL.EXC e janela de 5 semanas."""
    s = semana[semana["ano_epi"].isin(anos) & (semana["sem_epi"] <= 52)]  # a 53 usa a faixa da 52, como no painel
    t = s.pivot_table(index="ano_epi", columns="sem_epi", values="casos", aggfunc="sum")
    t = t.reindex(index=anos, columns=range(1, 53)).fillna(0.0)
    if pop is not None:
        assert all(a in pop for a in anos), "falta a população de algum ano"  # senão o ano some em silêncio
        t = t.div(pd.Series(pop).reindex(anos), axis=0) * 1e5
    # escolha nossa, a confirmar no passo a passo da NT: média móvel centrada em cada ano, sem atravessar o ano
    t = t.T.rolling(5, center=True, min_periods=1).mean().T
    q = np.quantile(t.to_numpy(), [0.25, 0.5, 0.75], axis=0, method="weibull")  # = QUARTIL.EXC
    f = pd.DataFrame({"sem_epi": range(1, 53), "q1": q[0], "mediana": q[1], "q3": q[2]})
    return pd.concat([f, f.iloc[[-1]].assign(sem_epi=53)], ignore_index=True)


def _colunas(faixa: pd.DataFrame | None, nome: str) -> pd.DataFrame:
    vazio = pd.DataFrame({"sem_epi": range(1, 54)})
    if faixa is None:
        return vazio.assign(**{f"{nome}_{c}": None for c in ("q1", "mediana", "q3")})
    return faixa[["sem_epi", "q1", "mediana", "q3"]].rename(columns=lambda c: c if c == "sem_epi" else f"{nome}_{c}")


def main(ano: int = ANO) -> None:
    from sinan import consultas as cq
    from sinan.api import servicos

    anos_nt = list(range(ano - 7, ano))   # Nota Técnica 01/2023: 7 anos
    anos_ses = list(range(ano - 5, ano))  # boletim da SES-RR: 5 anos
    f = cq.Filtro(AGRAVO, ano, ano, ufs=(UF,), contagem="provaveis")

    def painel(nome: str) -> pd.DataFrame:
        canal, motivo = servicos.canal_endemico(f, (UF,))
        if canal is None:
            print(f"# motivo ({nome}): {motivo}")
            return _colunas(None, nome)
        print(f"# anos ({nome}): {canal['anos']}; excluídos: {canal['excluidos']}")
        return _colunas(pd.DataFrame(canal["semanas"]), nome)

    series = [painel("painel")]
    servicos.CANAL_EPIDEMICO = float("inf")  # só neste processo: nenhum ano é epidêmico
    series.append(painel("painel_sem_exclusao"))

    # ano sem arquivo viraria zero e baixaria a faixa: a série do Ministério só sai com todos os anos cobertos
    cobertos = servicos.anos_epi_cobertos(cq.anos_notificacao_cobertos(AGRAVO, (UF,)))
    if falta := sorted(set(anos_nt) - set(cobertos)):
        sys.exit(f"faltam os arquivos de notificação de {falta} (e de cada ano seguinte) para {UF}; baixe-os antes")
    # anos de notificação até o ano comparado: traz as notificações tardias do último ano da série
    semana = cq.por_semana(cq.Filtro(AGRAVO, min(anos_nt), ano, ufs=(UF,), contagem="provaveis"))
    p = cq._q("SELECT ano, sum(populacao) p FROM pop WHERE cod6 LIKE ? AND ano BETWEEN ? AND ? GROUP BY 1",
              [PREFIXO_IBGE + "%", min(anos_nt), max(anos_nt)])
    pop = dict(zip(p["ano"].astype(int), p["p"].astype(float), strict=True))
    for nome, anos in (("nt7", anos_nt), ("ses5", anos_ses)):
        series.append(_colunas(faixa_ministerio(semana, anos), f"{nome}_casos"))
        series.append(_colunas(faixa_ministerio(semana, anos, pop), f"{nome}_incidencia"))

    out = series[0]
    for s in series[1:]:
        out = out.merge(s, on="sem_epi")
    print(out.round(2).to_csv(index=False), end="")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else ANO)
