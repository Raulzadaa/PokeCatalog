# PokeCatalog — Style Reference
> pokédex noturna com acabamento de pokébola

**Tema:** misto — telas de autenticação escuras (midnight) + aplicação em superfícies claras com sidebar escura

Valores estimados a partir dos PDFs de design (desktop + mobile); papéis e recomendações são interpretados. Os exemplos de HTML/Tailwind são reconstruções, não componentes originais. Tokens prontos para uso em `app.css`.

O PokeCatalog é um catálogo de Pokémon desenhado como uma ferramenta de jornada: telas de login em azul-meia-noite com uma silhueta de treinador e Pikachu iluminada por um contorno vermelho, e um app interno limpo, de fundo azul-acinzentado claro (#f1f4f9), com sidebar azul-marinho escura. Um único vermelho de pokébola (#d9172f) concentra toda a ação — botões primários, item ativo do menu, seleção de jogo, filtros ativos — enquanto o resto do sistema fica em navy, branco e cinzas azulados. Os cards são brancos com raio generoso (16px) e borda hairline em vez de sombra; as únicas sombras de verdade são o "brilho" vermelho sob botões primários e o item ativo da navegação. Os sprites dos Pokémon são o conteúdo visual: o resto da interface se mantém quieto para que eles apareçam.

## Tokens — Cores

| Nome | Valor | Token | Papel |
|------|-------|-------|-------|
| Midnight | `#0d1430` | `--color-midnight` | Fundo do painel esquerdo do login e da splash |
| Navy | `#101a37` | `--color-navy` | Sidebar desktop, header mobile |
| Dusk | `#18213f` | `--color-dusk` | Topo do gradiente do painel do formulário de auth |
| Cloud | `#f1f4f9` | `--color-cloud` | Fundo da área de conteúdo do app |
| Line | `#e3e8f0` | `--color-line` | Bordas de cards, pills, divisores de lista |
| Chip BG | `#e9edf5` | `--color-chip-bg` | Círculo "+" de slot vazio, fundos neutros |
| Paper | `#ffffff` | `--color-paper` | Cards, inputs, botão branco, texto sobre escuro |
| Ink | `#111a33` | `--color-ink` | Títulos e texto forte sobre fundo claro |
| Steel | `#6b7490` | `--color-steel` | Texto secundário sobre fundo claro (Nº, nível, região) |
| Haze | `#a8b0c8` | `--color-haze` | Texto secundário sobre fundo escuro (subtítulos de auth) |
| Frost | `#c9d0e0` | `--color-frost` | Itens de navegação inativos na sidebar |
| Placeholder | `#8a93a8` | `--color-placeholder` | Placeholder de inputs |
| Poke Red | `#d9172f` | `--color-poke-red` | Ação primária, item ativo, borda de seleção, filtro ativo |
| Poke Red Deep | `#c4122a` | `--color-poke-red-deep` | Início do gradiente do botão primário |
| Poke Red Light | `#e5334a` | `--color-poke-red-light` | Links, fim do gradiente, "Catalog" no logo |
| Success | `#2f9e4a` | `--color-success` | Badge "Catálogo ativo" (mobile) |

### Cores de tipo (extraídas do PNG de ícones de tipo)

| Tipo (slug da PokeAPI) | Valor | Token | Texto do chip |
|------------------------|-------|-------|---------------|
| bug | `#90c12c` | `--color-type-bug` | Ink |
| grass | `#63bb5b` | `--color-type-grass` | Ink |
| fairy | `#ee90e6` | `--color-type-fairy` | Ink |
| normal | `#9099a1` | `--color-type-normal` | Ink |
| dragon | `#0a6dc4` | `--color-type-dragon` | Branco |
| psychic | `#f97176` | `--color-type-psychic` | Ink |
| ghost | `#5269ac` | `--color-type-ghost` | Branco |
| ground | `#d97746` | `--color-type-ground` | Ink |
| steel | `#5a8ea1` | `--color-type-steel` | Ink |
| fire | `#ff9d55` | `--color-type-fire` | Ink |
| flying | `#89aae3` | `--color-type-flying` | Ink |
| ice | `#73cec0` | `--color-type-ice` | Ink |
| electric | `#f3d23b` | `--color-type-electric` | Ink |
| rock | `#c5b78c` | `--color-type-rock` | Ink |
| dark | `#5a5465` | `--color-type-dark` | Branco |
| water | `#4d90d5` | `--color-type-water` | Ink |
| fighting | `#ce416b` | `--color-type-fighting` | Branco |
| poison | `#b567ce` | `--color-type-poison` | Ink |

O texto do chip é escuro (Ink) por padrão, porque a maioria dessas cores é clara demais para texto branco (contraste abaixo de 3:1 em bug, grass, fairy, fire, ice, electric, rock). Branco só em dragon, ghost, dark e fighting. As cores de tipo não são cores de ação: nunca use uma delas em botão ou link.

## Tokens — Tipografia

### Lato — Typeface principal de toda a interface · `--font-sans`
- **Fallback:** ui-sans-serif, system-ui, "Segoe UI", Roboto, sans-serif
- **Pesos:** 400 (corpo), 700 (títulos, botões, nomes), 900 (logo, opcional)
- **Tamanhos:** 13, 14, 16, 18, 22, 28, 32
- **Line height:** 1.2 em títulos, 1.5 em corpo
- **Letter spacing:** padrão (sem tracking negativo)
- **Papel:** nav, títulos, formulários, botões, cards, chips

> O mockup mobile usa uma sans humanista ligeiramente diferente da desktop. Recomendação: usar Lato nos dois para manter consistência.

### Escala tipográfica

| Papel | Peso | Tamanho | Line Height | Token |
|-------|------|---------|-------------|-------|
| caption | 400 | 13px | 1.3 | `--text-caption` |
| body-sm | 400/700 | 14px | 1.5 | `--text-body-sm` |
| body | 400 | 16px | 1.5 | `--text-body` |
| body-lg | 700 | 18px | 1.5 | `--text-body-lg` |
| subheading | 700 | 22px | 1.3 | `--text-subheading` |
| heading-sm | 700 | 28px | 1.2 | `--text-heading-sm` |
| heading | 700 | 32px | 1.2 | `--text-heading` |

Onde cada uma aparece: `heading` → "Escolha seu jogo", "Entrar", "Venusaur"; `subheading` → nome do jogo nos cards de seleção; `body-lg` → títulos de seção ("Onde encontrar"); `body` → inputs, botões; `body-sm` → chips, filtros, níveis; `caption` → "Nº 001", contadores.

## Tokens — Espaçamento e Formas

**Unidade base:** 4px · **Densidade:** confortável (cards arejados, alvos de toque de 48–56px)

### Escala de espaçamento
4, 8, 12, 16, 20, 24, 32, 40, 48 (múltiplos de 4px — use os utilitários padrão do Tailwind: `p-6`, `gap-6`, etc.)

### Raios de borda

| Elemento | Valor | Token |
|----------|-------|-------|
| chips, pills de filtro | 9999px | `--radius-chip` |
| botões | 10px | `--radius-button` |
| inputs | 12px | `--radius-input` |
| item de nav | 12px | `--radius-nav` |
| cards | 16px | `--radius-card` |
| topo do conteúdo no mobile | 24px | `--radius-sheet` |

### Sombras

| Nome | Valor | Token |
|------|-------|-------|
| card | `0 1px 2px rgb(17 26 51 / 0.04)` | `--shadow-card` |
| glow-red | `0 8px 20px rgb(217 23 47 / 0.35)` | `--shadow-glow-red` |
| glow-red-sm | `0 4px 12px rgb(217 23 47 / 0.3)` | `--shadow-glow-red-sm` |

### Gradientes
- **Primário:** `linear-gradient(90deg, #c4122a, #e5334a)` — apenas em botões primários e item ativo da sidebar
- **Painel de auth:** `linear-gradient(135deg, #18213f, #0d1430)`

### Layout
- **Sidebar desktop:** 280px, fixa à esquerda
- **Padding do conteúdo:** 32–40px
- **Gap entre cards:** 24px
- **Padding de card:** 24px
- **Altura de input e botão primário:** 56px (desktop), 48px (mobile)

## Componentes

### Botão Primário (Poke Red)
**Papel:** ação principal da tela — um por contexto ("Entrar", "Criar conta", "Salvar Time", "Adicionar ao time", "Próximos", "Novo Catálogo")

Fundo em gradiente primário, texto branco Lato 16px / 700, radius 10px, altura 56px, `shadow-glow-red`. Ícone de seta (→) ou de ação à direita/esquerda do rótulo, gap 8px. Pode ocupar largura total (formulários, "Adicionar ao time", "Salvar Time") ou ser compacto (padding 12px 24px).

### Botão Branco / Secundário
**Papel:** ação alternativa ("Entrar com o Google", "Criar conta" na splash, "Ver catálogo", "Anterior", "Favoritar")

Fundo #ffffff, texto Ink Lato 14–16px / 700, radius 10px, borda 1px Line em superfícies claras (sem borda sobre fundo escuro). Ícone à esquerda quando existir (Google, coração, seta).

### Botão Outline (sobre fundo escuro)
**Papel:** aba inativa do seletor Entrar / Criar conta no mobile

Transparente, borda 1px rgba(255,255,255,0.4), texto branco 700, radius 10px. A aba ativa usa o Botão Primário.

### Link de Ação
**Papel:** "Esqueci minha senha", "Criar conta", "Entrar" em frases de rodapé

Texto Poke Red Light, Lato 700, sem sublinhado em repouso; sublinhado no hover.

### Input de Texto
**Papel:** campos de formulário (e-mail, senha, nome de usuário)

Fundo #ffffff, radius 12px, altura 56px, padding horizontal 16px, texto Ink 16px / 400, placeholder `#8a93a8`. Ícone de linha (usuário, envelope, cadeado) em Ink à esquerda; ícone de olho à direita nos campos de senha. Foco: outline 2px Poke Red Light. Sem borda visível em repouso (o contraste vem do fundo escuro do painel).

### Checkbox
**Papel:** "Lembrar de mim"

Caixa 18px, radius 4px, borda 1px Haze, fundo transparente sobre o painel escuro; rótulo Frost 14px.

### Sidebar (desktop)
**Papel:** navegação principal — Início, Catálogo, Time, Mais

Fundo Navy, 280px de largura. Logo no topo (pokébola + "Poke" branco + "Catalog" Poke Red Light). Itens com altura 56px, radius 12px, ícone de linha + rótulo 16px, texto Frost. **Item ativo:** gradiente primário, texto branco 700, `shadow-glow-red-sm`. "Mais" tem chevron à direita.

### Menu de Usuário
**Papel:** canto superior direito das telas internas

Avatar circular 40px em Navy com ícone de usuário branco + "Usuário" Ink 14px + chevron.

### Card de Jogo (seleção)
**Papel:** escolher FireRed / LeafGreen / Ruby / Sapphire

Fundo branco, radius 16px, borda 1px Line, padding 24px. Sprite à esquerda (~100px), à direita: nome do jogo (22px / 700 Ink), "Região de Kanto" e "Geração 3" em Steel 16px. **Selecionado:** borda 2px Poke Red + badge circular de 28px em Poke Red com check branco no canto superior direito.

### Card de Pokémon (grid do catálogo)
**Papel:** item do catálogo filtrado por jogo

Fundo branco, radius 16px, borda 1px Line, padding 20px. Sprite centralizado (~110px); abaixo: "Nº 001" Steel 14px, nome Ink 20px / 700, "Nv. 5–7" Steel 15px, Chip de Tipo. Desktop: 6 colunas; mobile: 3 colunas com sprites de artwork.

### Chip de Tipo
**Papel:** tipo do Pokémon, um chip por tipo (todos os 18 tipos)

Radius 9999px, altura 32px, padding 0 16px, Lato 14px / 700. Fundo na cor do tipo (tabela "Cores de tipo"); texto Ink na maioria, branco em dragon, ghost, dark e fighting. No HTML: `<span class="type-chip" data-type="fire">` com o slug em inglês que vem da PokeAPI.

### Pill de Filtro
**Papel:** filtrar o catálogo por tipo (Todos, Fogo, Planta, Água, Elétrico, Normal, ···)

Fundo branco, borda 1px Line, radius 9999px, altura 40px, padding 0 20px, Ink 14px / 700. **Ativo:** fundo Poke Red, texto branco, sem borda.

### Busca e Seletor de Jogo
**Papel:** barra superior do catálogo

Busca: fundo branco, radius 12px, borda 1px Line, ícone de lupa Steel à esquerda, placeholder "Buscar Pokémon…". Seletor: card branco com mini-sprite + nome do jogo + chevron.

### Cabeçalho de Detalhe do Pokémon
**Papel:** topo da página do Pokémon

Card branco radius 16px, padding 24px: sprite dentro de círculo de 136px tingido com o tom claro do tipo principal (ex.: verde claro para Planta), "Nº 003 · Kanto" Steel 14px, nome 32px / 700 Ink, chips de tipo, "Nível 22" Ink 700. Botão "Favoritar" (branco com coração) alinhado à direita.

### Card de Lista (Onde encontrar / Ataques disponíveis)
**Papel:** informação de obtenção e movepool

Card branco radius 16px, padding 24px, título 18px / 700. Linhas separadas por borda 1px Line, padding vertical 12px. "Onde encontrar": ícone de pin Poke Red + texto Ink 16px. "Ataques disponíveis": ícone de relógio Steel + "Nível 13" Steel + nome do ataque Ink 700.

### Slot de Time
**Papel:** posição do time (até 6)

Preenchido: card branco com sprite, nome 700, "Nv. 33" Steel e chips de tipo. Vazio: card branco com círculo `chip-bg` de 48px contendo "+" Ink e rótulo "Adicionar Pokémon" Steel 16px. Contador "4 de 6 Pokémon" em Steel no canto superior direito.

### Item de Catálogo (lista)
**Papel:** "Meus Catálogos"

Card branco largo, sprite à esquerda, nome 22px / 700, "Kanto · Geração 3" e "42 de 210 Pokémon" em Steel, botão branco "Ver catálogo" à direita + menu kebab (⋮). No mobile, o catálogo ativo recebe badge Success "Catálogo ativo" e há um card tracejado/neutro "Novo Catálogo".

### Tab Bar (mobile)
**Papel:** navegação principal no mobile — Início, Catálogo, Time, Mais

Fundo branco, borda superior 1px Line, 4 itens com ícone + rótulo 12px. Ativo: ícone e rótulo em Poke Red (ícone preenchido); inativo: Ink/Steel.

### Header (mobile)
**Papel:** topo das telas internas

Fundo Navy, botão voltar (chevron) à esquerda, logo ao centro-esquerda; coração à direita na tela de detalhe. O conteúdo claro começa com cantos superiores arredondados de 24px sobrepondo o header.

### Logo
**Papel:** identidade

Ícone de pokébola (círculo vermelho/branco) + "Poke" em branco (ou Ink sobre fundo claro) + "Catalog" em Poke Red Light, Lato 700–900.

## Do's e Don'ts

### Do
- Use Poke Red exclusivamente para ação e estado ativo/selecionado — o vermelho é o único acento de interface
- Use o gradiente primário (`#c4122a → #e5334a`) só em botões primários e no item ativo da sidebar
- Separe cards do fundo com borda 1px Line sobre Cloud, não com sombra
- Use radius 16px em cards, 12px em inputs, 10px em botões e 9999px em chips/pills — esse é todo o vocabulário de raios
- Mantenha Lato em 400 para corpo e 700 para títulos, botões, nomes e chips
- Dê aos alvos de toque 48–56px de altura (inputs, botões, itens de nav)
- Em telas de auth, use fundo escuro com a ilustração da silhueta (treinador + Pikachu com contorno vermelho) em baixa opacidade e o formulário sobre o painel Dusk → Midnight
- Mostre sempre apenas Pokémon/ataques/formas válidos para o jogo selecionado; indique o jogo ativo no cabeçalho do catálogo e do time

### Don't
- Não use outros acentos cromáticos para ações — as cores de tipo e o verde de sucesso existem só para tipos/estado
- Não use pesos acima de 700 fora do logo
- Não use sombras difusas ou coloridas em cards; o único brilho colorido é o glow vermelho dos botões primários e do item ativo
- Não use gradiente em fundos de card, texto ou chips
- Não use branco puro como fundo de página — o fundo do app é Cloud (`#f1f4f9`)
- Não use raio maior que 16px em cards (24px é exclusivo do topo do conteúdo mobile)
- Não coloque texto branco em chips de cor clara (bug, grass, fairy, fire, ice, electric, rock...) — use Ink
- Não misture duas famílias tipográficas

## Superfícies

| Nível | Nome | Valor | Uso |
|-------|------|-------|-----|
| 0 (escuro) | Midnight | `#0d1430` | Fundo de auth/splash |
| 1 (escuro) | Navy | `#101a37` | Sidebar, header mobile |
| 2 (escuro) | Dusk | `#18213f` | Painel do formulário (topo do gradiente) |
| 0 (claro) | Cloud | `#f1f4f9` | Fundo do app |
| 1 (claro) | Paper | `#ffffff` | Cards, inputs, tab bar |
| 2 (claro) | Chip BG | `#e9edf5` | Slots vazios, fundos neutros dentro de cards |

## Elevação

Em superfícies claras, a hierarquia vem de **borda 1px Line + fundo branco sobre Cloud**, com no máximo `shadow-card` (quase imperceptível). Em superfícies escuras, a hierarquia vem do degradê Dusk → Midnight e do contraste entre painéis. O único efeito de profundidade expressivo é o **glow vermelho** (`shadow-glow-red` / `shadow-glow-red-sm`) em botões primários e no item ativo da navegação — ele sinaliza "aqui é a ação".

## Imagery

- **Sprites de Pokémon** são o conteúdo principal: sprites pixelados/da geração do jogo no desktop; artwork oficial no mobile. Sempre centralizados em fundo branco, sem moldura extra.
- **Ilustração de auth:** silhueta de treinador e Pikachu em azul-noite com contorno vermelho (rim light), sobre montanhas/nuvens, com overlay escuro para manter o texto legível. Aparece em tela cheia na splash mobile e no painel esquerdo do login desktop.
- **Ícones:** line-art de traço fino em cor única (Ink/Steel; Poke Red para pins e estado ativo).
- **Logo:** pokébola + wordmark; sem fotografia ou ilustração decorativa adicional nas telas internas.

## Layout

**Desktop (≥ 768px):** login/cadastro em split 50/50 — painel esquerdo com logo, tagline "Seu catálogo de Pokémon para qualquer jornada." e ilustração; painel direito com o formulário centralizado (largura ~420px). App interno: sidebar fixa de 280px + área de conteúdo com topbar (título à esquerda, menu de usuário à direita). Grids: seleção de jogo em 2 colunas, catálogo em 6 colunas, time em 3 colunas, "Meus Catálogos" em lista de 1 coluna. Paginação no rodapé ("Mostrando 1–6 de 210" + botão "Próximos →").

**Mobile (< 768px):** splash com dois botões empilhados (Entrar vermelho, Criar conta branco); login/cadastro em tela única com seletor segmentado Entrar | Criar conta; telas internas com header Navy, conteúdo claro de cantos superiores arredondados e Tab Bar inferior. Grids: seleção de jogo em 2 colunas, catálogo em 3, time em 2.

## Guia para Agentes

**Referência rápida de cores:**
- texto (título): #111a33
- texto (secundário claro): #6b7490
- texto (sobre escuro): #ffffff / #a8b0c8
- fundo (app): #f1f4f9
- fundo (card): #ffffff
- fundo (sidebar): #101a37
- fundo (auth): #0d1430 → #18213f
- borda: #e3e8f0
- ação primária: #d9172f (gradiente #c4122a → #e5334a)

**Exemplos de prompts de componentes:**

1. **Tela de login (desktop):** Split 50/50. Esquerda: fundo #0d1430 com ilustração de silhueta em baixa opacidade, logo (pokébola + "Poke" branco + "Catalog" #e5334a) e tagline em #ffffff 20px. Direita: gradiente 135° #18213f → #0d1430; título "Entrar" Lato 32px / 700 branco, subtítulo #a8b0c8 16px; dois inputs brancos de 56px radius 12px com ícones; checkbox "Lembrar de mim" + link "Esqueci minha senha" em #e5334a; botão primário em gradiente vermelho com glow; separador "ou"; botão branco "Entrar com o Google"; rodapé "Não tem uma conta? Criar conta".

2. **Card de seleção de jogo:** fundo #ffffff, radius 16px, borda 1px #e3e8f0, padding 24px. Sprite à esquerda; título "Pokémon FireRed" 22px / 700 #111a33; "Região de Kanto" e "Geração 3" #6b7490 16px. Estado selecionado: borda 2px #d9172f e badge circular 28px #d9172f com check branco no canto superior direito.

3. **Grid de catálogo:** fundo #f1f4f9; busca branca + seletor de jogo na primeira linha; pills de filtro (ativo: fundo #d9172f, texto branco); título "Pokémon FireRed" 24px / 700 com contador "210 Pokémon" #6b7490 à direita; 6 cards brancos radius 16px com sprite, "Nº 001" #6b7490 14px, nome 20px / 700, "Nv. 5–7" e chip de tipo.

4. **Sidebar:** fundo #101a37, 280px; logo no topo; itens de 56px radius 12px, texto #c9d0e0 16px; item ativo com gradiente #c4122a → #e5334a, texto branco 700 e glow `0 4px 12px rgb(217 23 47 / 0.3)`.

5. **Chips de tipo:** flex com gap 8px; cada chip radius 9999px, altura 32px, padding 0 16px, Lato 14px / 700; fundo na cor do tipo (ex.: grass #63bb5b, fire #ff9d55, water #4d90d5, poison #b567ce, flying #89aae3, electric #f3d23b) com texto #111a33; texto branco apenas em dragon, ghost, dark e fighting. Renderize com `data-type` igual ao slug da PokeAPI.

## Quick Start

Arquivo completo: `pokecatalog-theme.css` (Tailwind v4, com `@theme`, gradientes e componentes base). Trecho principal:

```css
@import url("https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&display=swap");
@import "tailwindcss";

@theme {
  --color-midnight: #0d1430;
  --color-navy: #101a37;
  --color-dusk: #18213f;
  --color-cloud: #f1f4f9;
  --color-line: #e3e8f0;
  --color-paper: #ffffff;
  --color-ink: #111a33;
  --color-steel: #6b7490;
  --color-poke-red: #d9172f;
  --color-poke-red-deep: #c4122a;
  --color-poke-red-light: #e5334a;

  --font-sans: "Lato", ui-sans-serif, system-ui, sans-serif;

  --radius-card: 1rem;
  --radius-input: 0.75rem;
  --radius-button: 0.625rem;

  --shadow-glow-red: 0 8px 20px rgb(217 23 47 / 0.35);
}
```
