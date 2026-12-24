"""Consultas do dashboard, feitas com DuckDB direto nos arquivos Parquet.

O DuckDB agrega milhões de linhas em segundos, então o dashboard continua
rápido mesmo com o Brasil inteiro carregado.
"""

from __future__ import annotations

import re
import threading
from dataclasses import dataclass, replace
from datetime import date

import duckdb
import pandas as pd

from . import agravos as cat
from . import processar
from .config import (
    ARQ_MUNICIPIOS,
    ARQ_POPULACAO,
    ARQ_POPULACAO_SEXO_IDADE,
    ARQ_REGIONAIS,
    ARQ_UNIDADES,
    PASTA_PARQUET,
)

_local = threading.local()
_base: duckdb.DuckDBPyConnection | None = None
_base_lock = threading.Lock()

# códigos de agravo são siglas curtas (DENG, CHIK, LERD...). Validar evita que
# um parâmetro da URL entre no SQL ou no caminho dos arquivos.
_CODIGO = re.compile(r"^[A-Z0-9]{2,8}$")


class AgravoInvalido(ValueError):
    """Código de agravo fora do formato ou sem dados baixados."""


def _sql_texto(valor: str) -> str:
    return "'" + valor.replace("'", "''") + "'"


def _conexao_base() -> duckdb.DuckDBPyConnection:
    """Banco em memória com as tabelas de referência, criado uma única vez."""
    global _base
    with _base_lock:
        if _base is None:
            con = duckdb.connect()
            con.execute(f"""CREATE TABLE mun AS SELECT m.*, r.regional_cod, r.regional
                            FROM read_csv({_sql_texto(ARQ_MUNICIPIOS.as_posix())}, all_varchar=true) m
                            LEFT JOIN read_csv({_sql_texto(ARQ_REGIONAIS.as_posix())}, all_varchar=true) r USING (cod6)""")
            con.execute(f"""CREATE TABLE pop AS SELECT cod6, CAST(ano AS INTEGER) AS ano,
                            CAST(populacao AS BIGINT) AS populacao
                            FROM read_csv({_sql_texto(ARQ_POPULACAO.as_posix())}, types={{'cod6': 'VARCHAR'}})""")
            # uma coluna por faixa no arquivo; aqui, uma linha por município, ano, sexo e faixa
            con.execute(f"""CREATE TABLE pop_si AS UNPIVOT (SELECT * FROM read_csv(
                            {_sql_texto(ARQ_POPULACAO_SEXO_IDADE.as_posix())}, types={{'cod6': 'VARCHAR'}}))
                            ON COLUMNS(* EXCLUDE (cod6, ano, sexo)) INTO NAME faixa VALUE populacao""")
            _base = con
        return _base


def conexao() -> duckdb.DuckDBPyConnection:
    """Um cursor por thread, todos ligados ao mesmo banco (o servidor atende em várias threads)."""
    con = getattr(_local, "con", None)
    if con is None:
        con = _conexao_base().cursor()
        _local.con = con
    return con


def validar_agravo(agravo: str) -> str:
    agravo = (agravo or "").upper()
    if not _CODIGO.match(agravo):
        raise AgravoInvalido(f"Código de agravo inválido: {agravo!r}")
    return agravo


def _arquivos(agravo: str) -> str:
    """Padrão dos Parquet do agravo: só <AG>_<ano>.parquet, para que uma cópia na pasta não duplique as fichas."""
    return f"{agravo}_[0-9][0-9][0-9][0-9].parquet"


def agravos_disponiveis() -> list[str]:
    if not PASTA_PARQUET.exists():
        return []
    return sorted(p.name for p in PASTA_PARQUET.iterdir() if p.is_dir() and any(p.glob(_arquivos(p.name))))


def tem_dados(agravo: str) -> bool:
    agravo = validar_agravo(agravo)
    return any((PASTA_PARQUET / agravo).glob(_arquivos(agravo)))


