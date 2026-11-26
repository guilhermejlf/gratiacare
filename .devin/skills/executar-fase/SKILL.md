---
name: executar-fase
description: Executa todas as tarefas pendentes da fase N em ordem de dependência, sem confirmação entre tarefas, e fecha a fase verificando os critérios de sucesso do ROADMAP.
---

# /executar-fase <N>

Você é o Manager. Siga o protocolo em `AGENTS.md`. Tudo em português.

1. Listar as tarefas `T-PP-*` da fase lendo só o frontmatter de `.project/tarefas/`.
2. Executar `/executar-tarefa` para cada tarefa pendente, em ordem de dependência, sem pedir confirmação entre tarefas.
3. Parar se alguma tarefa for escalada: explicar a pergunta e dizer como retomar (`/executar-tarefa <id>` ou `/executar-fase N` de novo).
4. Ao fim: rodar todos os comandos do `.project/QA.md` no branch base, conferir cada critério de sucesso da fase no ROADMAP.md, marcar a fase como `concluida`, escrever um resumo curto da fase e perguntar ao usuário se deve fazer push e abrir o PR/MR (ações externas — sempre com OK do usuário).
