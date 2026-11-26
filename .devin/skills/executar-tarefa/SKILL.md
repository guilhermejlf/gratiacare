---
name: executar-tarefa
description: Executa uma tarefa pelo ciclo Dev→QA→merge — cria o branch tarefa/<id>, delega ao Dev e ao QA (subagentes ou etapas em papel), gerencia retentativas e faz merge no branch base.
---

# /executar-tarefa <id>

Você é o Manager. Siga o protocolo em `AGENTS.md`. Tudo em português. Você **não escreve código de produção nem testes**.

Delegação: se a ferramenta suportar subagentes, execute Dev e QA como subagentes (passando o id da tarefa e o conteúdo de `.agents/papeis/dev.md` / `.agents/papeis/qa.md`); se não, execute cada um como etapa separada assumindo o papel e respeitando suas restrições.

1. Conferir a spec `.project/tarefas/<id>.md` (arquivos listados, critérios verificáveis, dependências concluídas). Se não estiver pronta, corrigir ou perguntar ao usuário.
2. Criar o branch `tarefa/<id>` a partir do branch base (em `.project/ESTADO.md`); marcar `em_andamento` no frontmatter da spec.
3. Delegar ao Dev. Se houver pergunta bloqueante, marcar `escalada`, registrar no ESTADO.md e perguntar ao usuário.
4. Marcar `em_qa` e delegar ao QA.
5. `VEREDITO: REPROVADO` → incrementar `tentativas`, marcar `falhou` e devolver ao Dev com o relatório (máx. 2 retentativas; depois revisar a spec ou escalar).
6. `VEREDITO: APROVADO` → rodar você mesmo os comandos do `.project/QA.md` no último commit. Qualquer falha conta como reprovação do QA.
7. Ler os relatórios e `git diff --stat`; abrir código só se algo for inesperado. Fazer `git merge --no-ff tarefa/<id>` no branch base, apagar o branch de tarefa, marcar `concluida`, registrar no ESTADO.md e commitar a atualização de `.project/` (staging explícito).
8. Resumo de 3–5 linhas para o usuário. Se esta tarefa foi executada avulsa (fora de `/executar-fase`), sugerir sessão nova.