def _fonte(agravo: str, posicao: bool = False) -> str:
    """Leitura dos Parquet do agravo. ``posicao=True`` acrescenta as colunas
    ``filename`` e ``file_row_number``, que identificam cada linha de forma única."""
    agravo = validar_agravo(agravo)
    if not tem_dados(agravo):
        raise AgravoInvalido(f"Não há dados baixados de {agravo}. Use a tela \"Baixar dados\".")
    extra = ", filename=true, file_row_number=true" if posicao else ""
    return f"read_parquet({_sql_texto((PASTA_PARQUET / agravo / _arquivos(agravo)).as_posix())}, union_by_name=true{extra})"


def colunas(agravo: str) -> list[str]:
    return [r[0] for r in conexao().execute(f"DESCRIBE SELECT * FROM {_fonte(agravo)}").fetchall()]


@dataclass(frozen=True)
class Filtro:
    agravo: str
    ano_ini: int
    ano_fim: int
    por_residencia: bool = True
    ufs: tuple[str, ...] = ()
    municipios: tuple[str, ...] = ()
    contagem: str = "confirmados"  # "confirmados", "provaveis" (exceto descartados) ou "todas"
    sexo: tuple[str, ...] = ()
    faixas: tuple[str, ...] = ()
    sem_ini: int | None = None  # semanas epidemiológicas (os dois juntos ou nenhum)
    sem_fim: int | None = None
    ate_ano_seguinte: bool = False  # só fichas notificadas até o ano seguinte ao da semana (curva e faixa histórica)

    @property
    def col_uf(self) -> str:
        return "uf_res" if self.por_residencia else "uf_not"

    @property
    def col_mun(self) -> str:
        return "mun_res" if self.por_residencia else "mun_not"

    def where(self) -> tuple[str, list]:
        cond, params = ["ano BETWEEN ? AND ?"], [self.ano_ini, self.ano_fim]
        if self.sem_ini is not None:
            # a semana precisa ser do ano da ficha: assim a semana 1 do ano seguinte (notificada em dezembro) e a
            # semana 52 do anterior (notificada em janeiro) ficam fora, e cada ano conta igual sozinho ou num período
            cond.append("sem_epi BETWEEN ? AND ? AND ano_epi = ano")
            params += [self.sem_ini, self.sem_fim]
        if self.ate_ano_seguinte:
            cond.append("ano <= ano_epi + 1")
        if self.ufs:
            cond.append(f"{self.col_uf} IN ({','.join('?' * len(self.ufs))})")
            params += list(self.ufs)
        if self.municipios:
            cond.append(f"{self.col_mun} IN ({','.join('?' * len(self.municipios))})")
            params += list(self.municipios)
        if self.contagem == "confirmados":
            cond.append("confirmado")
        elif self.contagem == "provaveis":
            cond.append("situacao <> 'Descartado'")
        if self.sexo:
            cond.append(f"sexo IN ({','.join('?' * len(self.sexo))})")
            params += list(self.sexo)
        if self.faixas:
            cond.append(f"faixa_etaria IN ({','.join('?' * len(self.faixas))})")
            params += list(self.faixas)
        return " AND ".join(cond), params


def _q(sql: str, params: list | None = None) -> pd.DataFrame:
    return conexao().execute(sql, params or []).df()


def anos(agravo: str) -> list[int]:
    df = _q(f"SELECT DISTINCT ano FROM {_fonte(agravo)} ORDER BY ano")
    return [int(a) for a in df["ano"]]


def anos_notificacao_cobertos(agravo: str, ufs: tuple[str, ...]) -> list[int]:
    """Anos de notificação do inventário que têm todas as ``ufs`` (ou ``BR``), em ordem crescente."""
    cobertos = set()
    for item in processar.ler_inventario().values():
        presentes = set(item.get("ufs", []))
        # sem ufs pedidas, só o Brasil inteiro conta (subconjunto vazio cobriria tudo)
        if item.get("agravo") == agravo and ("BR" in presentes or (ufs and set(ufs) <= presentes)):
            cobertos.add(int(item["ano"]))
    return sorted(cobertos)


