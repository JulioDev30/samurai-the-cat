import random
import pygame
from typing import TYPE_CHECKING
from coletaveis.coletavel import Coletavel


def calcular_dano_critico(lista_aneis: list[str], dano_base: int) -> int:
    if "Anel do Fogo" not in lista_aneis:
        return 0

    chance = 15
    if random.randint(1, 100) <= chance:
        print("CRÍTICO!")
        return int(dano_base * 0.75)
    return 0

def _pulo_triplo(jogador):
    jogador.pulos_restantes = 3
    jogador.pulos_restantes_max = 3

def _dash_rapido_maior(jogador):
    jogador.dash_cooldown = 0.25
    jogador.dash_velocidade = 1400.0

def _resistencia_dano(jogador):
    jogador.max_pulos += 1

def _aumento_moedas(jogador):
    jogador.multiplicador_moedas = 3

CATALOGO_ANEIS = {
    "Anel do Fogo": {
        "descricao": "5% de chance de crítico",
        "sprite": "assets/sprites/Aneis/Anel_fogo.png",
        "efeito": None,
    },
    "Anel da Água": {
        "descricao": "",
        "sprite": "assets/sprites/Aneis/Anel_agua.png",
        "efeito": _dash_rapido_maior,
    },
    "Anel da Terra": {
        "descricao": "",
        "sprite": "assets/sprites/Aneis/Anel_terra.png",
        "efeito": _pulo_triplo,
    },
    # "Anel Vácuo": {
    #     "descricao": "",
    #     "sprite": "assets/sprites/Aneis/Anel_vacuo.png",
    #     "efeito": _resistencia_dano,
    # },
    "Anel do Vácuo": {
        "descricao": "",
        "sprite": "assets/sprites/Aneis/Anel_vacuo.png",
        "efeito": _aumento_moedas,
    },
}


class Anel(Coletavel):
    def __init__(self, x, y, tipo_anel: str | None = None, tamanho: int = 32):
        # Se não passar o tipo, sorteia um anel aleatório do catálogo
        if tipo_anel is None or tipo_anel not in CATALOGO_ANEIS:
            tipo_anel = random.choice(list(CATALOGO_ANEIS.keys()))

        self.tipo_anel = tipo_anel
        self.dados = CATALOGO_ANEIS[tipo_anel]

        super().__init__(x, y, tamanho, tamanho, self.tipo_anel, 1.0)

        img = pygame.image.load(self.dados["sprite"]).convert_alpha()
        self.sprite = pygame.transform.scale(img, (tamanho, tamanho))
        self.rect = self.sprite.get_rect(topleft=(int(x), int(y)))

    def coletar(self):
        if self.coletado:
            return
        super().coletar()

        if not self.scene or not self.scene.jogador:
            return

        jogador = self.scene.jogador
        jogador.equipar_anel(self.tipo_anel)

        if self.scene.sfx:
            self.scene.sfx.tocar_moeda()

        print(f"Anel equipado: {self.tipo_anel} ({self.dados['descricao']})")