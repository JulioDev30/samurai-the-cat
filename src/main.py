import pygame

import mapa
from config import *
from sala import GeradorMapaDeadCells
from scene import Scene
from arte_e_animacao.parallax import ParallaxBackground
from hud import HUD

def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(GAME_TITLE)
    clock = pygame.time.Clock()
    parallax = ParallaxBackground(fase_inicial=mapa.fase)
    hud = HUD()
    
    fonte_ui = pygame.font.Font(None, 24)

    gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
    salas = gerador.gerar()
    rodando = True
    
    scene = Scene(salas)

    while rodando:
        dt = min(clock.tick(60) / 1000.0, DT_MAX.get(MAX_FPS, 0.016))
        scene.window_moved = False
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.WINDOWMOVED:
                scene.window_moved = True
            elif evento.type == pygame.KEYDOWN:
                scene.keydown = evento.key
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                scene.mouseDown = evento.button

        if scene.final:
            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            salas = gerador.gerar()
            scene = Scene(salas)

        if scene.morte:
            manekis_salvos = getattr(scene.jogador, 'manekinekos', 0)
            mapa.fase = 0
            mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            salas = gerador.gerar()
            scene = Scene(salas)
            if scene.jogador is not None and hasattr(scene.jogador, 'manekinekos'):
                scene.jogador.manekinekos = manekis_salvos

        scene.atualizar(dt)

        tela.fill(COR_FUNDO)
        parallax.desenhar(tela, scene.cam_x, scene.cam_y, fase_atual=mapa.fase)
        scene.desenhar(tela, dt)
        hud.desenhar(tela, scene)

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()