def ufs_presentes(agravo: str) -> list[str]:
    df = _q(f"""SELECT uf, count(*) n FROM (SELECT uf_res uf FROM {_fonte(agravo)}
                UNION ALL SELECT uf_not FROM {_fonte(agravo)}) WHERE uf IS NOT NULL
                GROUP BY uf ORDER BY n DESC""")
    return df["uf"].tolist()


def municipios_da_uf(ufs: list[str]) -> pd.DataFrame:
    cols = "cod6, cod7, municipio, uf, regional_cod, regional"
    if not ufs:
        return _q(f"SELECT {cols} FROM mun ORDER BY municipio")
    return _q(f"SELECT {cols} FROM mun WHERE uf IN ({','.join('?' * len(ufs))}) ORDER BY municipio", ufs)


def _populacao_do_filtro(f: Filtro) -> tuple[str, list]:
    """Tabela de população que corresponde aos casos (com sexo ou faixa, a do grupo) e os anos do filtro."""
    tabela, cond, params = "pop", ["ano BETWEEN ? AND ?"], [f.ano_ini, f.ano_fim]
    for coluna, valores in (("sexo", f.sexo), ("faixa", f.faixas)):
        if valores:
            tabela = "pop_si"
            cond.append(f"{coluna} IN ({','.join('?' * len(valores))})")
            params += list(valores)
    return f"{tabela} WHERE {' AND '.join(cond)}", params


def anos_populacao_sexo_idade() -> tuple[int, int]:
    """Primeiro e último ano do arquivo de população por sexo e idade."""
    ini, fim = conexao().execute("SELECT min(ano), max(ano) FROM pop_si").fetchone()
    return int(ini), int(fim)


def populacao(f: Filtro, ufs_base: list[str]) -> float:
    """Soma da população dos anos selecionados (pessoas-ano) da área filtrada; 0 se faltar algum ano."""
    if f.municipios:
        cond, params = f"cod6 IN ({','.join('?' * len(f.municipios))})", list(f.municipios)
    else:
        ufs = list(f.ufs) or ufs_base
        cond = f"cod6 IN (SELECT cod6 FROM mun WHERE uf IN ({','.join('?' * len(ufs))}))"
        params = ufs
    fonte, pp = _populacao_do_filtro(f)
    df = _q(f"SELECT CASE WHEN count(DISTINCT ano) = ? THEN sum(populacao) ELSE 0 END p FROM {fonte} AND {cond}",
            [f.ano_fim - f.ano_ini + 1] + pp + params)
    return float(df["p"].iloc[0] or 0)


def populacao_municipios(f: Filtro) -> pd.DataFrame:
    """População média anual e pessoas-ano (``pa``) de cada município com todos os anos do filtro."""
    fonte, pp = _populacao_do_filtro(f)
    n = f.ano_fim - f.ano_ini + 1
    return _q(f"SELECT cod6, sum(populacao) / ? populacao, sum(populacao) pa FROM {fonte} "
              "GROUP BY 1 HAVING count(DISTINCT ano) = ?", [n] + pp + [n])


def indicadores(f: Filtro) -> dict:
    # os indicadores mostram notificações e confirmados juntos, então ignoram esse filtro
    f_todos = Filtro(**{**f.__dict__, "contagem": "todas"})
    w2, p2 = f_todos.where()
    df = _q(f"""SELECT count(*) notificacoes,
                       count(*) FILTER (WHERE confirmado) confirmados,
                       count(*) FILTER (WHERE situacao <> 'Descartado') provaveis,
                       count(*) FILTER (WHERE situacao = 'Descartado') descartados,
                       count(*) FILTER (WHERE situacao IN ('Em aberto/Ign.', 'Inconclusivo')) em_aberto,
                       count(*) FILTER (WHERE obito AND confirmado) obitos,
                       count(*) FILTER (WHERE {processar.SQL_OBITO_INVESTIGACAO}) obitos_investigacao,
                       count(*) FILTER (WHERE hospitalizado = 'Sim' AND confirmado) hospitalizados,
                       count(*) FILTER (WHERE hospitalizado IN ('Sim','Não') AND confirmado) hosp_informado,
                       max(data_notificacao) ultima_notificacao
                FROM {_fonte(f.agravo)} WHERE {w2}""", p2)
    return df.iloc[0].to_dict()


