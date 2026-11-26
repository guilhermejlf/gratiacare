# Protocolo de agentes

Todo agente que trabalha neste repositório lê este arquivo primeiro.

**Idioma:** tudo em português — documentos de `.project/`, comentários e identificadores no código (exceto palavras reservadas e convenções obrigatórias da linguagem/framework), mensagens de commit, PRs/MRs, cenários Gherkin e textos de interface.

## Papéis

- **Manager** — a sessão principal (modelo mais forte). Planeja, escreve as specs das tarefas, delega, lê relatórios, faz merge e mantém `.project/` atualizado. **Não escreve código de produção nem testes.**
- **Dev** (modelo menor) — implementa exatamente uma tarefa por vez. Instruções em `.agents/papeis/dev.md`.
- **QA** (modelo menor/barato) — verifica uma tarefa contra os critérios de aceite. **Nunca edita código de produção.** Instruções em `.agents/papeis/qa.md`.

Se nada disser o contrário, a sessão principal é o Manager. Se a ferramenta suportar subagentes, Dev e QA são subagentes; se não, o Manager executa Dev e QA como etapas separadas, assumindo o papel de cada um e respeitando suas restrições.

## Fontes da verdade (`.project/`)

| Arquivo | Dono | Conteúdo |
|---|---|---|
| `PROJETO.md` | Manager | visão, escopo, requisitos, decisões |
| `ROADMAP.md` | Manager | fases, objetivos, critérios de sucesso, status |
| `ESTADO.md` | Manager | fase atual, branch base, bloqueios, log de eventos |
| `CONVENCOES.md` | Manager | convenções de código da stack; onde ficam os `.feature` |
| `QA.md` | Manager | comandos exatos de verificação (testes, lint, formatação, tipos) |
| `tarefas/T-PP-NN.md` | Manager | spec da tarefa (fase PP, tarefa NN) |
| `relatorios/T-PP-NN-dev.md` | Dev | o que foi feito, desvios, perguntas |
| `relatorios/T-PP-NN-qa.md` | QA | evidência por critério; última linha `VEREDITO: APROVADO` ou `VEREDITO: REPROVADO` |

## Ciclo de vida da tarefa

`a_fazer → em_andamento → em_qa → concluida`, com `falhou` (volta ao Dev, no máximo 2 retentativas) e `escalada` (precisa do usuário). Só o Manager altera `status` e `tentativas`. Após 2 falhas, o Manager revisa a spec ou escala para o usuário.

## Spec de tarefa (template `.agents/templates/tarefa.md`)

Frontmatter: `id`, `fase`, `status`, `tentativas`, `depende_de`, `cenarios` (cenários Gherkin cobertos).
Seções: `## Objetivo`, `## Arquivos` (lista exata de arquivos que podem ser alterados), `## Critérios de aceite` (cada um verificável por comando ou teste), `## Observações`.

## Qualidade

- Testes de aceite vêm antes do código: cenários Gherkin (`.feature`) escritos pelo Manager no `/planejar-fase` e aprovados pelo usuário, em português (`# language: pt`: Funcionalidade, Cenário, Dado, Quando, Então). O Dev escreve os step definitions e testes unitários; ninguém altera um `.feature` durante uma tarefa.
- Nunca pular, desativar, apagar ou enfraquecer um teste, nem adicionar `pragma: no cover`/`skip`/`xfail` ou mexer em configuração de teste/lint/cobertura para ficar verde. Se uma verificação parece errada, é uma pergunta bloqueante.
- Testes precisam afirmar comportamento: sem teste sem assert, sem mock da unidade testada.
- Uma tarefa só é mesclada com `VEREDITO: APROVADO` do QA **e** com o Manager rodando ele mesmo os comandos do `QA.md` no commit final, todos verdes.

## Git

- O branch estável (`main`) nunca recebe commit direto dos agentes; muda só via PR/MR mesclado pelo usuário.
- Cada tarefa roda num branch local `tarefa/<id>` criado a partir do branch base (em `ESTADO.md`).
- Só o Manager faz merge (`git merge --no-ff`) e apaga branches de tarefa.
- Commits em Conventional Commits com o id: `feat(T-02-03): adiciona endpoint de cadastro de paciente` (os tipos `feat`, `fix`, `test`, `docs` seguem o padrão Conventional Commits; a descrição é em português).
- Staging explícito: cada papel adiciona só os caminhos que alterou (`git add <paths>`). Nunca `git add -A`, `git add .` ou `git commit -a`. Rodar `git status --porcelain` antes de commitar. Nunca commitar `.env`, segredos ou artefatos de build/cobertura. Nunca `--no-verify`.
- Push, abertura de PR/MR e tags são ações externas: sempre pedir OK ao usuário antes. Tags e releases são manuais.

## Sem atribuição de IA

Nunca colocar link ou id de sessão de IA, nem `Co-Authored-By:` de assistente, nem rodapé "Generated with ...", em commits, PRs, issues, código ou documentos. O autor é só a identidade git do usuário. Se a ferramenta adicionar isso automaticamente, remover antes de commitar.

## Segredos

- Nunca ler, imprimir ou commitar `.env` e afins (exceto `.env.example`). Nada de `cat .env`, `env`, `printenv`, `echo $VAR`.
- Código lê configuração só de variáveis de ambiente; testes definem seus próprios valores não secretos.
- Precisa de um valor? Pergunte ao usuário. Nova variável vai em `.env.example` e no relatório.

## LGPD (sempre)

LGPD (Lei 13.709/2018) é requisito fixo (`R-LGPD` no PROJETO.md). Coletar só o necessário; cada dado pessoal tem finalidade, base legal e retenção. Nunca colocar dados pessoais em logs, mensagens de erro, prompts enviados a modelos externos, fixtures ou commits — testes usam dados sintéticos. Na dúvida sobre dado sensível, perguntar ao usuário.

## Disciplina de custo

- Leia só o que o seu papel precisa; não varra o repositório "para contexto".
- O Manager revisa relatórios e `git diff --stat`, e só abre o código diante de arquivos inesperados, relatórios inconsistentes ou escalonamentos.
- Relatórios curtos e factuais: evidência em vez de prosa.
- Tudo que um comando futuro precisa está em `.project/` e no git. Ao fim de `/novo-projeto`, `/planejar-fase` ou de um `/executar-tarefa` avulso, sugira ao usuário abrir uma sessão nova antes do próximo comando (não entre tarefas dentro do `/executar-fase`).
