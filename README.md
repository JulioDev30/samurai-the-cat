<div align="center">

<!-- Substitua o caminho abaixo pela arte/banner da tela inicial -->
<img src="assets/screenshots/tela inicial.jpg" alt="Meowsashi Miyamoto: O Caminho da Espada" width="100%"/>

# Meowsashi Miyamoto: O Caminho da Espada

**Um roguelike 2D em estilo metroidvania ambientado no Japão Feudal, desenvolvido em Python para a disciplina de Introdução à Programação (CIn — UFPE).**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Pygame-2D%20Engine-00A859?style=for-the-badge)
![PyTMX](https://img.shields.io/badge/PyTMX-Tiled%20Maps-FF8C00?style=for-the-badge)
![ModernGL](https://img.shields.io/badge/ModernGL-Shaders-5586A4?style=for-the-badge&logo=opengl&logoColor=white)
![UFPE](https://img.shields.io/badge/CIn--UFPE-Introdu%C3%A7%C3%A3o%20%C3%A0%20Programa%C3%A7%C3%A3o-B22222?style=for-the-badge)

</div>

---

## Sumário

- [Sobre o Jogo](#sobre-o-jogo)
- [Requisitos da Disciplina](#requisitos-da-disciplina)
- [Capturas de Tela](#capturas-de-tela)
- [Mundo, Fases e Geração Procedural](#mundo-fases-e-geração-procedural)
- [Sistemas de Jogo](#sistemas-de-jogo)
- [Controles e Modo Desenvolvedor](#controles-e-modo-desenvolvedor)
- [Instalação e Execução](#instalação-e-execução)
- [Tecnologias e Recursos Técnicos](#tecnologias-e-recursos-técnicos)
- [Arquitetura do Projeto](#arquitetura-do-projeto)
- [Conceitos de IP e POO Aplicados](#conceitos-de-ip-e-poo-aplicados)
- [Equipe e Organização](#equipe-e-organização)
- [Desafios, Erros e Lições Aprendidas](#desafios-erros-e-lições-aprendidas)
- [Créditos](#créditos)

---

## Sobre o Jogo

**Meowsashi Miyamoto: O Caminho da Espada** é um jogo roguelike 2D com exploração em estilo metroidvania no qual o jovem ronin **Meowsashi** (*Apolinário-San*) percorre diferentes regiões do Japão Feudal para ficar mais forte e descobrir a verdade sobre suas origens.

A jornada se divide em **3 fases principais de combate** e **2 áreas extras** (a Vila inicial com o Templo de melhorias permanentes e a Praia onde acontece a batalha contra o chefe jogável **Junior-Chan**). A cada *run*, o jogador atravessa mapas gerados proceduralmente, coleta itens e anéis modificadores, negocia com o mercador e acumula **Maneki-Nekos** para evoluir permanentemente entre tentativas.

---

## Requisitos da Disciplina

- [x] **Ambiente interativo 2D:** movimentação, física, colisões, combate básico/avançado e transição entre fases.
- [x] **Programação Orientada a Objetos (POO):** arquitetura modularizada em classes e subsistemas independentes.
- [x] **Coletáveis computados e acumuláveis:** 3 objetos base espalhados pelo mapa (**Moedas**, **Nigiri** e **Maneki-Neko**), além de **mais de 10 itens adicionais** distribuídos entre loja, baús e anéis modificadores.
- [x] **Desenvolvido estritamente em Python:** utilizando apenas bibliotecas externas de suporte gráfico, mapas e shaders (`pygame`, `pytmx` e `moderngl`).

---

## Capturas de Tela

| Menu Principal |
| :---: |
| ![Menu Principal](assets/screenshots/menu.jpg) |

| Fase 0 — Vila Miyamoto |
| :---: |
| ![Vila Miyamoto](assets/screenshots/vila%20.jpg) |

| Templo de Melhorias |
| :---: |
| ![Templo](assets/screenshots/templo.jpg) |

| Fase 1 — Floresta |
| :---: |
| ![Fase 1 - Floresta](assets/screenshots/fase%201.jpg) |

| Fase 2 — A Caverna |
| :---: |
| ![Fase 2 - Caverna](assets/screenshots/fase%202.jpg) |

| Fase 3 — O Império |
| :---: |
| ![Fase 3 - Império](assets/screenshots/fase%203.jpeg) |

<div align="center">

| Fase 4 — Boss Fight |
| :---: |
| ![Boss Fight - Junior-Chan](assets/screenshots/boss.jpg) |

</div>

---

## Mundo, Fases e Geração Procedural

### Geração Procedural de Mapas

Um dos grandes destaques técnicos do projeto é o seu **sistema de geração procedural**. O jogo conta com um acervo autoral de **mais de 120 mapas** construídos no formato `.tmx`, combinados dinamicamente a cada nova *run* juntamente com o posicionamento randomizado de inimigos, armadilhas, baús e salas especiais. O resultado é uma progressão única em cada tentativa, acompanhada por um sistema de descoberta de salas integrado ao minimapa.

### Regiões do Jogo

| Fase | Região | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| **Fase 0** | **Vila Miyamoto** | Área Extra (Hub) | Ponto seguro de partida. Permite conversar com NPCs, preparar-se para a *run* e comprar melhorias permanentes no **Templo**. |
| **Fase 1** | **A Floresta** | Combate | Localizada na saída da vila Miyamoto, onde Apolinário-San enfrenta hordas de ninjas até encontrar a passagem para a caverna. |
| **Fase 2** | **A Caverna** | Combate | Caverna lendária e profanada, repleta de zumbis e armadilhas em formato de labirinto. Mergulhada na escuridão, oferece apenas um pequeno halo de luz ao redor do personagem até o jogador coletar a **Tocha**. |
| **Fase 3** | **O Império** | Combate | Castelo noturno e escaldante no Japão Feudal, marcado por rios de lava, distorção visual de calor e samurais do Shogun. |
| **Fase 4** | **A Praia (Boss)** | Área Extra (Chefe) | Trecho curto composto por 4 mapas na praia de onde o protagonista pretende embarcar em busca de suas origens. Abriga a batalha jogável contra **Junior-Chan**, seu pai adotivo, que tenta impedi-lo de deixar o reino. |

---

## Sistemas de Jogo

### Coletáveis Base e Itens de Exploração

- **Moedas:** acumuladas durante a *run* (em inimigos e baús) para comprar itens e anéis com o mercador.
- **Nigiri:** consumível acumulável que restaura a vida do jogador durante a exploração (tecla `Q`).
- **Maneki-Neko:** relíquia rara preservada mesmo após a morte, utilizada exclusivamente para comprar melhorias permanentes no Templo da Vila.
- **Tocha:** item especial recomendado para atravessar a Fase 2, ampliando o raio de iluminação dinâmica na caverna.
- **Loja do Mercador:** sorteia itens aleatoriamente durante a *run* (como *Temaki*, *Lata de Sardinha*, *Catnip*, *Amuleto da Sorte*, *Chá Matcha*, *Maneki-Neko* e os anéis).

### Anéis (Modificadores Temporários de *Run*)

Os anéis modificam diretamente o estilo de jogo e permanecem ativos apenas durante a *run* atual, sendo reiniciados ao morrer:

| Anel | Efeito na *Run* |
| :--- | :--- |
| **Anel do Fogo** | Concede **10% de chance** de desferir um golpe crítico causando **250% de dano**. |
| **Anel da Água** | Aumenta a velocidade do **dash** e reduz seu tempo de recarga (*cooldown*). |
| **Anel da Terra** | Habilita o **pulo triplo**. |
| **Anel do Vácuo** | Dobra (**2×**) a quantidade de moedas obtidas ao derrotar inimigos ou abrir baús. |

### Melhorias Permanentes no Templo

Antes de iniciar uma nova *run*, o jogador pode investir seus **Maneki-Nekos** no Templo da Vila para evoluir permanentemente o personagem (limite de **5 níveis** por melhoria, exceto os Totens):

| Melhoria | Efeito | Limite |
| :--- | :--- | :---: |
| **Vigor Samurai** | Aumenta a vida máxima em **+20 HP** por nível. | Nível 5 |
| **Ímã de Moedas** | Atrai moedas próximas automaticamente, expandindo o raio de alcance a cada nível. | Nível 5 |
| **Lâmina Carmesim** | Recupera vida ao golpear inimigos, aumentando a porcentagem de cura a cada nível. | Nível 5 |
| **Corte Relâmpago** | Adiciona um ataque especial ativado ao usar o *dash* (quando fora de recarga), causando o dobro do dano base; níveis adicionais elevam o multiplicador e reduzem o *cooldown*. | Nível 5 |
| **Totens da Imortalidade** | Evita a morte quando o HP chega a zero, revivendo o jogador com **30% da vida máxima** (cada upgrade adiciona 1 unidade). | 7 Totens |

---

## Controles e Modo Desenvolvedor

### Controles Padrão

> Todos os comandos abaixo podem ser remapeados livremente no **Menu de Configurações** dentro do jogo.

| Ação | Tecla Padrão |
| :--- | :--- |
| Mover para a esquerda | `A` |
| Mover para a direita | `D` |
| Pular | `Espaço` |
| Subir escada | `W` |
| Descer escada | `S` |
| Atacar | `Botão Esquerdo do Mouse` |
| Dash / Ataque Especial | `Left Shift` |
| Interagir (NPCs / Templo / Portais) | `E` |
| Curar (usar Nigiri) | `Q` |
| Comprar itens | `C` |

### Comandos Ocultos e Utilidades

| Ação | Atalho |
| :--- | :--- |
| Ocultar / exibir minimapa | `F1` |
| Alternar câmera (fixa no jogador ou na cena) | `F2` |
| Ligar / desligar shaders | `F3` |
| Exibir mapa completo | `Shift + M` |
| Pulo infinito (emergência para sair do vazio) | `Shift + J` |

### Como Ativar o Modo Desenvolvedor

Para inspecionar **hitboxes, tiles especiais, HP, atalhos internos e dados de depuração** em tempo real:

1. Abra o arquivo `src/hud.py`.
2. Localize a classe `HUD` nas primeiras linhas do arquivo.
3. No método `__init__`, altere o atributo booleano `self.modo_dev` para `True` (ou `1`) e salve o arquivo antes de executar o jogo.

---

## Instalação e Execução

### Pré-requisitos

- **Python 3.10+** instalado e adicionado ao `PATH` do sistema.
- **Git** instalado (opcional, caso faça download direto do `.zip`).

### Passo a Passo

1. **Clone o repositório e entre na pasta do projeto:**

```bash
git clone [LINK_DO_REPOSITORIO_NO_GITHUB]
cd samurai-the-cat
```

2. **(Opcional, recomendado) Crie e ative um ambiente virtual:**

```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

3. **Instale as dependências** (as versões compatíveis do Pygame e demais bibliotecas já estão fixadas no `requirements.txt`):

```bash
pip install -r requirements.txt
```

4. **Execute o jogo:**

- **Pelo terminal:**
  ```bash
  python src/main.py
  ```
- **Pelo VS Code:** abra o arquivo `src/main.py` e clique no botão **Play** no canto superior direito do editor.

---

## Tecnologias e Recursos Técnicos

| Tecnologia / Recurso | Papel no Projeto |
| :--- | :--- |
| **Python** | Linguagem única utilizada em toda a lógica, física, IA, geração procedural e interface. |
| **Pygame** | Motor 2D responsável pelo *game loop*, entrada de teclado/mouse, áudio, renderização de sprites e colisões. |
| **PyTMX** | Carregamento e interpretação dos mais de 120 mapas `.tmx`, tilesets, camadas especiais e pontos de spawn. |
| **ModernGL (Shaders)** | Pós-processamento e ambientação visual: iluminação natural nas Fases 0 e 1, iluminação dinâmica vinculada à tocha na Fase 2 e efeito de sinuosidade/calor na Fase 3. |
| **Sistema de Partículas (`math`)** | Efeitos visuais feitos em Python puro com funções trigonométricas (`sin` e `cos`) para sangue, faíscas de espada, movimentação de lava, pulos e compras. |
| **Pickle (`.pkl`) e JSON (`.json`)** | Persistência do progresso do jogador (saves em `.pkl` via `saves.py`) e armazenamento estruturado das falas de NPCs e cutscenes em `.json` via `lJson.py`. |

---

## Arquitetura do Projeto

### Estrutura de Diretórios

```text
samurai-the-cat/
├── assets/
│   ├── falas_cutscene/        # Roteiros de cutscenes (.json)
│   ├── falas_npc/             # Diálogos dos NPCs (.json)
│   ├── screenshots/           # Capturas de tela para composição do readme (.jpg)
│   ├── maps/                  # Acervo com 170+ mapas (.tmx)
│   ├── sounds/                # Trilhas de fundo e efeitos sonoros
│   └── sprites/               # Spritesheets, anéis, cenários, loja, HUD, inimigos e boss
├── saves/                     # Arquivos de progresso salvo (.pkl)
├── src/
│   ├── arte_e_animacao/       # Animações, spritesheets e efeito parallax
│   ├── coletaveis/            # Coletavel, Anel, ItemLoja, Moeda, Nigiri, ManekiNeko, Tocha, Baú
│   ├── combat/                # Base corpo a corpo (Melee) e lógica da espada (Sword)
│   ├── main.py                # Ponto de entrada e loop principal
│   ├── scene.py               # Gerenciamento da cena ativa, câmera e entidades
│   ├── mapa.py / sala.py      # Carregamento de mapas .tmx e geração procedural de salas
│   ├── player.py              # Física, estados, dash, pulos, anéis e combate do protagonista
│   ├── enemy.py / boss.py     # Inteligência artificial dos inimigos e Boss Fight (Junior-Chan)
│   ├── colisao.py / portal.py # Detecção de colisões com tiles especiais e transições
│   ├── shaders.py             # Pipeline gráfico em ModernGL
│   ├── particulas.py          # Sistema trigonométrico de partículas
│   ├── hud.py / telas.py      # Interface, menus, configurações e Modo Dev
│   ├── barra_vida_boss.py     # Classe para controle e configuração da hud e interação na boss fight.
│   ├── audio.py               # Controle de trilha sonora e SFX
│   ├── saves.py / lJson.py    # Persistência em .pkl e leitura de diálogos em .json
│   └── config.py / drops.py / npc.py / dialogo.py / cutscene.py / spawn.py / subtitle.py / button.py
├── requirements.txt           # Dependências do projeto
└── README.md
```

### Visão Geral de Classes (Mermaid)

```mermaid
classDiagram
    class Scene {
        +jogador: Player
        +salas: dict
        +entidades: list
        +coletaveis: list
        +atualizar(dt)
        +desenhar(tela)
    }

    class Player {
        +vida: int
        +moedas: int
        +manekinekos: int
        +nigiris: int
        +aneis: list
        +sword: Sword
        +equipar_anel(tipo_anel)
        +pular(dt)
        +iniciar_dash()
        +take_damage(amount)
    }

    class Melee {
        +rect: Rect
        +damage: dict
        +atualizar(dt)
    }

    class Sword {
        +owner
        +dano_base: int
        +Atk()
        +_calcular_dano_enemy()
    }

    class Coletavel {
        +rect: Rect
        +coletado: bool
        +coletar()
        +draw(tela)
    }

    class Anel {
        +tipo_anel: str
        +dados: dict
        +coletar()
    }

    class ItemLoja {
        +nome: str
        +preco: int
        +efeito
        +coletar()
    }

    class Enemy {
        +vida: int
        +atualizar(dt)
    }

    class Boss {
        +atualizar(dt)
    }

    Scene --> Player
    Scene --> Enemy
    Scene --> Boss
    Scene --> Coletavel
    Player *-- Sword
    Melee <|-- Sword
    Coletavel <|-- Anel
    Coletavel <|-- ItemLoja
```

---

## Conceitos de IP e POO Aplicados

| Conceito | Aplicação Prática no Projeto |
| :--- | :--- |
| **Herança e Polimorfismo** | `Anel`, `ItemLoja`, `Moeda`, `Nigiri`, `ManekiNeko` e `Tocha` herdam da classe base `Coletavel`, permitindo que `Scene` atualize e renderize todos de forma uniforme enquanto cada subclasse redefine `coletar()`. |
| **Composição** | `Player` compõe instâncias especializadas (`Sword`, `SistemaParticulas`, `GerenciadorUpgrades` e `Animation`), separando responsabilidades de combate, efeito visual e progressão. |
| **Máquina de Estados (`Enum`)** | `PlayerStates` controla transições entre `IDLE`, `WALKING`, `ATTACKING`, `JUMPING`, `FALLING`, `CLIMBING` e `DIED`, sincronizando física e animações sem condicionais dispersas. |
| **Design Orientado a Dados** | `CATALOGO_ANEIS` (`aneis.py`) e `ITENS_LOJA` (`loja.py`) centralizam atributos, sprites, preços e funções de efeito em dicionários, evitando duplicação de classes para cada item. |
| **Modularização e Desacoplamento** | Subsistemas separados por domínio (`combat/`, `coletaveis/`, `arte_e_animacao/`, `shaders.py`, `saves.py`), facilitando o trabalho paralelo da equipe via Git. |

### Exemplos Reais no Código

**Herança e design orientado a dados (`src/coletaveis/aneis.py`):**

```python
class Anel(Coletavel):
    def __init__(self, x, y, tipo_anel: str | None = None, tamanho: int = 32):
        if tipo_anel is None or tipo_anel not in CATALOGO_ANEIS:
            tipo_anel = random.choice(list(CATALOGO_ANEIS.keys()))
        self.tipo_anel = tipo_anel
        self.dados = CATALOGO_ANEIS[tipo_anel]
        super().__init__(x, y, tamanho, tamanho, self.tipo_anel, 1.0)

    def coletar(self):
        if self.coletado or not self.scene or not self.scene.jogador:
            return
        super().coletar()
        self.scene.jogador.equipar_anel(self.tipo_anel)
```

**Composição e sistema de sobrevivência (`src/player.py`):**

```python
def take_damage(self, amount):
    if not self.vivo or self.invencivel or self.dando_dash:
        return

    self.vida = max(0, self.vida - amount)

    if self.vida <= 0 and self.totens_imortalidade > 0:
        self.totens_imortalidade -= 1
        self.vida = max(1, int(self.vida_maxima * 0.3))
        self.vivo = True
```

**Drops probabilísticos integrados aos modificadores (`src/drops.py`):**

```python
n_moedas = random.randint(valores[3], valores[4])
n_moedas = int(n_moedas * getattr(scene.jogador, "multiplicador_moedas", 1))
scene.jogador.moedas += n_moedas
```

---

## Equipe e Organização

### Integrantes

| Nome | Login CIn | GitHub | Principais Contribuições |
| :--- | :---: | :---: | :--- |
| `Júlio Daniel S. Carmo` | `jdsc3` | [@JulioDev30](https://github.com/JulioDev30) | Movimentação básica e colisões, criação de todas as animações, combate básico, sistema de portais, Modo Dev e gerência do GitHub. |
| `Leandro Isaias B. Silva` | `libs` | [@LeoX09](https://github.com/LeoX09) | Movimentação e combate avançados, configurações do jogo (som, menu e botões), sistema de partículas, trilha e efeitos sonoros. |
| `Pedro Vilaça Q. Magalhães` | `pvqm` | [@pepkizin](https://github.com/pepkizin) | Criação de todos os mapas, geração procedural de mapas, implementação geral de shaders, objetos no mapa, sistema de salvamento e cutscenes. |
| `Rafael Galvão F. V. Melo` | `rgfvm` | [@rafaellgalv](https://github.com/rafaellgalv) | Criação de todos os sprites, tilesets, cenários e elementos gráficos, coletáveis e itens do comerciante (código e interações), HUD, anéis e modificadores de jogo. |
| `Vinícius Mahon O. Almeida` | `vmoa2` | [@vinicius-mahon](https://github.com/vinicius-mahon) | Inteligência e interações dos inimigos, criação da *boss fight* (Junior-Chan), NPCs e suas interações, e criação do README. |

### Fluxo de Trabalho da Equipe

- **Comunicação:** utilização do **Discord** para chamadas em grupo, alinhamento técnico e compartilhamento de prints/trechos de código, combinado com o **WhatsApp** para contato direto e acompanhamento ágil de correções de bugs e entregas de features.
- **Versionamento (Git / GitHub):** fluxo estruturado com **uma branch dedicada por colaborador**, excluída e recriada após cada integração. Os *merges* na branch principal foram centralizados sob revisão para manter a estabilidade do projeto durante toda a reta final.

---

## Desafios, Erros e Lições Aprendidas

- **Maior Desafio — Transição para Arquitetura Modular e Prazos:** Sair do paradigma de códigos únicos e extensos (típicos das listas de exercícios de IP) para estruturar um projeto completo em POO, distribuído em dezenas de módulos interdependentes sob um prazo apertado, exigiu planejamento constante de interfaces entre arquivos e disciplina nas entregas.
- **Maior Erro — Física e Colisões de Tiles Especiais:** Grande parte dos bugs mais críticos envolveu colisões inconsistentes — tiles especiais (portais, escadas e espinhos) colidindo quando não deveriam ou falhando ao bloquear o personagem, somados à ausência inicial de barreiras físicas em bordas de alguns mapas, o que permitia cair no vazio. O problema foi tratado com refinamento das regras de colisão por categoria de tile e com a inclusão do atalho de emergência `Shift + J`.
- **Principal Lição Aprendida:** A comunicação frequente entre todos os integrantes, aliada a um fluxo organizado e seguro de versionamento no **Git e GitHub**, foi decisiva para integrar tantas frentes simultâneas sem quebrar o jogo.

---

## Créditos

- **Sprites, Tilesets, Mapas e Cenários:** criações autorais desenvolvidas pela equipe.
- **Efeitos Sonoros:** obtidos através do banco comunitário [Freesound](https://freesound.org/).
- **Trilha Sonora (Fases 1 a 3):** faixas livres de direitos autorais.
- **Trilha Sonora (Tela Inicial e Fase 0 — Vila):** adaptação em 8-bit de *Samurai* (Djavan).

---

<div align="center">
Desenvolvido por estudantes do <strong>Centro de Informática (CIn) — UFPE</strong>.
</div>