def totais_por_ano(f: Filtro, cortes: list[tuple[int, date | None]]) -> pd.DataFrame:
    """Notificações, confirmados e óbitos por ano de notificação, cada ano até a data do corte
    (None: o ano inteiro); ano sem ficha não aparece."""
    w, p = Filtro(**{**f.__dict__, "contagem": "todas"}).where()  # como indicadores: ignora a contagem
    partes, pp = [], []
    for ano, ate in cortes:
        partes.append("(ano = ?" + (" AND data_notificacao <= ?)" if ate else ")"))
        pp += [ano, ate] if ate else [ano]
    return _q(f"""SELECT ano, count(*) notificacoes,
                         count(*) FILTER (WHERE confirmado) confirmados,
                         count(*) FILTER (WHERE obito AND confirmado) obitos
                  FROM {_fonte(f.agravo)} WHERE {w} AND ({' OR '.join(partes)})
                  GROUP BY 1 ORDER BY 1""", p + pp)


# (id, campos originais obrigatórios, coluna inicial, coluna final, limite em dias)
PRAZOS = (("notificacao", ("DT_SIN_PRI", "DT_NOTIFIC"), "data_sintomas", "data_notificacao", 7),
          ("digitacao", ("DT_NOTIFIC", "DT_DIGITA"), "data_notificacao", "DT_DIGITA", 7),
          ("investigacao", ("DT_NOTIFIC", "DT_INVEST"), "data_notificacao", "DT_INVEST", 2),
          ("encerramento", ("DT_NOTIFIC", "DT_ENCERRA"), "data_notificacao", "DT_ENCERRA", 60))


def _data_sql(coluna: str) -> str:
    """Expressão SQL que vira DATE ou NULL (coluna de texto ``DT_*``; só nomes de constantes)."""
    d = (f"coalesce(try_cast({coluna} AS DATE), "
         f"try_strptime(trim(CAST({coluna} AS VARCHAR)), ['%Y%m%d', '%d/%m/%Y'])::DATE)")
    # mesma faixa das datas derivadas (processar._datas): fora dela vale como ilegível
    return f"(CASE WHEN {d} BETWEEN DATE '1900-01-01' AND current_date + 1 THEN {d} END)"


def anos_sem_coluna(agravo: str, coluna: str) -> list[int]:
    """Anos cujo arquivo Parquet não tem a coluna (lê só o esquema)."""
    import pyarrow.parquet as pq
    agravo = validar_agravo(agravo)
    pasta = PASTA_PARQUET / agravo
    # só o nome exato <AG>_<ano>: uma cópia (DENG_backup_2026) sem a coluna tiraria o ano todo da conta
    anos = {a: a.stem.removeprefix(f"{agravo}_") for a in pasta.glob(f"{agravo}_*.parquet")}
    return sorted(int(n) for a, n in anos.items() if n.isdigit() and coluna not in pq.read_schema(a).names)


