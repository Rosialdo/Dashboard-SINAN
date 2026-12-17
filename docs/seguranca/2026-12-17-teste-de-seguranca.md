# Teste de segurança do painel publicado (dezembro de 2026)

## Resumo

Em 17/12/2026 a equipe fez um teste de segurança autorizado e não destrutivo no painel publicado, comparando o
que o código deveria expor com o que o site realmente expõe. **Não foi encontrado nenhum problema crítico, alto
ou médio.** As proteções previstas no código e na configuração do servidor estão funcionando. Alguns ajustes
de endurecimento, de baixa severidade, foram identificados e estão sendo tratados.

Este documento é a versão pública do teste. Detalhes de infraestrutura (endereços, portas e achados ainda sem
correção) ficam num relatório interno, fora do repositório.

## Como o teste foi feito

- **Autorização:** dada pelo responsável pelo projeto, com escopo restrito ao domínio do painel.
- **Regras:** só pedidos de leitura (GET, HEAD, OPTIONS), um por vez e devagar, sem força bruta, sem varredura
  agressiva e sem baixar dados de verdade.
- **Ferramentas:** `curl`, `openssl`, consultas de DNS, testes de conexão simples e leitura do código e do
  histórico do Git.
- **Código comparado:** a branch `develop` no commit `f8016a3`, que era a versão publicada.

## O que foi verificado e está correto

**Servidor e rede**
- O painel só é alcançável pelo proxy com HTTPS. A porta interna da aplicação e a de administração do proxy
  não respondem pela internet.
- Acessar o servidor sem o nome do domínio não mostra o painel.

**Arquivos que não podem ser servidos**
- Arquivos de segredos e configuração (`.env` e variantes, `compose.yaml`, `Dockerfile`, `pyproject.toml`),
  a pasta `.git`, backups, a pasta de dados e os arquivos internos do projeto: todos respondem 404.
- As pastas da interface não listam o conteúdo, e tentativas de sair da pasta de arquivos estáticos com `../`
  falham.
- A imagem do servidor só leva os arquivos necessários para rodar (lista explícita no `.dockerignore`).

**Modo público**
- A documentação interativa da API está desligada.
- As rotas que baixam ou apagam dados não existem no site publicado.
- Fichas individuais (lista de registros e exportação completa) respondem 403. Só saem números agregados.

**Erros, cabeçalhos e HTTPS**
- Mensagens de erro são curtas, sem detalhes internos, caminhos de arquivos ou versões de programas.
- Pedidos vindos de outros sites são recusados.
- Presentes: `Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options` e `Referrer-Policy`.
  O cabeçalho `Server` não aparece nas respostas HTTPS.
- HTTP redireciona para HTTPS. Certificado válido, com renovação automática. TLS 1.0 e 1.1 são recusados.

**Código**
- Nenhuma senha, chave ou token no código nem em todo o histórico do Git. O único arquivo de ambiente
  versionado é o `.env.exemplo`, que é só um modelo.

## Melhorias identificadas

Todas de severidade baixa ou informativa. Cada uma é tratada num branch próprio e será descrita aqui quando
for publicada.

| Assunto | Situação |
|---|---|
| Cabeçalhos extras de proteção no proxy | em andamento |
| Ajustes no redirecionamento HTTP | em andamento |
| Validação de origem mais restrita no modo público | em andamento |
| Mensagens de erro em português simples | em andamento |
| Revisão da configuração do servidor | em andamento |

## Próximo teste

Repetir o teste depois que as melhorias forem publicadas e a cada mudança grande na forma de publicar o painel
(proxy, `compose.yaml` ou `Dockerfile`).
