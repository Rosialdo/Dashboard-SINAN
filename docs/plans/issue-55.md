# Plano — ISSUE #55: subpainéis da SES-RR e oropouche no FTP

**Objetivo:** fechar as duas lacunas da comparação com a SES-RR: o que mostram os subpainéis que não tinham sido
abertos e se o DATASUS publica oropouche no FTP. É análise e documentação; o código do painel não muda.

**Base:** `docs/analise/2026-11-comparacao-painel-ses-rr.md` e item 31 da seção 7.6 do roadmap.

## Critérios de aceite

1. Oropouche no FTP: sim ou não, com data, pastas olhadas e evidência, sem o filtro do catálogo do projeto. Se não
   estiver, onde o dado é público e se serve ao painel; e se aparece dentro de outra base.
2. Dengue, chikungunya, zika, oropouche, tuberculose e IST/aids da SES: o que mostram, filtros, indicadores, método do
   limite, período, atualização, o que temos igual, o que falta e o que não copiar.
3. Resultado numa seção nova e datada da comparação, com as lacunas marcadas como resolvidas e recomendações (adotar,
   adaptar, descartar). O que foi visto fica separado do que é dedução.
4. Item 31 do roadmap com o resultado e o link.

## Passos

1. Listar o FTP direto (`LIST`, com `ftplib`): SINAN inteiro e as pastas vizinhas.
2. Abrir cada subpainel num navegador sem janela, em ritmo de uso normal, e anotar o que aparece.
3. Procurar oropouche no portal de dados abertos e no site do Ministério da Saúde.
4. Comparar o limite do diagrama de controle com a mesma conta feita sobre os nossos dados.
5. Escrever a seção, atualizar o roadmap e rodar `uv run pytest` e `uv run ruff check .`.

## Riscos

- Os painéis mudam todo dia: cada número leva a data em que foi visto.
- O FTP é instável: o que não der para baixar em duas tentativas entra como não verificado.
- Contagens muito pequenas nos painéis da SES: não repetir perfil de caso único no documento.

## Fora do escopo

Mudar o painel, criar issues, baixar arquivos nacionais, extrair dados dos painéis em massa.