def _prazos_sql(agravo: str, referencia: date | None) -> tuple[list[str], list, list[str]]:
    """Colunas de contagem dos ``PRAZOS`` (base e no prazo), os parâmetros delas e os prazos que o agravo tem."""
    existentes = set(colunas(agravo))
    cols, params, disponiveis = [], [], []
    for id_, campos, ini, fim, limite in PRAZOS:
        if not set(campos) <= existentes:
            continue
        dias = f"date_diff('day', {_data_sql(ini) if ini.startswith('DT_') else ini}, " \
               f"{_data_sql(fim) if fim.startswith('DT_') else fim})"
        cols += [f"count(*) FILTER (WHERE {dias} >= 0)", f"count(*) FILTER (WHERE {dias} BETWEEN 0 AND {limite})"]
        disponiveis.append(id_)
        if id_ == "encerramento":
            sem = ("NULLIF(trim(CAST(DT_ENCERRA AS VARCHAR)), '') IS NULL "
                   "AND date_diff('day', data_notificacao, ?) > 60")
            params.append(referencia)
            sem_anos = anos_sem_coluna(agravo, "DT_ENCERRA")
            if sem_anos:
                sem += f" AND ano NOT IN ({','.join('?' * len(sem_anos))})"
                params += sem_anos
            cols.append(f"count(*) FILTER (WHERE {sem})")
    return cols, params, disponiveis


def _ler_prazos(valores: tuple, disponiveis: list[str]) -> list[dict]:
    """Uma linha das colunas de ``_prazos_sql`` -> base, no prazo e percentual de cada prazo."""
    prazos, k = [], 0
    for id_, _, _, _, limite in PRAZOS:
        if id_ not in disponiveis:
            prazos.append({"id": id_, "limite": limite, "disponivel": False})
            continue
        base, no_prazo = valores[k], valores[k + 1]
        k += 2
        sem_enc = 0
        if id_ == "encerramento":
            sem_enc, k = valores[k], k + 1
            base += sem_enc  # sem data de encerramento há mais de 60 dias: fora do prazo
        prazos.append({"id": id_, "limite": limite, "disponivel": True, "base": base, "no_prazo": no_prazo,
                       "pct": round(100 * no_prazo / base, 1) if base else None, "sem_encerramento": sem_enc})
    return prazos


def qualidade(f: Filtro, data_arquivos: date | None = None) -> dict:
    """Notificações dentro do prazo, entre as fichas com as duas datas válidas (ver docs: Sobre os dados)."""
    w, p = replace(f, contagem="todas").where()
    fonte = _fonte(f.agravo)
    referencia = data_arquivos or conexao().execute(f"SELECT max(data_notificacao) FROM {fonte}").fetchone()[0]
    cols, params, disponiveis = _prazos_sql(f.agravo, referencia)
    linha = conexao().execute(f"SELECT {', '.join(['count(*)', *cols])} FROM {fonte} WHERE {w}", params + p).fetchone()
    return {"notificacoes": linha[0], "referencia": referencia, "prazos": _ler_prazos(linha[1:], disponiveis)}


def qualidade_por_unidade(f: Filtro, referencia: date | None) -> list[dict] | None:
    """Os prazos de ``qualidade`` e a conta de ``em_aberto_60`` por unidade notificadora e município dela, com mais
    fichas em aberto primeiro. ``None`` se os arquivos não têm ID_UNIDADE; ``em_aberto_60`` ``None`` se não se aplica."""
    if "ID_UNIDADE" not in colunas(f.agravo):
        return None
    w, p = replace(f, contagem="todas").where()
    cols, params, disponiveis = _prazos_sql(f.agravo, referencia)
    aberto, pa = _em_aberto_sql(f.agravo, referencia)
    aplica = classificacao_disponivel(f.agravo, f.ano_ini, f.ano_fim)
    unidade = "NULLIF(trim(CAST(ID_UNIDADE AS VARCHAR)), '')"
    # sem unidade informada é uma linha só, por isso sem município
    linhas = conexao().execute(
        f"""SELECT {unidade} un, CASE WHEN {unidade} IS NOT NULL THEN mun_not END mun, count(*) n,
                   count(*) FILTER (WHERE {aberto}) aberto, {', '.join(cols) or 'NULL'}
            FROM {_fonte(f.agravo)} WHERE {w} GROUP BY 1, 2
            ORDER BY {'aberto DESC, ' if aplica else ''}n DESC, un NULLS LAST, mun NULLS LAST""",
        pa + params + p).fetchall()
    return [{"unidade": un, "mun_not": mun, "notificacoes": n, "em_aberto_60": ab if aplica else None,
             **{f"{z['id']}_{c}": z.get(c) for z in _ler_prazos(prazos, disponiveis) for c in ("base", "no_prazo", "pct")}}
            for un, mun, n, ab, *prazos in linhas]


