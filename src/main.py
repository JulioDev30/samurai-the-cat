import sys
import pygame

import mapa
from config import *
from config import obter_cutscene_fase
from sala import GeradorMapaDeadCells
from saves import SaveLoadSystem
from scene import Scene
from arte_e_animacao.parallax import ParallaxBackground
from hud import HUD
from shaders import ShaderManager
import telas


def _capturar_estado_jogo(scene: Scene, fases_cutscene_rodaram: set[int]) -> dict:
    jogador = scene.jogador
    pos_x = float(jogador.rect.centerx) if jogador is not None else None
    pos_y = float(jogador.rect.centery) if jogador is not None else None

    salas_serializaveis = []
    for coord, sala in scene.salas.items():
        salas_serializaveis.append({
            "coord": coord,
            "tipo": sala.tipo.name if hasattr(sala.tipo, "name") else sala.tipo,
            "arquivo_tmx": sala.arquivo_tmx,
            "conexoes": list(sala.conexoes),
            "descoberta": sala.descoberta,
            "tem_portal": sala.tem_portal,
            "pos_portal": sala.pos_portal,
        })

    return {
        "fase": mapa.fase,
        "jogador_pos": (pos_x, pos_y) if pos_x is not None and pos_y is not None else None,
        "manekinekos": getattr(jogador, "manekinekos", 0) if jogador is not None else 0,
        "tem_tocha": bool(getattr(jogador, "tem_tocha", False)) if jogador is not None else False,
        "vida": getattr(jogador, "vida", None) if jogador is not None else None,
        "fases_cutscene_rodaram": list(fases_cutscene_rodaram),
        "salas": salas_serializaveis,
    }


def _aplicar_estado_jogo(dados: dict, scene: Scene, fases_cutscene_rodaram: set[int]):
    if not isinstance(dados, dict):
        return

    fases_salvas = dados.get("fases_cutscene_rodaram", [])
    fases_cutscene_rodaram.clear()
    fases_cutscene_rodaram.update(fases_salvas)

    jogador = scene.jogador
    if jogador is not None:
        pos = dados.get("jogador_pos")
        if pos and len(pos) == 2 and pos[0] is not None and pos[1] is not None:
            jogador.rect.center = (int(pos[0]), int(pos[1]))
            if hasattr(jogador, "pos_x"):
                jogador.pos_x = float(pos[0])
            if hasattr(jogador, "pos_y"):
                jogador.pos_y = float(pos[1])

        if "manekinekos" in dados and hasattr(jogador, "manekinekos"):
            jogador.manekinekos = dados["manekinekos"]
        if "tem_tocha" in dados and hasattr(jogador, "tem_tocha"):
            jogador.tem_tocha = bool(dados["tem_tocha"])
        if dados.get("vida") is not None and hasattr(jogador, "vida"):
            jogador.vida = dados["vida"]

    salas_salvas = dados.get("salas", [])
    for item in salas_salvas:
        coord = tuple(item.get("coord", ()))
        if coord in scene.salas:
            sala = scene.salas[coord]
            sala.descoberta = bool(item.get("descoberta", sala.descoberta))
            if "conexoes" in item:
                sala.conexoes = set(item["conexoes"])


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
    gerenciador_saves = SaveLoadSystem(file_extension=".pkl", save_folder="saves")

    escolha_save = telas.main_menu(shader, clock, gerenciador_saves)
    slot_ativo = escolha_save.get("slot", 1) if isinstance(escolha_save, dict) else 1
    carregar_existente = (
        bool(escolha_save.get("carregar_existente", False))
        if isinstance(escolha_save, dict)
        else False
    )
    dados_save = escolha_save.get("dados") if isinstance(escolha_save, dict) else None

    if carregar_existente and isinstance(dados_save, dict) and "fase" in dados_save:
        mapa.fase = dados_save["fase"]
    else:
        mapa.fase = 0

    mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])

    parallax = ParallaxBackground(fase_inicial=mapa.fase)
    hud = HUD()

    gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
    salas = gerador.gerar()
    scene = Scene(salas)

    fases_cutscene_rodaram: set[int] = set()
    if carregar_existente and isinstance(dados_save, dict):
        _aplicar_estado_jogo(dados_save, scene, fases_cutscene_rodaram)

    rodando = True
    tempo = 0.0
    ultima_fase = mapa.fase

    while rodando:
        dt = min(clock.tick(60) / 1000.0, DT_MAX.get(MAX_FPS, 0.016))

        if mapa.fase != ultima_fase:
            fases_cutscene_rodaram.discard(ultima_fase)
            ultima_fase = mapa.fase
            mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
            parallax = ParallaxBackground(fase_inicial=mapa.fase)

        if mapa.fase not in fases_cutscene_rodaram and scene.jogador is not None:
            cutscene = obter_cutscene_fase(mapa.fase)
            if cutscene is not None:
                scene.iniciar_cutscene(cutscene)
            fases_cutscene_rodaram.add(mapa.fase)

        tempo += 1.0
        scene.window_moved = False

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                gerenciador_saves.salvar_slot(
                    slot_ativo, _capturar_estado_jogo(scene, fases_cutscene_rodaram)
                )
                rodando = False
            elif evento.type == pygame.WINDOWMOVED:
                scene.window_moved = True
            elif evento.type == pygame.KEYDOWN:
                scene.keydown = evento.key
                if evento.key == pygame.K_F5:
                    gerenciador_saves.salvar_slot(
                        slot_ativo, _capturar_estado_jogo(scene, fases_cutscene_rodaram)
                    )
                elif evento.key == pygame.K_ESCAPE:
                    acao = telas.options_in_game(shader, clock)
                    if acao == "menu":
                        gerenciador_saves.salvar_slot(
                            slot_ativo, _capturar_estado_jogo(scene, fases_cutscene_rodaram)
                        )
                        escolha_save = telas.main_menu(shader, clock, gerenciador_saves)
                        if isinstance(escolha_save, dict):
                            slot_ativo = escolha_save.get("slot", 1)
                            carregar_existente = bool(escolha_save.get("carregar_existente", False))
                            dados_save = escolha_save.get("dados")
                            mapa.fase = (
                                dados_save["fase"]
                                if carregar_existente and isinstance(dados_save, dict) and "fase" in dados_save
                                else 0
                            )
                            mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
                            parallax = ParallaxBackground(fase_inicial=mapa.fase)
                            salas = GeradorMapaDeadCells(fase_alvo=mapa.fase).gerar()
                            scene = Scene(salas)
                            fases_cutscene_rodaram.clear()
                            if carregar_existente and isinstance(dados_save, dict):
                                _aplicar_estado_jogo(dados_save, scene, fases_cutscene_rodaram)
                            ultima_fase = mapa.fase
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                scene.mouseDown = evento.button

        if scene.final:
            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            salas = gerador.gerar()
            scene = Scene(salas)
            gerenciador_saves.salvar_slot(
                slot_ativo, _capturar_estado_jogo(scene, fases_cutscene_rodaram)
            )

        if scene.morte:
            manekis_salvos = getattr(scene.jogador, "manekinekos", 0)
            mapa.fase = 0
            mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            salas = gerador.gerar()
            scene = Scene(salas)
            if scene.jogador is not None and hasattr(scene.jogador, "manekinekos"):
                scene.jogador.manekinekos = manekis_salvos
            gerenciador_saves.salvar_slot(
                slot_ativo, _capturar_estado_jogo(scene, fases_cutscene_rodaram)
            )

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
    sys.exit()


if __name__ == "__main__":
    main()