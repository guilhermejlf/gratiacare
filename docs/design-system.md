# GratiaCare — Design System v1.1

Identidade visual oficial da plataforma.
*Onde a tecnologia encontra o cuidado.*

## 1. Diretriz principal — Padronização global

O GratiaCare deverá possuir uma identidade visual única, consistente e compartilhada por todas as páginas, módulos e funcionalidades da plataforma.

**REGRA OBRIGATÓRIA: TODAS AS PÁGINAS DO SISTEMA DEVEM SEGUIR O MESMO DESIGN SYSTEM.**

Isso significa que:

- Todas as páginas devem utilizar a mesma paleta de cores.
- Todas devem utilizar as mesmas famílias tipográficas e regras de hierarquia textual.
- Botões, campos, tabelas, cards, modais, menus e demais componentes devem seguir os mesmos padrões.
- Cabeçalhos, navegação, espaçamentos, bordas, sombras e arredondamentos devem manter consistência.
- Ícones devem seguir a mesma biblioteca e linguagem visual.
- Mensagens de sucesso, erro, alerta e confirmação devem possuir apresentação padronizada.
- A responsividade deve seguir regras comuns.
- Nenhum módulo poderá criar componentes visuais paralelos quando já existir um componente equivalente no Design System.

Novos componentes deverão ser incorporados ao Design System antes de serem utilizados nos módulos.

As diferenças entre módulos devem ocorrer somente quando houver necessidade funcional, nunca pela criação de identidades visuais independentes.

## 2. Identidade tipográfica

O sistema utilizará exclusivamente duas famílias tipográficas:

**Manrope**
- Utilização: títulos principais, títulos de páginas, cabeçalhos de seções e elementos de destaque.
- Característica: moderna, sofisticada e tecnológica.

**Inter**
- Utilização: textos, formulários, tabelas, menus, botões, indicadores, mensagens e informações gerais.
- Característica: legibilidade, clareza e funcionalidade.

Pesos permitidos:
- Regular: 400
- Medium: 500
- Semibold: 600
- Bold: 700

Hierarquia recomendada:
- Título principal: Manrope Bold, 28–32 px.
- Título de seção: Manrope Semibold, 20–24 px.
- Título de componente: Manrope Semibold, 16–18 px.
- Texto geral: Inter Regular, 14–16 px.
- Labels e informações auxiliares: Inter Medium ou Regular, 12–14 px.

Não deverão ser introduzidas outras famílias tipográficas nos módulos.

## 3. Paleta oficial de cores

### Cores principais

| Cor | Token | Hex |
|---|---|---|
| Azul institucional | `--gc-azul-institucional` | `#10264B` |
| Teal principal | `--gc-teal-principal` | `#008C9A` |
| Teal claro | `--gc-teal-claro` | `#43C3D1` |
| Azul secundário | `--gc-azul-secundario` | `#24466D` |

### Cores neutras

| Cor | Token | Hex |
|---|---|---|
| Fundo geral | `--gc-fundo` | `#F3F7FA` |
| Superfície (cards) | `--gc-superficie` | `#FFFFFF` |
| Bordas (divisões) | `--gc-borda` | `#DCE5ED` |
| Texto principal | `--gc-texto-principal` | `#24364B` |
| Texto secundário | `--gc-texto-secundario` | `#64748B` |
| Elementos desabilitados | `--gc-desabilitado` | `#A8B4C2` |

### Cores de estado

| Cor | Token | Hex |
|---|---|---|
| Sucesso | `--gc-sucesso` | `#16A36A` |
| Atenção | `--gc-atencao` | `#E9A23B` |
| Erro | `--gc-erro` | `#D94B4B` |
| Informação | `--gc-informacao` | `#2785C7` |

As cores deverão ser utilizadas por meio de tokens centralizados, evitando valores definidos individualmente nos componentes.

## 4. Espaçamento e dimensões

Escala baseada em múltiplos de 4 px:

| Token | Valor |
|---|---|
| XS | 4 px |
| SM | 8 px |
| MD | 12 px |
| LG | 16 px |
| XL | 24 px |
| 2XL | 32 px |
| 3XL | 48 px |
| 4XL | 64 px |

### Arredondamentos

- Campos e botões: 8 px.
- Cards: 12 px.
- Modais: 16 px.
- Elementos circulares: 50%.

## 5. Componentes compartilhados

Todos os módulos deverão reutilizar os componentes padronizados:

- Botões primários, secundários, discretos e destrutivos.
- Campos de texto, seleção, data e hora.
- Checkboxes, radio buttons e switches.
- Cards e indicadores.
- Tabelas e paginação.
- Badges de situação.
- Modais e diálogos.
- Menus e navegação.
- Alertas e notificações.
- Estados de carregamento e telas vazias.

## 6. Estrutura padrão das páginas

Todas as páginas internas deverão respeitar uma estrutura administrativa comum:

1. Menu lateral com navegação dos módulos.
2. Cabeçalho com identificação da organização, unidade e usuário.
3. Área principal de conteúdo.
4. Título e descrição da página.
5. Área de ações principais.
6. Filtros, quando necessários.
7. Conteúdo principal: formulários, tabelas, indicadores ou informações.
8. Paginação e controles complementares, quando aplicáveis.

A disposição poderá se adaptar ao dispositivo, preservando a identidade visual.

## 7. Biblioteca de ícones

Biblioteca oficial: **Lucide Icons**.

- Estilo outline.
- Traços consistentes.
- Tamanho padrão: 20 px.
- Ações: 16 px.
- Destaques: 24 px.

Não misturar bibliotecas ou estilos de ícones.

## 8. Responsividade

- Desktop: menu lateral expandido.
- Notebook: menu adaptável ao espaço disponível.
- Tablet: navegação recolhível.
- Celular: navegação adaptada e formulários organizados em coluna.

## 9. Acessibilidade e usabilidade

- Contraste adequado.
- Rótulos claros nos campos.
- Mensagens objetivas.
- Navegação por teclado.
- Áreas de interação confortáveis.
- Estados identificados por texto e não somente por cor.
- Confirmação para operações irreversíveis.
- Preservação dos dados digitados em caso de erros de validação.

## 10. Diretrizes técnicas

Tecnologias: Vue 3, PrimeVue e Pinia.

O Design System deverá ser implementado como uma camada centralizada e compartilhada.

Estrutura sugerida:

```
src/
├── assets/
│   ├── fonts/
│   └── images/
├── styles/
│   ├── tokens.css
│   ├── typography.css
│   ├── global.css
│   └── primevue-theme.css
├── components/
│   ├── base/
│   ├── forms/
│   ├── feedback/
│   ├── data-display/
│   └── navigation/
├── layouts/
└── modules/
```

Os tokens, componentes e estilos globais deverão ser compartilhados por toda a aplicação.

## 11. Governança do Design System

Qualquer nova funcionalidade ou módulo deverá obrigatoriamente utilizar o padrão visual existente.

Antes de criar um novo componente, deverá ser verificado se já existe um componente compartilhado que atenda à necessidade.

Alterações nos padrões globais deverão ser realizadas centralizadamente, permitindo que todos os módulos recebam a atualização.

Nenhum módulo poderá alterar isoladamente cores, tipografia, dimensões, estilos de componentes ou estrutura de navegação.

**Objetivo final:** garantir que o usuário reconheça o GratiaCare em qualquer tela, independentemente do módulo utilizado, mantendo uma experiência visual uniforme, profissional, intuitiva e consistente.

---

*GratiaCare — Onde a tecnologia encontra o cuidado.*

Referência visual: ver `docs/design-system-v1.1.jpg`.
