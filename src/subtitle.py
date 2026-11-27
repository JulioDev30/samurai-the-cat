import math 
import pygame
import scene

class Subtitle():
    def __init__(self):
        pass

    def distancia_ate_jogador(self, jogador) -> float:
        if jogador is None:
            return float("inf")
        dx = jogador.rect.centerx - self.rect.centerx
        dy = jogador.rect.centery - self.rect.centery
        return math.hypot(dx, dy)

    def criar_subtitulo(self, jogador,  distancia, fonte, rect_tela, tela, botao, frase):
        if Subtitle.distancia_ate_jogador(self.scene.jogador, jogador) <= distancia:
            dica_surf = fonte.render(f"[{botao}] {frase}", True, (255, 240, 140))
            dica_x = rect_tela.centerx - dica_surf.get_width() // 2
            dica_y = rect_tela.top - dica_surf.get_height() - 8
            tela.blit(dica_surf, (dica_x, dica_y))
    