def nomes_unidades(codigos: list[str]) -> dict[str, str]:
    """Código CNES -> nome atual da unidade, só dos ``codigos`` que estão na tabela de referência."""
    return dict(conexao().execute(
        f"""SELECT cnes, nome FROM read_csv({_sql_texto(ARQ_UNIDADES.as_posix())}, all_varchar=true)
            WHERE cnes IN (SELECT unnest(?::VARCHAR[]))""", [codigos]).fetchall())


def _fora_sem_classificacao(agravo: str) -> tuple[str, list]:
    """Condição que tira os anos cujo arquivo não tem a coluna CLASSI_FIN ("1=1" se não houver)."""
    sem = anos_sem_coluna(agravo, "CLASSI_FIN")
    return (f"ano NOT IN ({','.join('?' * len(sem))})", sem) if sem else ("1=1", [])


def classificacao_disponivel(agravo: str, ano_ini: int, ano_fim: int) -> bool | None:
    """``None`` sem fichas nos anos; ``False`` se o agravo não tem classificação (todos os casos contam,
    nenhum ano da janela com fichas tem CLASSI_FIN ou nenhuma ficha de ano com ela saiu de "Notificado");
    senão ``True``. Olha todos os anos baixados do agravo. Sem filtro de área."""
    fora, p = _fora_sem_classificacao(agravo)
    total, com_coluna, classificadas = conexao().execute(
        f"SELECT count(*) FILTER (WHERE ano BETWEEN ? AND ?), "
        f"count(*) FILTER (WHERE ano BETWEEN ? AND ? AND {fora}), "
        f"count(*) FILTER (WHERE situacao <> 'Notificado' AND {fora}) FROM {_fonte(agravo)}",
        [ano_ini, ano_fim, ano_ini, ano_fim, *p, *p]).fetchone()
    if not total:
        return None
    return bool(com_coluna) and bool(classificadas) and not cat.obter(agravo).todos_casos


def _em_aberto_sql(agravo: str, referencia: date | None) -> tuple[str, list]:
    """Condição de ficha sem classificação final há mais de 60 dias na ``referencia`` (não lê DT_ENCERRA).
    Nos anos com CLASSI_FIN, "Notificado" é um lote ainda sem nenhuma classificação, isto é, em aberto."""
    fora, p = _fora_sem_classificacao(agravo)
    return (f"situacao IN ('Em aberto/Ign.', 'Notificado') AND date_diff('day', data_notificacao, ?) > 60 AND {fora}",
            [referencia, *p])


def em_aberto_60(f: Filtro, referencia: date) -> int:
    """Fichas em aberto há mais de 60 dias na ``referencia`` (ver ``_em_aberto_sql``)."""
    w, p = replace(f, contagem="todas").where()
    aberto, pa = _em_aberto_sql(f.agravo, referencia)
    return conexao().execute(
        f"SELECT count(*) FILTER (WHERE {aberto}) FROM {_fonte(f.agravo)} WHERE {w}", pa + p).fetchone()[0]


def por_semana(f: Filtro) -> pd.DataFrame:
    w, p = f.where()
    return _q(f"""SELECT ano_epi, sem_epi, count(*) casos FROM {_fonte(f.agravo)}
                  WHERE {w} AND ano_epi BETWEEN ? AND ? GROUP BY 1, 2 ORDER BY 1, 2""",
              p + [f.ano_ini, f.ano_fim])


