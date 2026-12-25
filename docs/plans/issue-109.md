# Plano — ISSUE #109: o Distrito Federal segue a regra do município no site publicado

**Objetivo:** no site publicado, escolher o DF não pode mostrar o que fica escondido ao escolher Brasília, seu único
município: os dois recortes têm as mesmas fichas.

**Decisão (25/12/2026, responsável do projeto):** a UF de um só município segue a regra do município. O modo local não muda.

## Critérios de aceite

1. Publicado, UF "DF" sem município: as mesmas respostas de Brasília para curva por semana, casos por mês, faixa
   histórica, informações sensíveis e números de "Exige atenção".
2. O mesmo quando o recorte dá no DF por outro caminho (tabela abaixo).
3. DF com outra UF do site, ou qualquer outra UF, continua recorte estadual.
4. A tela dá o motivo certo (privacidade, e não "há poucos casos"). O modo local fica igual.
5. Decisão na §7.5 do roadmap, em "Sobre os dados" e no `CLAUDE.md`.

## Decisões técnicas

- **Sem fixar "DF":** a regra vale quando as UFs do recorte somam um só município em `referencia/municipios.csv`
  (`consultas.municipios_da_uf`). A tela faz a mesma conta com os municípios de `/api/meta`.
- **UFs do recorte:** as pedidas que estão na base do site; se nenhuma está, as pedidas; sem pedido, as da base. O filtro das fichas usa só o que veio no
  pedido, então, com a base só do DF:

| Pedido | Fichas que o servidor conta | Regra |
|---|---|---|
| `ufs=DF` | DF | município |
| sem `ufs` | todas, ou seja, as do DF | município |
| `ufs=DF,ZZ` ou `ufs=DF,RR` (RR fora da base) | DF e, no máximo, poucas fichas de fora | município |
| `ufs=DF`, com a base só de RR | moradores do DF notificados em RR, como em `mun=530010` | município |

  Com a base "Brasil inteiro", nenhuma UF escolhida é o país: não há restrição.
- **Tela:** `recorteMunicipal()` também decide a geometria e os textos do mapa, nos dois modos, e não muda. A privacidade
  passa para `recorteRestrito()`, usada em `kpis.js` e `perfil.js`, que só responde sim no site publicado.
- **Textos:** os avisos de "município ou regional" passam a citar o Distrito Federal.

## Passos (teste primeiro, commit a cada um)

1. Este plano.
2. Servidor: `Contexto.restrito` e testes em `tests/test_publicacao.py` com fichas fictícias do DF.
3. Tela: `recorteRestrito()`, avisos e testes em `tests/test_privacidade_navegador.py`.
4. "Sobre os dados", §7.5 e `CLAUDE.md`; suíte, lint e telas de verdade nos dois modos.

## Riscos

- **Conta de menos entre pedidos:** num site com DF e RR, o total sem UF menos o de RR dá o DF. É o risco entre pedidos já
  aceito em `docs/plans/issue-53.md`.
- **UF da base sem fichas baixadas:** a regra olha a configuração do site. Se ela tiver DF e RR, mas só o DF tiver
  fichas, o recorte sem UF continua estadual.

## Fora do escopo

Estado em que só um município tem casos, corte de contagens não sensíveis e mudança no modo local.
