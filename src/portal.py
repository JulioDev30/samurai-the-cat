import os
import pygame
import arte_e_animacao.spritesheet as spritesheet
from config import TILE_SIZE
from typing import TYPE_CHECKING
from subtitle import criar_subtitulo

if TYPE_CHECKING:
    from scene import Scene

PORTAL_DISTANCE = 150
SPRITE_PORTAL_PADRAO = "assets/sprites/portal.png"
SPRITE_PORTA_2 = "assets/sprites/porta_2.png"


class Portal:
    def __init__(
        self,
        x,
        y,
        w=TILE_SIZE * 2,
        h=TILE_SIZE * 3,
        tipo="saida",
        scale=1.0,
        nome="portal",
        sprite_path=None,
    ):
        self.x = float(x)
        self.y = float(y)
        self.width = int(w)
        self.height = int(h)
        self.scale = float(scale)
        self.tipo = tipo
        self.nome = (nome or "portal").strip().lower()

        largura_final = max(1, int(self.width * self.scale))
        altura_final = max(1, int(self.height * self.scale))
        self.rect = pygame.Rect(int(self.x), int(self.y), largura_final, altura_final)

        self.scene: Scene | None = None
        self.sprite_sheet: spritesheet.Spritesheet | None = None
        self.sprite: pygame.Surface | None = None

        caminho_escolhido: str | None = None
        if self.nome == "porta":
            caminho_escolhido = None
        elif self.nome == "porta_2":
            caminho_escolhido = sprite_path or SPRITE_PORTA_2
        else:
            caminho_escolhido = sprite_path or SPRITE_PORTAL_PADRAO

        if caminho_escolhido and os.path.exists(caminho_escolhido):
            try:
                self.sprite_sheet = spritesheet.Spritesheet(caminho_escolhido)
                sprite_bruto = self.sprite_sheet.get_image(0, 0, self.width, self.height)
                if sprite_bruto is not None:
                    self.sprite = pygame.transform.scale(
                        sprite_bruto, (largura_final, altura_final)
                    )
            except Exception:
                self.sprite = None

    def atualizar(self, dt):
        pass

    def desenhar(self, tela, cam_x=0, cam_y=0):
        rect_tela = pygame.Rect(
            self.rect.x - cam_x,
            self.rect.y - cam_y,
            self.rect.width,
            self.rect.height,
        )
        if self.sprite is not None:
            tela.blit(self.sprite, rect_tela)
        else:
            cor_fallback = (
                (90, 200, 255)
                if self.nome == "porta_2"
                else (138, 43, 226)
                if self.nome == "porta"
                else (255, 140, 0)
            )
            pygame.draw.rect(tela, cor_fallback, rect_tela, border_radius=6)

        if self.scene and (self.scene.All_colision_debug or self.scene.Coletables_colision_debug):
            pygame.draw.rect(tela, (0, 255, 200), rect_tela, 1)

        fonte = getattr(self.scene, "fonte_ui", None) or pygame.font.Font(None, 24)

        if self.scene and self.scene.jogador is not None:
            acao_txt = "Entrar na porta" if self.nome in ("porta", "porta_2") else "Usar"
            criar_subtitulo(
                self.scene.jogador, self, PORTAL_DISTANCE, fonte, rect_tela, tela, "E", acao_txt
            )