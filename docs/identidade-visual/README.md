# GratiaCare — Pacote de Identidade Visual

Versão: 1.1  
Slogan: Onde a tecnologia encontra o cuidado.

## Conteúdo

- `logos/svg/`: assinaturas horizontal e empilhada, em cores, branco, azul-marinho e monocromático.
- `icons/svg/`: símbolo isolado, ícone de aplicativo e favicon.
- `logos/png/` e `icons/png/`: exportações raster, quando disponíveis.
- `design-tokens/tokens.css`: cores, tipografia, espaçamento e arredondamentos em variáveis CSS.
- `design-tokens/typography.css`: regras básicas de aplicação tipográfica.
- `documentacao/`: orientações de uso.

## Paleta oficial

| Token | Cor | HEX |
|---|---|---|
| Azul institucional | Navy | #10264B |
| Teal principal | Teal | #008C9A |
| Teal claro | Cyan | #43C3D1 |
| Teal suave | Light teal | #E6F7F9 |
| Azul secundário | Blue | #24466D |
| Fundo geral | Background | #F3F7FA |
| Superfície | White | #FFFFFF |
| Borda | Border | #DCE5ED |
| Texto principal | Text | #24364B |
| Texto secundário | Muted | #64748B |
| Sucesso | Success | #16A36A |
| Atenção | Warning | #E9A23B |
| Erro | Danger | #D94B4B |
| Informação | Info | #2785C7 |

## Tipografia

- Manrope: títulos, cabeçalhos e destaques.
- Inter: textos, formulários, tabelas, botões e interface.

Carregue as famílias Manrope e Inter no projeto (por exemplo, via Google Fonts ou arquivos de fonte licenciados) e use os nomes definidos nos tokens CSS.

## Regra global obrigatória

**Todas as páginas, módulos e funcionalidades do GratiaCare devem seguir o mesmo Design System.**

Não criar paletas, tipografias, estilos de botões, campos, cards, tabelas, menus ou padrões de navegação independentes por módulo. Reutilizar componentes compartilhados e os tokens centralizados. Diferenças devem ocorrer apenas quando exigidas pela função da tela, sem quebrar a identidade visual.

## Observação importante sobre os arquivos de logo

Os SVGs deste pacote são artes vetoriais editáveis, reconstruídas a partir da direção visual aprovada na conversa. São adequadas para prototipação e implementação inicial. Antes de uso comercial definitivo, recomenda-se revisão por designer para refinamento óptico, kerning, proporções e validação de marca.
