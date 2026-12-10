import math
import random
import pygame


CATALOGO_UPGRADES: dict[str, dict] = {
    "mais_vida": {
        "nome": "Vigor do Samurai",
        "descricao": "Aumenta a vida máxima em +20 e recupera HP.",
        "preco_base": 15,
        "incremento_preco": 10,
        "nivel_max": 5,
    },
    "ima": {
        "nome": "Ímã de Moedas",
        "descricao": "Atrai moedas próximas automaticamente.",
        "preco_base": 10,
        "incremento_preco": 10,
        "nivel_max": 3,
    },
    "roubo_de_vida": {
        "nome": "Lâmina Carmesim",
        "descricao": "Recupera vida ao golpear inimigos.",
        "preco_base": 25,
        "incremento_preco": 10,
        "nivel_max": 3,
    },
    "ataque_relampago": {
        "nome": "Corte Relâmpago",
        "descricao": "Dispara uma onda elétrica à distância ao dar dash.",
        "preco_base": 20,
        "incremento_preco": 10,
        "nivel_max": 3,
    },
    "totens_imortalidade": {
        "nome": "Totem da Imortalidade",
        "descricao": "Evita a morte uma vez, restaurando 30% da vida.",
        "preco_base": 10,
        "incremento_preco": 10,
        "nivel_max": 3,  # Máximo de totens carregados simultaneamente
    },
    "mais_dano": {
        "nome": "Pedra de Amolar",
        "descricao": "Aumenta o dano em 5pt",
        "preco_base": 5,
        "incremento_preco": 10,
        "nivel_max": 5,
    },
}


class GerenciadorUpgrades:
    def __init__(self):
        self.niveis: dict[str, int] = {
            "mais_vida": 0,
            "ima": 0,
            "roubo_de_vida": 0,
            "ataque_relampago": 0,
            "totens_imortalidade": 0,  # Representa a quantidade atual de totens guardados
            "mais_dano": 0,
        }

    def obter_preco(self, chave: str) -> int:
        info = CATALOGO_UPGRADES[chave]
        nivel_atual = self.niveis.get(chave, 0)
        return info["preco_base"] + nivel_atual * info["incremento_preco"]

    def pode_comprar(self, chave: str, manekinekos_jogador: int) -> tuple[bool, str]:
        if chave not in CATALOGO_UPGRADES:
            return False, "Upgrade inválido."
        info = CATALOGO_UPGRADES[chave]
        nivel = self.niveis.get(chave, 0)
        if nivel >= info["nivel_max"]:
            return False, "Nível máximo atingido!"
        preco = self.obter_preco(chave)
        if manekinekos_jogador < preco:
            return False, f"Maneki Nekos insuficientes ({preco} necessários)."
        return True, "Disponível"

    def comprar(self, chave: str, jogador) -> tuple[bool, str]:
        manekinekos = getattr(jogador, "manekinekos", 0)
        ok, msg = self.pode_comprar(chave, manekinekos)
        if not ok:
            return False, msg

        preco = self.obter_preco(chave)
        jogador.manekinekos -= preco
        self.niveis[chave] += 1
        self._aplicar_efeito(chave, jogador)
        return True, f"{CATALOGO_UPGRADES[chave]['nome']} adquirido!"

    def _aplicar_efeito(self, chave: str, jogador):
        nivel = self.niveis[chave]

        if chave == "mais_vida":
            if hasattr(jogador, "vida_maxima"):
                jogador.vida_maxima += 20
            elif hasattr(jogador, "max_hp"):
                jogador.max_hp += 20
            if hasattr(jogador, "vida"):
                jogador.vida = min(getattr(jogador, "vida_maxima", jogador.vida + 20), jogador.vida + 20)
            elif hasattr(jogador, "hp"):
                jogador.hp = min(getattr(jogador, "max_hp", jogador.hp + 20), jogador.hp + 20)

        elif chave == "ima":
            # Raio em pixels por nível: 110px -> 180px -> 260px
            jogador.raio_ima = 40 + nivel * 70

        elif chave == "roubo_de_vida":
            # Cura por golpe acertado: 2 -> 4 -> 6 de HP
            jogador.roubo_vida_valor = nivel * 2

        elif chave == "ataque_relampago":
            jogador.ataque_relampago_nivel = nivel
            # Reduz cooldown a cada nível: 2.6s -> 2.0s -> 1.4s
            jogador.cooldown_relampago_max = max(1.2, 3.2 - nivel * 0.6)

        elif chave == "totens_imortalidade":
            jogador.totens_imortalidade = self.niveis["totens_imortalidade"]

        elif chave == "mais_dano":
            jogador.bonus_dano_upgrade = nivel * 5
            if hasattr(jogador, "dano"):
                jogador.dano += 5
            if hasattr(jogador, "sword") and isinstance(getattr(jogador.sword, "damage", None), dict):
                jogador.sword.damage["Boss"] = 20 + nivel * 5

    def exportar_dados(self) -> dict[str, int]:
        return dict(self.niveis)

    def carregar_dados(self, dados: dict | None, jogador):
        for chave in self.niveis:
            self.niveis[chave] = 0

        if not isinstance(dados, dict):
            return

        for chave, nivel in dados.items():
            if chave in self.niveis:
                nivel_max = CATALOGO_UPGRADES[chave]["nivel_max"]
                nivel_valido = max(0, min(int(nivel), nivel_max))
                for _ in range(nivel_valido):
                    self.niveis[chave] += 1
                    self._aplicar_efeito(chave, jogador)


