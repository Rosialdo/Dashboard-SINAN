"""Gera os arquivos da pasta ``referencia/`` (uso do desenvolvedor).

Esses arquivos já vêm prontos no repositório para que o dashboard funcione
sem internet. Só é preciso rodar este script de novo para atualizar a
população do IBGE, os rótulos do TabNet ou as regionais de saúde:

    uv run python scripts/gerar_referencias.py
    uv run python scripts/gerar_referencias.py populacao_sexo_idade   # ~46 MB de download
    uv run python scripts/gerar_referencias.py unidades               # ~57 MB de download
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import re
import sys
import tempfile
import urllib.request
import zipfile
from ftplib import FTP
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
REF = RAIZ / "referencia"
TABNET = REF / "tabnet"

IBGE = "https://servicodados.ibge.gov.br/api"


def baixar(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=300) as r:
        dados = r.read()
    if dados[:2] == b"\x1f\x8b":
        dados = gzip.decompress(dados)
    return dados


def baixar_json(url: str):
    return json.loads(baixar(url).decode("utf-8"))


# ---------------------------------------------------------------- TabNet
def paises_cnv(dbf: Path) -> str:
    """Tabela de países do TabNet (``paisnet.dbf``) no formato .cnv, que ``sinan.tabnet.ler_cnv`` já lê."""
    sys.path.insert(0, str(RAIZ))  # o projeto não é pacote instalável
    from sinan.dbf import iterar_dbf
    paises = pd.concat(iterar_dbf(dbf))
    linhas = []
    for i, (cod, nome) in enumerate(sorted(zip(paises["ID_PAIS"].astype(int), paises["NM_PAIS"], strict=True)), 1):
        nome = nome.encode("latin-1").decode("cp850")  # o arquivo é do DOS; iterar_dbf lê como latin-1
        linhas.append(f"{f'{i:>5}  {nome}':<59}{cod}\n")
    return f"; paisnet.dbf do TabNet: nomes de ID_PAIS e COPAISINF\n{len(linhas)}  4\n{''.join(linhas)}"


def corrigir_def(nome: str, texto: str) -> str:
    """Na sífilis congênita, usa a tabela de evolução própria da ficha no lugar da genérica do .def oficial (ISSUE #125)."""
    if nome.lower() != "sifilisnet.def":
        return texto
    nota = "; Vivoobit.cnv não tem aborto (4) nem natimorto (5), que são respostas desta ficha: EVO_SC.CNV é a tabela oficial dela\r\n"
    return re.sub(r"(XEvolução,\s+EVOLUCAO,\s+1,\s+)Vivoobit\.cnv", lambda m: f"{nota}{m[1]}EVO_SC.CNV", texto)


def gerar_tabnet() -> None:
    """Copia os arquivos .def e .cnv (rótulos oficiais) do tabulador do SINAN."""
    TABNET.mkdir(parents=True, exist_ok=True)
    ftp = FTP("ftp.datasus.gov.br", timeout=120)
    ftp.login()
    ftp.cwd("/dissemin/publicos/SINAN/AUXILIAR")
    total = 0
    for nome_zip in ["TAB_SINANNET.zip", "TAB_SINANONLINE.zip"]:
        buf = io.BytesIO()
        ftp.retrbinary(f"RETR {nome_zip}", buf.write)
        with zipfile.ZipFile(buf) as z:
            for info in z.infolist():
                nome = Path(info.filename).name
                ext = nome.lower().rsplit(".", 1)[-1]
                if nome.lower() == "paisnet.dbf":
                    with tempfile.TemporaryDirectory() as pasta:
                        (dbf := Path(pasta) / "paisnet.dbf").write_bytes(z.read(info))
                        (TABNET / "paisnet.cnv").write_text(paises_cnv(dbf), encoding="utf-8")
                if ext not in ("def", "cnv") or nome.startswith("-"):
                    continue
                if info.file_size > 300_000:  # tabelas enormes (unidades, CBO...) não são usadas
                    continue
                texto = corrigir_def(nome, z.read(info).decode("latin-1"))
                (TABNET / nome.lower()).write_text(texto, encoding="utf-8")
                total += 1
    ftp.quit()
    print(f"TabNet: {total} arquivos de rótulos")


# ------------------------------------------------------------ Municípios
def gerar_municipios() -> list[dict]:
    dados = baixar_json(f"{IBGE}/v1/localidades/municipios")
    linhas = []
    for m in dados:
        micro = m.get("microrregiao") or {}
        uf = (micro.get("mesorregiao") or {}).get("UF") or m["regiao-imediata"]["regiao-intermediaria"]["UF"]
        linhas.append({
            "cod6": str(m["id"])[:6],
            "cod7": str(m["id"]),
            "municipio": m["nome"],
            "uf": uf["sigla"],
            "uf_cod": str(uf["id"]),
            "uf_nome": uf["nome"],
            "regiao": uf["regiao"]["nome"],
        })
    linhas.sort(key=lambda r: r["cod7"])
    with open(REF / "municipios.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    print(f"Municípios: {len(linhas)}")
    return linhas


# ---------------------------------------------------- Regionais de saúde
def gerar_regionais() -> None:
    """Município → regional de saúde, da Base Territorial do DATASUS (a edição mais recente)."""
    ftp = FTP("ftp.datasus.gov.br", timeout=120)
    ftp.login()
    ftp.cwd("/territorio/tabelas")
    ftp.cwd(max(n for n in ftp.nlst() if n.isdigit()))
    nome_zip = max(n for n in ftp.nlst() if n.lower().endswith(".zip"))  # "06-base_territorial_jun26.zip"
    buf = io.BytesIO()
    ftp.retrbinary(f"RETR {nome_zip}", buf.write)
    ftp.quit()
    with zipfile.ZipFile(buf) as z:
        def ler(nome: str, sep: str) -> list[dict]:
            return list(csv.DictReader(io.StringIO(z.read(nome).decode("utf-8")), delimiter=sep))
        nomes = {r["CO_REGSAUD"]: " ".join(r["DS_NOME"].split()) for r in ler("tb_regsaud.csv", ",")}  # há espaços duplos
        rel = ler("rl_municip_regsaud.csv", ";")
    linhas = sorted((r["CO_MUNICIP"], r["CO_REGSAUD"], nomes[r["CO_REGSAUD"]]) for r in rel)
    with open(REF / "regionais_saude.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["cod6", "regional_cod", "regional"])
        w.writerows(linhas)
    print(f"Regionais de saúde: {len(linhas)} municípios, {len(nomes)} regionais ({nome_zip})")


# ------------------------------------------------------------- População
def _serie(url: str) -> dict[str, dict[int, int]]:
    out: dict[str, dict[int, int]] = {}
    for var in baixar_json(url):
        for res in var["resultados"]:
            for s in res["series"]:
                cod = s["localidade"]["id"][:6]
                for ano, v in s["serie"].items():
                    if v and v.isdigit():
                        out.setdefault(cod, {})[int(ano)] = int(v)
    return out


def gerar_populacao(municipios: list[dict]) -> None:
    """Estimativas anuais do IBGE (tabela 6579) + Censo 2022 (tabela 4714).

    Anos sem estimativa (2007, 2010, 2023...) são interpolados linearmente;
    anos fora da série repetem o valor mais próximo.
    """
    periodos = [p["id"] for p in baixar_json(f"{IBGE}/v3/agregados/6579/periodos")]
    pop: dict[str, dict[int, int]] = {}
    for ano in periodos:
        parte = _serie(f"{IBGE}/v3/agregados/6579/periodos/{ano}/variaveis/9324?localidades=N6[all]")
        for cod, serie in parte.items():
            pop.setdefault(cod, {}).update(serie)
        print(f"  população {ano}: {len(parte)} municípios")
    censo = _serie(f"{IBGE}/v3/agregados/4714/periodos/2022/variaveis/93?localidades=N6[all]")
    for cod, serie in censo.items():
        pop.setdefault(cod, {}).update(serie)

    anos = range(2000, 2031)
    linhas = []
    for m in municipios:
        serie = pop.get(m["cod6"], {})
        if not serie:
            continue
        conhecidos = sorted(serie)
        for ano in anos:
            if ano in serie:
                v = serie[ano]
            elif ano < conhecidos[0]:
                v = serie[conhecidos[0]]
            elif ano > conhecidos[-1]:
                v = serie[conhecidos[-1]]
            else:
                a = max(k for k in conhecidos if k < ano)
                b = min(k for k in conhecidos if k > ano)
                v = round(serie[a] + (serie[b] - serie[a]) * (ano - a) / (b - a))
            linhas.append((m["cod6"], ano, v))
    with open(REF / "populacao.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["cod6", "ano", "populacao"])
        w.writerows(linhas)
    print(f"População: {len(linhas)} linhas")


# ------------------------------------------------- População por sexo e idade
# ~3,5 MB por ano (2025: 8,3 MB); 2015-2026 cobre os anos baixados hoje com menos de 50 MB
ANOS_SEXO_IDADE = range(2015, 2027)
SEXO_POPSVS = {"1": "Masculino", "2": "Feminino"}  # os mesmos textos de processar.SEXO


def gerar_populacao_sexo_idade() -> None:
    """Estimativas do DATASUS por município, sexo e idade (as do TabNet), uma coluna por faixa do painel.

    Fonte: ftp.datasus.gov.br/dissemin/publicos/IBGE/POPSVS (POPSBRaa.zip, um DBF por ano com
    COD_MUN, ANO, SEXO, IDADE de 0 a 80 (80 = 80 ou mais) e POP). Nada é interpolado.
    """
    sys.path.insert(0, str(RAIZ))  # o projeto não é pacote instalável
    from sinan.dbf import iterar_dbf
    from sinan.processar import _LIMITES, FAIXAS

    partes = []
    ftp = FTP("ftp.datasus.gov.br", timeout=120)
    ftp.login()
    ftp.cwd("/dissemin/publicos/IBGE/POPSVS")
    with tempfile.TemporaryDirectory() as tmp:
        for ano in ANOS_SEXO_IDADE:
            buf = io.BytesIO()
            ftp.retrbinary(f"RETR POPSBR{ano % 100:02d}.zip", buf.write)
            with zipfile.ZipFile(buf) as z:
                nome = next(n for n in z.namelist() if n.lower().endswith(".dbf"))
                dbf = Path(tmp) / f"pop{ano}.dbf"
                dbf.write_bytes(z.read(nome))
            df = pd.concat(iterar_dbf(dbf))
            dbf.unlink()
            df = pd.DataFrame({
                "cod6": df["COD_MUN"].str[:6], "ano": df["ANO"].astype(int),
                "sexo": df["SEXO"].map(SEXO_POPSVS),
                "faixa": pd.cut(df["IDADE"].astype(int), _LIMITES, right=False, labels=FAIXAS).astype(str),
                "populacao": df["POP"].astype(int),
            })
            if df["sexo"].isna().any() or set(df["ano"]) != {ano} or df["faixa"].eq("nan").any():
                raise ValueError(f"POPSBR{ano % 100:02d}: sexo, ano ou idade fora do esperado")
            partes.append(df.groupby(["cod6", "ano", "sexo", "faixa"], as_index=False, observed=True)["populacao"].sum())
            print(f"  população por sexo e idade {ano}: {df['cod6'].nunique()} municípios")
    ftp.quit()
    # uma coluna por faixa: o arquivo fica com metade do tamanho do formato longo
    tabela = (pd.concat(partes).pivot(index=["cod6", "ano", "sexo"], columns="faixa", values="populacao")
              .reindex(columns=FAIXAS).fillna(0).astype(int).reset_index())
    # mtime=0: o mesmo conteúdo gera o mesmo arquivo (o git não vê mudança à toa)
    with gzip.GzipFile(REF / "populacao_sexo_idade.csv.gz", "wb", mtime=0) as fh:
        fh.write(tabela.to_csv(index=False, lineterminator="\n").encode("utf-8"))
    print(f"População por sexo e idade: {len(tabela)} linhas")


# ------------------------------------------------------------ Unidades de saúde
CNES = "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/CNES/cnes_estabelecimentos_csv.zip"


def tabela_unidades(df: pd.DataFrame) -> pd.DataFrame:
    """Código e nome das unidades, inclusive as desativadas (fichas antigas apontam para elas).

    Sem as que mais levam o nome da pessoa que atende: pessoa física (natureza jurídica 4xxx), empresário
    individual (2135), nome com CPF e, fora das públicas (1xxx) e sem fins lucrativos (3xxx), consultório
    isolado (tipo 22), clínica (36) e apoio a diagnóstico e terapia (39). Reduz, mas não zera, os nomes de pessoas.
    """
    natureza, nome = df["CO_NATUREZA_JUR"], df["NO_FANTASIA"].str.split().str.join(" ")
    particular = ~natureza.str.match("1|3", na=False)
    fica = (natureza.notna() & ~natureza.str.match("4|2135", na=False)
            & ~(particular & df["TP_UNIDADE"].isin(["22", "36", "39"]))
            & nome.fillna("").ne("") & ~nome.str.contains(r"(?<!\d)\d{11}(?!\d)", na=False))
    return (df.assign(cnes=df["CO_CNES"].str.zfill(7), nome=nome)
            .loc[fica, ["cnes", "nome"]].sort_values("cnes", ignore_index=True))


def gerar_unidades() -> None:
    """Nomes do CNES, dos dados abertos do Ministério da Saúde (um arquivo com o Brasil todo, refeito todo dia)."""
    with zipfile.ZipFile(io.BytesIO(baixar(CNES))) as z:
        info = z.infolist()[0]
        with z.open(info) as fh:
            df = pd.read_csv(fh, sep=";", encoding="latin-1", dtype=str,
                             usecols=["CO_CNES", "NO_FANTASIA", "CO_NATUREZA_JUR", "TP_UNIDADE"])
    t = tabela_unidades(df)
    with gzip.GzipFile(REF / "unidades_cnes.csv.gz", "wb", mtime=0) as fh:
        fh.write(t.to_csv(index=False, lineterminator="\n").encode("utf-8"))
    print(f"Unidades de saúde: {len(t)} de {len(df)}. Arquivo de {info.date_time[2]:02d}/{info.date_time[1]:02d}/"
          f"{info.date_time[0]}: atualize essa data no README e em web/js/paginas/sobre.js")


# ------------------------------------------------------------------ Mapa
def gerar_mapa() -> None:
    url = (f"{IBGE}/v3/malhas/paises/BR?formato=application/vnd.geo%2Bjson"
           "&intrarregiao=municipio&qualidade=minima")
    geo = baixar_json(url)
    for f in geo["features"]:
        cod7 = str(f["properties"].get("codarea"))
        f["properties"] = {"cod6": cod7[:6]}
        f["id"] = cod7[:6]
    texto = json.dumps(geo, separators=(",", ":"))
    (REF / "municipios.geojson").write_text(texto, encoding="utf-8")
    print(f"Mapa: {len(geo['features'])} municípios, {len(texto) / 1e6:.1f} MB")


if __name__ == "__main__":
    REF.mkdir(exist_ok=True)
    etapas = sys.argv[1:] or ["tabnet", "municipios", "mapa", "regionais"]
    if "tabnet" in etapas:
        gerar_tabnet()
    if "municipios" in etapas:
        gerar_populacao(gerar_municipios())
    if "mapa" in etapas:
        gerar_mapa()
    if "regionais" in etapas:
        gerar_regionais()
    if "populacao_sexo_idade" in etapas:  # fora do padrão: ~46 MB de download
        gerar_populacao_sexo_idade()
    if "unidades" in etapas:  # fora do padrão: ~57 MB de download
        gerar_unidades()
