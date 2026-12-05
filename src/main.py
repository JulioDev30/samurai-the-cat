import pygame

import mapa
from audio import GerenciadorMusica, GerenciarSFX
from config import *
from sala import GeradorMapaDeadCells
from scene import Scene


def main():
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(GAME_TITLE)
    clock = pygame.time.Clock()

    fonte_ui = pygame.font.Font(None, 24)
    musica = GerenciadorMusica(volume_musica=0.6, volume_mestre=1.0)
    sfx = GerenciarSFX(volume_sfx=0.8, volume_mestre=1.0)

    gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
    salas = gerador.gerar()
    musica.atualizar(mapa.fase)
    rodando = True

    scene = Scene(salas, sfx=sfx)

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
            musica.atualizar(mapa.fase)
            scene = Scene(salas, sfx=sfx)

        if scene.morte:
            sfx.parar_todos()
            manekis_salvos = getattr(scene.jogador, 'manekinekos', 0)
            mapa.fase = 0
            mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            salas = gerador.gerar()
            musica.atualizar(mapa.fase)
            scene = Scene(salas, sfx=sfx)
            if scene.jogador is not None and hasattr(scene.jogador, 'manekinekos'):
                scene.jogador.manekinekos = manekis_salvos

        scene.atualizar(dt)
        musica.atualizar(mapa.fase)
        jogador = scene.jogador

        if jogador is not None:
            andando = jogador.vel_x != 0 and not jogador.na_escada
            sfx.atualizar_passos(dt, andando, jogador.no_chao)

        tela.fill(COR_FUNDO)
        scene.desenhar(tela, dt)

        hud_controles = fonte_ui.render("[A/D] Mover | [ESPAÇO] Pulo | [W/S] Escadas | [R] Novo Mapa", True, COR_TEXTO)
        tela.blit(hud_controles, (20, 20))

        inf_jump_status = "[J] [X] Infinite Jump" if scene.Infinite_jump_debug else "[J] [ ] Infinite Jump"
        deb_all_status = "[P] [X] All" if scene.All_colision_debug else "[P] [ ] All"
        deb_tile_status = "[T] [X] Tiles" if scene.Tile_colision_debug else "[T] [ ] Tiles"
        deb_entities_status = "[E] [X] Entities" if scene.Entities_colision_debug else "[E] [ ] Entities"
        deb_coletables_status = "[C] [X] Coletables" if scene.Coletables_colision_debug else "[C] [ ] Coletables"
        hud_debug = fonte_ui.render(f"Debug: {deb_all_status} | {deb_tile_status} | {deb_entities_status} | {deb_coletables_status} | {inf_jump_status} | [F1] Ocultar Mapa", True, COR_TEXTO)
        tela.blit(hud_debug, (20, 48))

        hud_debug2 = fonte_ui.render(f"[F2] Enquadrar Camera na Sala: {'[X]' if scene.Enquadrar_camera_Sala else '[ ]'}", True, COR_TEXTO)
        tela.blit(hud_debug2, (20, 96))
        vida_atual = getattr(scene.jogador, 'vida', 0)
        hud_status = fonte_ui.render(f"Vida: {vida_atual}", True, COR_VIDA)
        tela.blit(hud_status, (20, 70))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