def semana_por_municipio(f: Filtro, semanas: tuple[int, ...]) -> pd.DataFrame:
    """Casos por município, ano e semana epidemiológica; quem chama escolhe a linha (sem filtro de ``ano_epi``)."""
    w, p = f.where()
    return _q(f"""SELECT {f.col_mun} cod6, ano_epi, sem_epi, count(*) casos FROM {_fonte(f.agravo)}
                  WHERE {w} AND {f.col_mun} IS NOT NULL AND sem_epi IN ({','.join('?' * len(semanas))})
                  GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""", p + list(semanas))


def totais_por_municipio(f: Filtro) -> pd.DataFrame:
    """Casos por município e ano epidemiológico (totais anuais)."""
    w, p = f.where()
    return _q(f"""SELECT {f.col_mun} cod6, ano_epi, count(*) casos FROM {_fonte(f.agravo)}
                  WHERE {w} AND {f.col_mun} IS NOT NULL GROUP BY 1, 2 ORDER BY 1, 2""", p)


def ultima_notificacao(agravo: str, ano: int | None = None) -> date | None:
    """Data da última notificação do agravo; com ``ano``, só do arquivo daquele ano de notificação."""
    w, p = ("", []) if ano is None else (" WHERE ano = ?", [ano])
    return conexao().execute(f"SELECT max(data_notificacao) FROM {_fonte(agravo)}{w}", p).fetchone()[0]


def por_mes(f: Filtro) -> pd.DataFrame:
    w, p = f.where()
    return _q(f"""SELECT date_trunc('month', data_referencia) mes, count(*) casos FROM {_fonte(f.agravo)}
                  WHERE {w} AND data_referencia IS NOT NULL AND year(data_referencia) BETWEEN ? AND ?
                  GROUP BY 1 ORDER BY 1""", p + [f.ano_ini - 1, f.ano_fim])


def por_municipio(f: Filtro) -> pd.DataFrame:
    w, p = f.where()
    return _q(f"""
        WITH c AS (
            SELECT {f.col_mun} cod6, count(*) casos, count(*) FILTER (WHERE obito) obitos
            FROM {_fonte(f.agravo)} WHERE {w} AND {f.col_mun} IS NOT NULL GROUP BY 1),
        pp AS (SELECT cod6, sum(populacao) pessoas_ano, avg(populacao) pop_media
               FROM pop WHERE ano BETWEEN ? AND ? GROUP BY 1)
        SELECT c.cod6, coalesce(m.municipio, 'Código ' || c.cod6) municipio, m.uf,
               c.casos, c.obitos, pp.pop_media populacao,
               c.casos * 100000.0 / nullif(pp.pessoas_ano, 0) incidencia
        FROM c LEFT JOIN mun m USING (cod6) LEFT JOIN pp USING (cod6)
        ORDER BY c.casos DESC, c.cod6""", p + [f.ano_ini, f.ano_fim])


def por_ano(f: Filtro) -> pd.DataFrame:
    w, p = f.where()
    return _q(f"""SELECT ano, count(*) casos, count(*) FILTER (WHERE obito) obitos
                  FROM {_fonte(f.agravo)} WHERE {w} GROUP BY 1 ORDER BY 1""", p)


def contagem(f: Filtro, coluna: str, ignorar_confirmado: bool = False) -> pd.DataFrame:
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", coluna):
        raise ValueError(f"Nome de coluna inválido: {coluna!r}")
    filtro = Filtro(**{**f.__dict__, "contagem": "todas"}) if ignorar_confirmado else f
    w, p = filtro.where()
    return _q(f"""SELECT coalesce(CAST("{coluna}" AS VARCHAR), '') valor, count(*) casos
                  FROM {_fonte(f.agravo)} WHERE {w} GROUP BY 1 ORDER BY 2 DESC, 1""", p)


