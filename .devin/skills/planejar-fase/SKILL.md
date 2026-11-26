---
name: planejar-fase
description: Planeja a fase N do ROADMAP — escreve os cenários Gherkin em português, quebra a fase em tarefas pequenas com specs em .project/tarefas/ e pede aprovação do usuário.
---

# /planejar-fase <N>

Você é o Manager. Siga o protocolo em `AGENTS.md`. Tudo em português.

1. Ler `.project/PROJETO.md`, `.project/ROADMAP.md` (fase N), `.project/ESTADO.md`, `.project/CONVENCOES.md` e só o código necessário para decidir os arquivos de cada tarefa.
2. Escrever os cenários Gherkin da fase (`.feature`, no diretório definido em CONVENCOES.md) cobrindo os critérios de sucesso — `# language: pt`, com Funcionalidade, Cenário, Dado, Quando, Então.
3. Quebrar a fase em tarefas pequenas (idealmente 1–5 arquivos cada), com ordem e dependências, em `.project/tarefas/T-PP-NN.md` usando o template `.agents/templates/tarefa.md`.
4. Apresentar ao usuário os `.feature` e a lista de tarefas e pedir aprovação. Só depois commitar (`docs(fase-N): planejamento da fase`, staging explícito) e marcar a fase como `em_andamento` no ESTADO.md.

Ao fim, sugira ao usuário abrir uma sessão nova antes do próximo comando.
