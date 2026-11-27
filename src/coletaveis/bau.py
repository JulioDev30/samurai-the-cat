from coletaveis.coletavel import Coletavel
import arte_e_animacao.spritesheet as spritesheet
import pygame
from subtitle import criar_subtitulo, distancia_ate_jogador
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from scene import Scene

BAU_DISTANCE = 150


class Bau(Coletavel):
    def __init__(self, x, y, w, h):
        self.scale = 0.6  # Define a escala desejada para o sprite do baú
        super().__init__(x, y, w, h, "bau", self.scale)
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/sheet_bau_1.png")
        self.set_sprite_for_Sprite_sheet(sprite_sheet)

    def coletar(self):
        super().coletar()  # Chama o método coletar da classe base para marcar como coletado
        if not self.scene or not self.scene.jogador:
            print("Cena ou jogador não definido. Não é possível coletar a moeda.")
            return
        if hasattr(self.scene.jogador, 'moedas_atuais'):
            self.scene.jogador.moedas_atuais += self.valor # type: ignore
            print(f"Moeda coletada! Valor: {self.valor}. Total de moedas: {self.scene.jogador.moedas_atuais}")# type: ignore
    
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

        # Indicador "[E] Abrir" quando o jogador está perto do bau
        if self.scene and self.scene.jogador is not None:
            criar_subtitulo(self.scene.jogador, self, BAU_DISTANCE, fonte, rect_tela, tela, "E", "Abrir")