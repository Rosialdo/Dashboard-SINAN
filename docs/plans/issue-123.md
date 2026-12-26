# Plano — ISSUE #123: população vulnerável, HIV e assuntos parecidos no site publicado

**Objetivo:** no site publicado, os quadros de "Outras variáveis" sobre população vulnerável, HIV e aids, orientação
sexual, identidade de gênero, deficiência, transtorno mental, álcool e drogas seguem a regra das variáveis sensíveis:
com município, regional ou DF não aparecem; sem eles, os números de 1 a 4 viram "menos de 5".

**Regra:** a que já existe (`servicos.sensivel` e `servicos.quadro_sensivel`, §7.5 do roadmap). Não muda regra epidemiológica.
Continua as ISSUES #53 e #116 (`docs/plans/issue-53.md`, `docs/plans/issue-116.md`).

## Critérios de aceite

1. Nenhum campo escolhido mostra número de 1 a 4 sem município, nem aparece com município ou regional, com teste por campo.
2. O modo local continua igual, com teste por campo.
3. "Sobre os dados" e a §7.5 do roadmap atualizados.
4. **Manual, fora desta PR:** conferir na VPS se há dados de tuberculose e não baixar tuberculose lá antes do fechamento.

## Decisões (26/12/2026, a confirmar pelo responsável)

Ficou a opção que mais protege; para voltar atrás em um campo, basta tirá-lo da lista. Nomes, fichas e respostas foram
conferidos nos `.def` e `.cnv` de `referencia/tabnet`.

| Assunto | Pedidos na issue | Achados na conferência, do mesmo assunto |
|---|---|---|
| Presa ou em instituição | `POP_LIBER`, `INSTITUCIO` (tuberculose) | `ID_OCUPA_N` (ocupação, com a resposta "Presidiário": zika, toxoplasmose, rubéola congênita, esporotricose) |
| Situação de rua, benefício do governo, profissional de saúde | `POP_RUA`, `BENEF_GOV`, `POP_SAUDE` (tuberculose) | – |
| HIV, aids e antirretroviral | `HIV` (tuberculose e leishmaniose visceral), `AGRAVAIDS`, `ANT_RETRO` (tuberculose), `CLI_CO_HIV` (leishmaniose tegumentar), `ANT_AIDS` (meningite), `ANTI_HIV`, `FO_ANT_HIV` (material biológico), `PROC_HIV` (violência) | `AZT3TC`, `AZT3TC_IND`, `AZT3TC_NFV`, `OUTRO_ARV` (antirretrovirais, material biológico) |
| Orientação sexual e identidade de gênero | `ORIENT_SEX`, `IDENT_GEN` (violência) | `REL_SEXUAL` (relações só com homens, só com mulheres), `VIOL_MOTIV` (motivação: homofobia, situação de rua, deficiência) |
| Deficiência | `DEF_TRANS`, `DEF_OUT` (violência) | `DEF_FISICA`, `DEF_VISUAL`, `DEF_AUDITI`, `DEF_MENTAL` |
| Transtorno mental | `MENTAL` (dermatoses, LER/DORT e perda auditiva) | `AGRAVDOENC` (tuberculose), `TRAN_MENT`, `TRAN_COMP`, `CONS_MENT`, `CONS_COMP`, `CONS_ESTRE` (violência) |
| Álcool e drogas | `AGRAVALCOO`, `AGRAVDROGA` (tuberculose), `AUTOR_ALCO` (violência), `ALCOOL`, `DROGAS` (transtorno mental do trabalho) | `PSICO_FARM` (psicofármacos, transtorno mental do trabalho) |

- **Lista geral, não por agravo:** todos entram em `CAMPOS_SENSIVEIS`, porque em nenhuma ficha o mesmo nome trata de outra coisa.
- **Efeito em dado que já pode estar no ar:** `ID_OCUPA_N` existe na zika, que o servidor baixa. A ocupação deixa de aparecer
  com município, regional ou DF nessa ficha, e no recorte estadual os números de 1 a 4 viram "menos de 5".
- **Dois quadros de ocupação:** "completitude Ocupação" soma as mesmas respostas de "Ocupação fora CBO", e a diferença entre
  eles daria o número de presos escondido. No site publicado, o primeiro não aparece em nenhum recorte. Nenhum outro
  campo sensível tem dois quadros na mesma ficha.
- **Outros caminhos:** no site publicado, esses campos só saem por `/api/variavel`. Perfil, indicadores, mapa e
  exportação por município ou regional não os usam, nem "Qualidade" e "Exige atenção"; a tabulação cruzada e as fichas não existem nesse modo.

## Tarefas (teste primeiro, `uv run pytest` + `uv run ruff check .`, commit)

1. `tests/test_campos_vulneraveis.py`: cada campo de cada ficha no estado, com município e com regional, e no modo local;
   e uma varredura dos rótulos oficiais que falha se surgir campo do mesmo assunto sem decisão. Depois,
   `CAMPOS_SENSIVEIS` em `sinan/api/servicos.py`.
2. "Sobre os dados" (`web/js/paginas/sobre.js`), §7.5 do roadmap e `CLAUDE.md`.
3. Conferência na tela no modo publicado, com e sem município, e em "Sobre os dados": 1366 px e 390 px.

## Riscos

- Os quadros perdem números que o TabNet mostra; quem precisa do exato usa o modo local.
- Comparar filtros diferentes ainda pode revelar número pequeno: risco já aceito na §7.5.

## Fora do escopo (a decidir pelo responsável)

- `AGENTE_TOX` (intoxicação exógena), que tem a resposta "Drogas de abuso": é a pergunta principal dessa ficha, e escondê-la tira
  também agrotóxicos e medicamentos do recorte por município.
- Assuntos próximos, mas que a issue não cita: violência sexual, tentativa de suicídio (`CONS_SUIC`), doença sexualmente transmissível
  (`CONS_DST`, `PROC_DST`), hepatites, outras doenças que baixam a imunidade (`ANT_IMUNO`), tabagismo e grau de
  incapacidade na hanseníase. Também a lesão autoprovocada (`LES_AUTOP`), a quimioprofilaxia recusada ou não indicada
  (`RECUSA_QUI`, `SEM_QUIMIO`, material biológico) e o encaminhamento `CAPES` (transtorno mental do trabalho).
- Falsos achados da varredura: na paralisia flácida, `ANT_30_DIA` (viagem antes da deficiência motora) e `CON_DESCAR`
  (diagnóstico de quem não tinha a doença).
- Agravos de HIV, aids e sífilis e os totais por município (ISSUE #125).