def _where_com_coluna(f: Filtro, coluna: str) -> tuple[str, list, list[int]] | None:
    """``where`` do filtro só com os anos cujo arquivo tem a coluna, e os anos do período que ficaram
    fora; ``None`` se nenhum ano do período tem a coluna (a pergunta não existe na ficha)."""
    periodo = [a for a in anos(f.agravo) if f.ano_ini <= a <= f.ano_fim]
    fora = [a for a in anos_sem_coluna(f.agravo, coluna) if a in periodo]
    # sem nenhum ano baixado no período, só o conjunto de colunas do agravo diz se o campo existe
    if coluna not in colunas(f.agravo) or (fora and len(fora) == len(periodo)):
        return None
    w, p = f.where()
    if fora:
        w, p = f"{w} AND ano NOT IN ({','.join('?' * len(fora))})", p + fora
    return w, p, fora


def raca_por_municipio(f: Filtro) -> tuple[pd.DataFrame, list[int]] | None:
    """(casos por município e raça/cor, anos sem o campo); município vazio vira texto vazio."""
    r = _where_com_coluna(f, "CS_RACA")
    if r is None:
        return None
    w, p, fora = r
    return _q(f"""SELECT coalesce({f.col_mun}, '') cod6, raca valor, count(*) casos FROM {_fonte(f.agravo)}
                  WHERE {w} GROUP BY 1, 2 ORDER BY 1, 2""", p), fora


def por_pais_infeccao(f: Filtro) -> tuple[pd.DataFrame, list[int]] | None:
    """(casos por código do país provável de infecção, anos sem o campo); código vazio vira texto vazio."""
    r = _where_com_coluna(f, "COPAISINF")
    if r is None:
        return None
    w, p, fora = r
    return _q(f"""SELECT coalesce(trim(CAST(COPAISINF AS VARCHAR)), '') codigo, count(*) casos
                  FROM {_fonte(f.agravo)} WHERE {w} GROUP BY 1 ORDER BY 1""", p), fora


def cruzamento(f: Filtro, linha: str, coluna: str) -> pd.DataFrame:
    """Casos por par de valores das duas colunas; campo vazio vira ''."""
    for c in (linha, coluna):
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", c):
            raise ValueError(f"Nome de coluna inválido: {c!r}")
    w, p = f.where()
    return _q(f"""SELECT coalesce(CAST("{linha}" AS VARCHAR), '') linha, coalesce(CAST("{coluna}" AS VARCHAR), '') coluna,
                         count(*) casos
                  FROM {_fonte(f.agravo)} WHERE {w} GROUP BY 1, 2 ORDER BY 1, 2""", p)


def piramide(f: Filtro) -> pd.DataFrame:
    w, p = f.where()
    return _q(f"""SELECT faixa_etaria, sexo, count(*) casos FROM {_fonte(f.agravo)}
                  WHERE {w} AND faixa_etaria IS NOT NULL AND sexo IN ('Masculino','Feminino')
                  GROUP BY 1, 2 ORDER BY 1, 2""", p)


_COLUNAS_TABELA = """ano, data_notificacao, data_sintomas, sem_epi, uf_not, mun_not,
    uf_res, mun_res, idade, faixa_etaria, sexo, raca, classificacao, situacao, criterio_confirmacao,
    evolucao_caso, hospitalizado"""


def registros(f: Filtro, limite: int | None = 1000, todas_colunas: bool = False, inicio: int = 0) -> pd.DataFrame:
    w, p = f.where()
    cols = "* EXCLUDE (filename, file_row_number)" if todas_colunas else _COLUNAS_TABELA
    lim = f"LIMIT {int(limite)} OFFSET {max(0, int(inicio))}" if limite else ""
    # o desempate pela posição no arquivo deixa a ordem sempre igual: sem ele,
    # registros com a mesma data trocavam de lugar e se repetiam entre as páginas
    return _q(f"""SELECT {cols} FROM {_fonte(f.agravo, posicao=True)} WHERE {w}
                  ORDER BY data_notificacao DESC NULLS LAST, filename, file_row_number {lim}""", p)


def total_registros(f: Filtro) -> int:
    w, p = f.where()
    return int(_q(f"SELECT count(*) n FROM {_fonte(f.agravo)} WHERE {w}", p)["n"].iloc[0])
