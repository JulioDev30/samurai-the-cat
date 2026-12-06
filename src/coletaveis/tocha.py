from coletaveis.coletavel import Coletavel
import arte_e_animacao.spritesheet as spritesheet
import pygame
from subtitle import criar_subtitulo, distancia_ate_jogador
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from scene import Scene

TOCHA_DISTANCE = 150


class Tocha(Coletavel):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h, "tocha", 0.3, requer_interacao=True, distancia_interacao=TOCHA_DISTANCE)
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/tocha_coletavel.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, w, h, 0.6)

    def coletar(self):
        super().coletar()  # Chama o método coletar da classe base para marcar como coletado
        if not self.scene or not self.scene.jogador:
            print("Cena ou jogador não definido. Não é possível coletar a moeda.")
            return
        if hasattr(self.scene.jogador, 'tem_tocha'):
            self.scene.jogador.tem_tocha = True 

    def draw(self, tela, cam_x=0, cam_y=0):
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

        # Indicador "[E] Pegar" quando o jogador está perto da tocha
        if self.scene and self.scene.jogador is not None:
            criar_subtitulo(self.scene.jogador, self, self.distancia_interacao, fonte, rect_tela, tela, "E", "Pegar")