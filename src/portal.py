import pygame
import arte_e_animacao.spritesheet as spritesheet
from config import TILE_SIZE
from typing import TYPE_CHECKING
from subtitle import distancia_ate_jogador,criar_subtitulo


if TYPE_CHECKING:
    from scene import Scene

PORTAL_DISTANCE = 150

class Portal:
    def __init__(self, x, y, w=TILE_SIZE * 2, h=TILE_SIZE * 3, tipo="saida", scale=1.0):
        self.x = float(x)
        self.y = float(y)
        self.width = int(w)
        self.height = int(h)
        self.scale = float(scale)
        self.tipo = tipo

        largura_final = max(1, int(self.width * self.scale))
        altura_final = max(1, int(self.height * self.scale))
        self.rect = pygame.Rect(int(self.x), int(self.y), largura_final, altura_final)

        self.scene: Scene | None = None
        self.sprite_sheet: spritesheet.Spritesheet | None = None
        self.sprite: pygame.Surface | None = None

        try:
            self.sprite_sheet = spritesheet.Spritesheet("assets/sprites/portal.png")
            sprite_bruto = self.sprite_sheet.get_scaled_image(0, 0, self.width, self.height, self.scale)
            if sprite_bruto is not None:
                if sprite_bruto.get_size() != (largura_final, altura_final):
                    self.sprite = pygame.transform.scale(sprite_bruto, (largura_final, altura_final))
                else:
                    self.sprite = sprite_bruto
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
            pygame.draw.rect(tela, (255, 140, 0), rect_tela, border_radius=6)

        if self.scene and (self.scene.All_colision_debug or self.scene.Coletables_colision_debug):
            pygame.draw.rect(tela, (0, 255, 200), rect_tela, 1)

        fonte = getattr(self.scene, "fonte_ui", None) or pygame.font.Font(None, 24)
        
        # Indicador "[E] Usar" quando o jogador está perto do portal
        if self.scene and self.scene.jogador is not None:
            criar_subtitulo(self.scene.jogador, self ,PORTAL_DISTANCE, fonte, rect_tela, tela, "E", "Usar")