class CorteRelampago:
    """Eletrifica o dash com um raio"""

    def __init__(self, jogador, nivel: int = 1):
        self.jogador = jogador
        self.nivel = nivel
        self.dano = 40 + (nivel - 1) * 10
        self.ativo = True
        self.atingidos: set[int] = set()

        self.tempo_residual = 0.14
        self.margem_area = 16 + (nivel - 1) * 6
        self.rect = jogador.rect.inflate(self.margem_area, self.margem_area)

        self.raios: list[dict] = []
        self.faiscas: list[dict] = []
        self._gerar_efeito(jogador.rect.center)

    def _gerar_efeito(self, centro: tuple[int, int]):
        cx, cy = centro

        # 1 raio curto e quebrado por passo
        pontos = [(cx + random.randint(-6, 6), cy + random.randint(-10, 10))]
        for _ in range(3):
            px, py = pontos[-1]
            pontos.append((px + random.randint(-16, 16), py + random.randint(-14, 14)))
        self.raios.append({"pontos": pontos, "vida": 0.10})

        # 3 a 4 faíscas pequenas em pixel
        for _ in range(2 + self.nivel):
            ang = random.uniform(0, math.tau)
            vel = random.uniform(50, 140)
            self.faiscas.append({
                "x": float(cx + random.randint(-8, 8)),
                "y": float(cy + random.randint(-12, 12)),
                "vx": math.cos(ang) * vel,
                "vy": math.sin(ang) * vel,
                "vida": random.uniform(0.12, 0.22),
                "tam": random.choice((2, 3)),
            })

    def atualizar(self, dt: float, scene) -> bool:
        if not self.ativo or self.jogador is None:
            return False

        em_dash = getattr(self.jogador, "dando_dash", False)

        if em_dash:
            self.rect = self.jogador.rect.inflate(self.margem_area, self.margem_area)

            if random.random() < 0.65:
                self._gerar_efeito(self.jogador.rect.center)

            for entidade in getattr(scene, "entidades", []):
                if entidade is self.jogador or id(entidade) in self.atingidos:
                    continue
                if hasattr(entidade, "vivo") and not entidade.vivo:
                    continue
                if hasattr(entidade, "rect") and hasattr(entidade, "take_damage"):
                    if self.rect.colliderect(entidade.rect):
                        self.atingidos.add(id(entidade))
                        entidade.take_damage(self.dano)
                        self._gerar_efeito(entidade.rect.center)
                        if hasattr(scene, "aplicar_screen_shake"):
                            scene.aplicar_screen_shake(5.0, 0.10)
        else:
            self.tempo_residual -= dt

        for raio in self.raios[:]:
            raio["vida"] -= dt
            if raio["vida"] <= 0:
                self.raios.remove(raio)

        for faisca in self.faiscas[:]:
            faisca["x"] += faisca["vx"] * dt
            faisca["y"] += faisca["vy"] * dt
            faisca["vida"] -= dt
            if faisca["vida"] <= 0:
                self.faiscas.remove(faisca)

        if not em_dash and self.tempo_residual <= 0 and not self.raios and not self.faiscas:
            self.ativo = False
            return False

        return True

    def desenhar(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        for raio in self.raios:
            pts = [(int(px - cam_x), int(py - cam_y)) for px, py in raio["pontos"]]
            if len(pts) >= 2:
                pygame.draw.lines(tela, (255, 140, 25), False, pts, 2)
                pygame.draw.lines(tela, (255, 230, 140), False, pts, 1)

        for faisca in self.faiscas:
            fx = int(faisca["x"] - cam_x)
            fy = int(faisca["y"] - cam_y)
            if faisca["vida"] > 0.14:
                cor = (255, 255, 255)  # Brilho inicial branco
            elif faisca["vida"] > 0.07:
                cor = (45, 225, 255)   # Ciano elétrico
            else:
                cor = (0, 115, 255)    # Azul royal ao dissipar
            pygame.draw.rect(tela, cor, (fx, fy, faisca["tam"], faisca["tam"]))
