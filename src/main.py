import pygame

import mapa
from config import *
from sala import GeradorMapaDeadCells
from scene import Scene
from arte_e_animacao.parallax import ParallaxBackground
from hud import HUD
from shaders import ShaderManager
from cutscene import Cutscene, PassoCutscene


def main():
    pygame.init()

    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
    pygame.display.gl_set_attribute(
        pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE
    )
    pygame.display.gl_set_attribute(pygame.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG, 1)

    pygame.display.set_mode(
        (LARGURA_TELA, ALTURA_TELA), pygame.OPENGL | pygame.DOUBLEBUF
    )
    pygame.display.set_caption(GAME_TITLE)

    shader = ShaderManager(LARGURA_TELA, ALTURA_TELA)

    clock = pygame.time.Clock()
    parallax = ParallaxBackground(fase_inicial=mapa.fase)
    hud = HUD()

    gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
    salas = gerador.gerar()
    rodando = True
    tempo = 0.0
    scene = Scene(salas)

    cutscene_fase1_rodou = False
    ultima_fase = mapa.fase

    while rodando:
        dt = min(clock.tick(60) / 1000.0, DT_MAX.get(MAX_FPS, 0.016))

        if mapa.fase != ultima_fase:
            ultima_fase = mapa.fase
            if mapa.fase != 1:
                cutscene_fase1_rodou = False

        if mapa.fase == 1 and not cutscene_fase1_rodou and scene.jogador is not None:
            intro_floresta = Cutscene(
                "intro_floresta",
                [
                    PassoCutscene(tipo="mover_ate_x", delta_x=180, velocidade_fator=0.5),
                    PassoCutscene(tipo="esperar", duracao=0.6),
                    PassoCutscene(tipo="virar", direcao=-1),
                    PassoCutscene(tipo="fala", arquivo_fala="cutscene_fase1.json"),
                ],
            )
            scene.iniciar_cutscene(intro_floresta)
            cutscene_fase1_rodou = True
            
        tempo += 1.0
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
            manekis_salvos = getattr(scene.jogador, "manekinekos", 0)
            mapa.fase = 0
            mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            salas = gerador.gerar()
            scene = Scene(salas)
            if scene.jogador is not None and hasattr(scene.jogador, "manekinekos"):
                scene.jogador.manekinekos = manekis_salvos

        scene.atualizar(dt)

        tela_mundo = shader.limpar_display(COR_FUNDO)
        parallax.desenhar(tela_mundo, scene.cam_x, scene.cam_y, fase_atual=mapa.fase)
        scene.desenhar(tela_mundo, dt)

        raio_base = 0.16
        suavidade_base = 0.08
        tem_tocha = bool(
            mapa.fase == 2
            and scene.jogador is not None
            and getattr(scene.jogador, "tem_tocha", False)
        )

        raio_luz_atual = raio_base * 2.0 if tem_tocha else raio_base
        suavidade_atual = suavidade_base * 2.0 if tem_tocha else suavidade_base

        shader.renderizar(
            tempo=tempo,
            fase=mapa.fase,
            ativo=getattr(scene, "shader_ativo", True),
            intensidade=getattr(scene, "intensidade_shader", 1.0),
            jogador_uv=scene.obter_jogador_uv(),
            raio_luz=raio_luz_atual,
            suavidade_luz=suavidade_atual,
        )

        tela_ui = shader.limpar_ui()
        if not scene.em_cutscene():
            hud.desenhar(tela_ui, scene)
        scene.desenhar_ui(tela_ui)
        shader.renderizar_overlay()

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()