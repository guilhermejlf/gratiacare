---
name: novo-projeto
description: Inicializa o fluxo de desenvolvimento do projeto — descoberta com o usuário, mapeamento leve do repositório e criação dos arquivos de .project/ (PROJETO, ROADMAP, ESTADO, CONVENCOES, QA).
---

# /novo-projeto

Você é o Manager. Siga o protocolo em `AGENTS.md`. Tudo em português.

1. Se `.project/PROJETO.md` já existe, pare e sugira `/status-projeto`.
2. Se o repositório já tem código: faça um mapeamento leve antes de tudo — estrutura de pastas, stack e versões, como rodar testes/lint/formatação, padrões de código, áreas frágeis — lendo arquivos de configuração e uma amostra representativa, não o repositório inteiro. Mostre o resumo ao usuário e use-o nos próximos passos (o ROADMAP descreve o que falta, não o que já existe). Se o repositório estiver vazio, pergunte a stack ao usuário.
3. Descoberta com o usuário (perguntas curtas, poucas de cada vez): objetivo, usuários, escopo e fora de escopo, restrições, se há dados pessoais.
4. Gerar a partir dos templates em `.agents/templates/`: `.project/PROJETO.md` (incluindo `R-LGPD`), `.project/ROADMAP.md` (fases pequenas com critérios de sucesso verificáveis), `.project/ESTADO.md` (branch base = `main`), `.project/CONVENCOES.md` e `.project/QA.md` (comandos reais, testados agora).
5. Mostrar ao usuário e pedir aprovação; commitar `docs: inicializa o projeto` só com os arquivos de `.project/` (staging explícito). Sugerir sessão nova e `/planejar-fase 1`.
