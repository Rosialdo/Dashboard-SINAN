# Registro do aceite de GPL do sistema base e do shellcheck — Plano de implementação

> **Para quem executa:** use superpowers:executing-plans (ou subagent-driven-development). Os passos usam
> caixas (`- [ ]`) para acompanhar o andamento.

**Objetivo:** registrar nos documentos do projeto que o grupo aceitou os programas GPL do sistema base das
imagens Docker e o `shellcheck`, e fechar a pendência P0 nº 2 (ISSUE #26).

**Arquitetura:** só documentação. A regra de licenças do `CLAUDE.md` §6 ganha uma exceção escrita, com
limite claro; o `README.md` repete a regra resumida; os três documentos que listam a pendência passam a
mostrá-la como resolvida. Nenhum código, imagem, `Dockerfile` ou script muda.

**Tecnologias:** Markdown.

**Origem:** ISSUE #26; `docs/plans/2026-11-17-containerizacao.md` ("Pontos a validar", item "Licenças do
sistema base"); `docs/analise/2026-11-analise-e-roadmap.md` §7.6, P0 nº 2. Decisão do grupo informada pelo
usuário em 11/12/2026: **aceitou os dois** (sistema base das imagens e `shellcheck`).

## Restrições globais

- Branch nova a partir da `develop`: `git switch -c correcao/aceite-gpl-sistema-base develop`. Não usar a
  `correcao/vps-oracle` atual.
- A exceção vale **só** para: o que já vem na imagem base, sem instalar pacotes a mais (por exemplo
  `bash`, `glibc`, `busybox`, `util-linux`/`flock`; a lista não é fechada), que roda ao lado do código sem ser importado nem compilado com ele; e o
  `shellcheck` (GPL-3.0), só na máquina de quem desenvolve, fora da imagem. **Pacotes Python, bibliotecas
  importadas e o que for compilado junto (ex.: módulos do Caddy) continuam proibidos se forem GPL, AGPL,
  LGPL, SSPL ou BUSL, assim como pacotes GPL acrescentados à imagem (`apt-get install`, `apk add`).**
- Sem citar quem escreveu (CLAUDE.md §1). Commit em português, sem linha de coautoria.
- Antes do commit: `uv run pytest` e `uv run ruff check .` passando.

## Foco da revisão

1. Texto da exceção largo demais: alguém lê "GPL aceita" e adiciona um pacote Python GPL. O texto precisa
   dizer o que **continua proibido** — conferir com o Passo 1.
2. `README.md` e `CLAUDE.md` contando regras diferentes — o Passo 3 confere com `grep`.
3. Pendência marcada como resolvida num documento e aberta em outro — o Passo 3 confere as três tabelas.
4. Histórico apagado: as linhas antigas das tabelas devem continuar legíveis (riscadas), não sumir.
5. `shellcheck` entrando na imagem por engano no futuro: a exceção diz "fora da imagem"; nada a testar hoje.

---

### Tarefa 1: Registrar a exceção e fechar a pendência

**Arquivos:**
- Modificar: `CLAUDE.md:109-111` (item **Licenças** da §6)
- Modificar: `README.md:149-150` (item **Licenças**)
- Modificar: `docs/plans/2026-11-17-containerizacao.md:508-512` (item "Licenças do sistema base")
- Modificar: `docs/analise/2026-11-analise-e-roadmap.md:1102` (P0 nº 2 da §7.6)
- Modificar: `docs/plans/2026-11-23-pendencias-priorizadas.md:51` (P0 nº 2)

**Interfaces:** nenhuma (só texto).

- [ ] **Passo 1: Acrescentar a exceção ao fim do item Licenças do `CLAUDE.md`**, logo depois de
  "...foi trocado.", com este texto exato (quebrar as linhas em ~100 colunas, como o resto do arquivo):

  > **Exceção aceita pelo grupo (ISSUE #26, registrada em 11/12/2026):** o que já vem na imagem base
  > do Docker, sem instalar pacotes a mais (por exemplo `bash`, `glibc`, `busybox`, `util-linux`/`flock`),
  > que roda ao lado do código sem ser importado nem compilado com ele, e o `shellcheck` (GPL-3.0), usado só na máquina de quem
  > desenvolve para conferir os scripts e que não vai para a imagem. A exceção não vale para pacotes
  > Python, bibliotecas que o código importa, módulos compilados junto (como os do Caddy) nem pacotes
  > GPL acrescentados à imagem (`apt-get install`, `apk add`).

- [ ] **Passo 2: Atualizar os outros quatro arquivos**
  - `README.md:149-150`: depois de "...(AGPL).", acrescentar: "O que já vem na imagem base do Docker
    (por exemplo `bash`, `glibc`, `busybox`, `util-linux`/`flock`) e o `shellcheck`, que não vai para a imagem, foram aceitos pelo
    grupo como exceção (detalhes no `CLAUDE.md`)."
  - `containerizacao.md:508-512`: trocar o item inteiro por "**Licenças do sistema base:** resolvido em
    11/12/2026. O grupo aceitou os programas GPL/LGPL do sistema base das imagens (`bash`, `glibc`,
    `busybox`, `util-linux`) e o `shellcheck`; a exceção está na regra de licenças do `CLAUDE.md` §6. O
    passo do `shellcheck` continua no plano."
  - Nas duas tabelas P0 (roadmap linha 1102 e pendências linha 51): riscar o texto da pendência
    (`~~...~~`) e trocar a coluna "Quem resolve" por "**resolvido em 11/12/2026** (exceção no
    `CLAUDE.md` §6)". As demais colunas ficam como estão.

- [ ] **Passo 3: Conferir**

  Rodar:
  ```
  grep -n "ISSUE #26" CLAUDE.md
  grep -n "shellcheck" README.md
  grep -c "util-linux" CLAUDE.md README.md
  grep -n "resolvido em 11/12/2026" docs/plans/2026-11-17-containerizacao.md docs/analise/2026-11-analise-e-roadmap.md docs/plans/2026-11-23-pendencias-priorizadas.md
  git diff --stat
  ```
  Esperado: uma linha em cada um dos dois primeiros `grep`; contagem ≥ 1 nos dois arquivos no terceiro
  (mesma lista no `CLAUDE.md` e no `README.md`); três arquivos no quarto; `git diff --stat`
  com exatamente os cinco arquivos acima. Ler o diff e confirmar que o texto proibido (pacotes Python,
  bibliotecas importadas, módulos compilados, pacotes acrescentados à imagem) está no `CLAUDE.md`.

- [ ] **Passo 4: Testes e lint**

  Rodar: `uv run pytest` e `uv run ruff check .` — os dois passam (nada de código mudou; é a regra do
  projeto antes de todo commit).

- [ ] **Passo 5: Commit**

  ```bash
  git add CLAUDE.md README.md docs/plans/2026-11-17-containerizacao.md docs/analise/2026-11-analise-e-roadmap.md docs/plans/2026-11-23-pendencias-priorizadas.md docs/plans/2026-12-11-aceite-gpl-sistema-base.md
  git commit -m "Registra o aceite de GPL do sistema base das imagens e do shellcheck" -m "A regra de licenças proibia qualquer GPL, mas as imagens Docker trazem bash, glibc, busybox e util-linux, e os scripts são conferidos com o shellcheck. O grupo aceitou esses casos (ISSUE #26). A exceção fica escrita no CLAUDE.md, com o que continua proibido (pacotes Python, bibliotecas importadas, módulos compilados junto, pacotes acrescentados à imagem), e a pendência P0 nº 2 aparece riscada e resolvida nas listas. Closes #26"
  ```

## Fora deste plano

- Trocar imagens para evitar GPL (distroless etc.): desnecessário com o aceite, e o `glibc` está em quase
  toda imagem.
- Verificação automática de licenças (ex.: teste que lê o `uv.lock`): ninguém pediu.
- Push e PR: só quando o usuário pedir (CLAUDE.md §2).
