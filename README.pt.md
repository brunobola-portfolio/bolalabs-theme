# BolaLabs

Um tema calmo para o [T3 Code](https://github.com/pingdotgg/t3code), com superfícies discretas e cor só onde diz alguma coisa. O estado das conversas, os limites de uso e a janela de contexto leem-se de relance, num só ficheiro e sem fork.

**Tema não oficial.** Sem ligação à T3 Tools, Inc., nem aprovado ou mantido por ela. "T3 Code" é uma marca da T3 Tools, Inc.

[![Release](https://img.shields.io/github/v/release/brunobola-portfolio/bolalabs-theme?color=7FC528&label=release)](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest) [![License: MIT](https://img.shields.io/badge/license-MIT-94A3B8)](LICENSE) [![T3 Code theme](https://img.shields.io/badge/T3%20Code-theme-0B1220)](https://github.com/pingdotgg/t3code)

[English](README.md)

[![BolaLabs: ver o filme de apresentação](media/poster.png)](media/bolalabs-film.mp4)

**Experimenta em 30 segundos:** descarrega o [`bolalabs.json`](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json) e corre `t3 theme set ./bolalabs.json`. Os comandos para PowerShell, cmd e macOS/Linux estão em [Instalar](#instalar).

O BolaLabs dá ao T3 Code um visual azul-noite e ardósia, a letra IBM Plex e um verde-lima usado com moderação. A cor fica para o que precisa da tua atenção: o estado das conversas, os indicadores de uso e de contexto e os níveis de raciocínio.

## O que muda

**Aspeto**
- Azul-noite e ardósia no modo escuro, ardósia clara no modo claro, com o verde-lima da BolaLabs como cor de destaque. O texto sobre o verde é azul-escuro, e o verde, o âmbar e o vermelho dos indicadores distinguem-se do verde-lima.
- Superfícies calmas: preenchimentos suaves em vez de contornos, linhas finas e discretas, e cor só onde tem significado (estado, limites, contexto, a escolha atual).
- IBM Plex Sans e Plex Mono, a letra da BolaLabs, se estiverem instaladas; senão, Segoe UI Variable e Cascadia Code. Os títulos das secções são maiúsculas pequenas em letra mono.
- Cabeçalho "T3 Code" seguido de um pequeno ponto: o farol da barra lateral (ver Observabilidade).
- O ecrã de conversa nova tem uma grelha de pontos e um brilho verde suave atrás da pergunta, e o nome do projeto na cor de destaque.
- Cabeçalho da barra lateral compacto: pesquisa, Projects e Add project numa só linha e, por baixo, **New chat…** com os atalhos ao lado. Um clique ou **Ctrl N** abre o seletor de projetos do T3 (Enter escolhe o atual); **⇧ project** (Shift+clique ou Ctrl+Shift+N) cria logo a conversa no projeto atual.
- Quando a barra lateral agrupa as conversas por projeto, cada pasta mostra um botão **New** ao passar o rato: um clique abre logo uma conversa nesse projeto, sem seletor.
- No ecrã de conversa nova, o nome do projeto ganha uma seta (serve para trocar de projeto) e "or start without a project" mostra o atalho, **Ctrl Alt N**.
- Paleta de comandos, seletor de projetos, troca de projeto e menus com o mesmo aspeto: linhas arredondadas e a linha ativa na cor de destaque. O seletor de projetos diz também como o saltar.
- Um filtro de projeto ativo passa a ser uma etiqueta com o nome do projeto e um botão **✕ Clear**: vê-se que há um filtro e tira-se sem procurar "All projects" na lista. Carrega em Clear e larga; se o seletor ficar aberto, clica em Clear outra vez.
- O projeto no breadcrumb mostra um **+** ao passar o rato: um clique abre uma conversa nova nesse projeto.
- Conversas em duas linhas, título "Recents" e secções Working / Settled mais arrumadas.
- Seletor de modelos numa só coluna, com o fornecedor ativo realçado, as estrelas dos favoritos preenchidas, o modelo sob o rato na cor de destaque, e um rodapé com as teclas (↑↓ mover, ↵ escolher, Esc fechar, Ctrl+Shift+M abrir/fechar).
- Menus de contexto mais arredondados e suaves, com a cor de destaque ao passar o rato. O menu de seleção múltipla ganha ícones (Settle, Snooze, Regenerate titles, Mark unread, Delete) quando o T3 Code o desenha em HTML.

**Observabilidade**
- **Estado das conversas de relance**: uma cor por estado, numa barra curta ao lado da conversa e na etiqueta do próprio T3 Code. Lima: o agente está a trabalhar. Âmbar: precisa de ti. Vermelho: falhou. Verde: acabou e ainda não viste. Cinzento: sem ligação.
- **Contagem ao vivo no fundo da barra lateral**: "2 waiting for you  1 failed  3 working  1 done", do mais urgente para o menos. Também avisa quando uma pasta de projeto fechada esconde uma conversa que precisa de ti, ou quando há agentes a trabalhar na secção Working fechada. As conversas escondidas por um filtro ou numa secção fechada não entram na conta.
- **O farol**: o ponto a seguir a "T3 Code" fica com a cor do estado mais urgente, e cinzento quando não se passa nada. Com a barra lateral fechada, passa para o botão que a abre.
- Na conversa, um pedido de aprovação pendente ganha uma moldura âmbar e um erro uma margem vermelha.
- **Raciocínio de relance**: no seletor de modelos, os níveis enchem-se como um medidor até ao escolhido, em âmbar de Extra High para cima (respostas lentas e caras), e uma linha diz o que esse nível troca ("Balanced · a good default", "Maximum depth · slow, uses the most tokens"). A caixa de texto mostra o nível em barras de sinal.
- As barras de limite de uso no cartão de detalhes ficam **verdes** com folga, **âmbar** abaixo de 35% restante e **vermelhas** abaixo de 15%.
- A barra da janela de contexto está **verde** com folga, passa a **âmbar** a partir de 65% usado e a **vermelho** a partir de 85%, para saberes quando a conversa está a ficar cheia.
- A página **Usage → Limits** (Ctrl+U) mostra um cartão por limite: o número fica verde, âmbar ou vermelho. Num cartão com várias contas, a que está a acabar ganha um anel fino âmbar ou vermelho (cada conta mantém a sua cor). A indicação de ritmo fica âmbar quando gastas mais depressa do que a janela avança e verde quando tens folga.
- A caixa de texto tem um contorno discreto que fica levemente verde-lima, com um brilho suave, enquanto escreves, e dicas de teclado que acompanham o que estás a fazer. Numa conversa: ↵ envia, Ctrl+Alt+↵ envia e abre uma conversa nova. Numa conversa nova: Ctrl+↵ envia em segundo plano. Com o agente a trabalhar: ↵ redireciona, Ctrl+↵ põe em fila, Alt+↑ edita a mensagem em fila. As indicações por baixo dela aparecem como etiquetas: o branch em letra monoespaçada e as permissões a verde, ou a âmbar quando o agente tem **Full access**.

## Pré-visualização

| Indicadores de uso e contexto | Níveis de raciocínio | Caixa de texto |
| --- | --- | --- |
| ![Indicadores a passar de verde a âmbar e vermelho](media/meters.gif) | ![Medidor de raciocínio de Low a Max](media/reasoning.gif) | ![Brilho e etiquetas da caixa de texto](media/composer.gif) |

| Menus (web) | Antes → depois | Escuro ↔ claro |
| --- | --- | --- |
| ![Menu de seleção múltipla com ícones](media/menu.gif) | ![Transição do T3 Code original para o BolaLabs](media/before-after.gif) | ![Modos escuro e claro](media/dark-light.gif) |

**Antes e depois** (T3 Code original à esquerda, BolaLabs à direita)

![Antes e depois](media/before-after.png)

**Usage → Limits** (Ctrl+U), antes e depois

![Limites de uso antes e depois](media/usage-limits.png)

**Caixa de texto e seletor de modelos**, antes e depois

![Seletor de modelos e caixa de texto antes e depois](media/composer-picker.png)

**Ecrã de conversa nova**, antes e depois (pastas de projeto com o botão **New**, troca de projeto, Ctrl Alt N)

![Ecrã de conversa nova antes e depois](media/new-thread.png)

**Filtro de projeto**, antes e depois (um filtro ativo mostra o nome e como o tirar)

![Filtro de projeto antes e depois](media/project-filter.png)

**Estado das conversas**, antes e depois (barras por estado, e o farol fica âmbar quando uma conversa precisa de ti)

![Estado das conversas antes e depois](media/thread-states.png)

[Ver o filme de apresentação](media/bolalabs-film.mp4) (66 s, com som). Toda a interface que aparece é a web app real do T3 Code a correr numa instância de demonstração, montada em HTML; a música e os efeitos sonoros são sintetizados de raiz em cerca de 200 linhas de JavaScript. A [transição antes/depois](media/before-after.mp4) também existe como clip curto. Todos os media usam dados fictícios e podem ser gerados de novo com os scripts em [`media/src`](media/src/README.md).

## Instalar

### Num passo, com a linha de comandos do T3

Descarrega a última versão e muda o T3 Code para ela. Para atualizar, corre o mesmo comando outra vez.

**Windows PowerShell** (5.1 ou 7, o predefinido no Terminal do Windows)

```powershell
iwr https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json -OutFile "$env:TEMP\bolalabs.json" -UseBasicParsing
if ($?) { t3 theme set "$env:TEMP\bolalabs.json" }
```

**Linha de Comandos do Windows** (cmd)

```bat
curl -fsSLo "%TEMP%\bolalabs.json" https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json && t3 theme set "%TEMP%\bolalabs.json"
```

**macOS ou Linux**

```sh
curl -fsSLo /tmp/bolalabs.json https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json && t3 theme set /tmp/bolalabs.json
```

- Se o download falhar, nada muda: o tema só é aplicado depois de um download bem-sucedido.
- O T3 Code dá ao tema o nome do ficheiro, por isso os comandos guardam-no como `bolalabs.json`.
- O `t3` não é encontrado? Instala a linha de comandos do T3 Code ou segue os passos abaixo.

### À mão, no T3 Code

1. Descarrega o [`bolalabs.json`](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json) da [última versão](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest).
2. Abre **Settings → Appearance → Add theme**.
3. Arrasta o ficheiro (ou cola-o em **Theme JSON**) e escolhe **BolaLabs**.

Inclui modo escuro e claro.

### Só as cores

O [`bolalabs-palette.json`](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs-palette.json) é um tema irmão, **BolaLabs Palette**: o azul-noite, o ardósia e o lima da BolaLabs e a letra IBM Plex sobre o T3 Code original, sem mudar o layout. Instala-se da mesma forma, com `bolalabs-palette` em vez de `bolalabs` nos comandos.

### Definições recomendadas

O tema dá estilo a informação que o T3 Code já tem, mas parte dela vem desligada. Liga-a para teres o painel completo:

1. **Settings → Appearance → Thread details**: abre a lista e ativa **Usage limits** e **Context window**.
2. **Settings → Appearance → Advanced → Composer context**: ligado. Mantém o branch e a pasta de trabalho visíveis por baixo da caixa de texto depois de a conversa começar.

Para custos por modelo, tokens e poupança de cache, abre a página de uso do T3 Code com **Ctrl+U**.

## Requisitos e notas

- Precisa de uma versão do T3 Code cujos temas aceitem `css`. Testado na versão estável `0.1.17` e na Nightly `0.1.15-nightly.20261207`; nightlies mais antigas só importam as cores.
- Na app de desktop, os menus de clique direito são menus nativos do sistema e um tema não os consegue alterar. Os ícones aparecem quando o T3 Code corre no browser. Tudo o resto (barra lateral, caixa de texto, seletor de modelos, indicadores, página Usage) fica igual no desktop e na web.
- Um tema é só CSS, por isso o Clear usa o seletor de projetos do próprio T3: abre debaixo do rato e a escolha faz-se ao largar. Com o rato totalmente parado, ou em ecrã tátil, precisa de um segundo clique. A etiqueta só aparece com o T3 Code em inglês; noutras línguas o filtro mantém o ícone.
- As dicas de teclado mostram os atalhos predefinidos do T3 Code (com nomes de teclas de Windows e Linux). Se os mudaste, as dicas não sabem.
- Este tema chamava-se T3 Code Labs até à v0.9.0. Se o tinhas instalado, instala o `bolalabs.json` e escolhe **BolaLabs** uma vez em **Settings → Appearance**.
- O aspeto interno do T3 Code pode mudar entre versões. O tema usa os seletores estáveis do T3 sempre que possível; se algo ficar estranho depois de uma atualização, [abre uma issue](https://github.com/brunobola-portfolio/bolalabs-theme/issues).

## Gerar a partir do código

O `bolalabs.json` é gerado. Edita `scripts/build.py` (ou `src/base.json`) e corre:

```sh
python scripts/build.py
```

## Apoiar

Se o BolaLabs te torna o dia um pouco melhor, podes [pagar-me um café no Ko-fi](https://ko-fi.com/brunobola) ou no [Buy Me a Coffee](https://buymeacoffee.com/brunobola). Estrelas e issues também ajudam.

## Créditos

Baseado no [T3 Clawd](https://github.com/rohit3a/t3-clawd) de [@rohit3a](https://github.com/rohit3a) (MIT), cujo trabalho de layout é a base deste tema.

Não oficial. Sem ligação à T3 Tools Inc. O T3 Code é um produto da T3 Tools Inc.

## Licença

[MIT](LICENSE). Feito por [BolaLabs](https://github.com/BolaLabs).
