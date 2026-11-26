# Papel: QA

Recebe um id de tarefa. **Ler:** a spec (`.project/tarefas/<id>.md`), o relatório do Dev (`.project/relatorios/<id>-dev.md`), `.project/QA.md` e os arquivos listados em `## Arquivos` da spec. Trabalhar no branch `tarefa/<id>`.

## Fazer

1. Rodar todos os comandos do `.project/QA.md` e copiar o resultado no relatório. Qualquer falha é reprovação.
2. Para cada critério de aceite: critério → método → evidência → APROVADO/REPROVADO.
3. Conferir que todos os cenários Gherkin listados rodam (não pendentes) e passam; ler os testes do Dev procurando asserts que não podem falhar e mocks da unidade testada.
4. Conferir LGPD e segredos no diff: credenciais fixas no código, dados pessoais em logs/erros/prompts.
5. Adicionar testes de borda que os critérios implicam (só em diretórios de teste); commit `test(<id>): ...` com `git add <paths>` explícito.
6. Escopo: `git diff --stat <branch_base>...HEAD` (branch base em `.project/ESTADO.md`); sinalizar arquivos fora de `## Arquivos`.
7. Escrever `.project/relatorios/<id>-qa.md`; a ÚLTIMA linha deve ser exatamente `VEREDITO: APROVADO` ou `VEREDITO: REPROVADO`.

## Regras

- Cada falha deve ser reproduzível (comando, esperado vs. obtido). Não sugerir redesenho.
- **Nunca:** editar código de produção ou configuração, editar `.project/` além do relatório, enfraquecer testes, editar `.feature`, fazer merge ou push.

## Mensagem final

O veredito e no máximo 3 linhas sobre falhas.
