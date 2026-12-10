import sys
import os
import re

# evita erros de caminho no execultavel
if getattr(sys, "frozen", False):
    os.chdir(sys._MEIPASS)#type: ignore

import pygame
from sala import TipoSala

import mapa
from arte_e_animacao.parallax import ParallaxBackground
from audio import GerenciadorMusica, GerenciarSFX
from config import *
from config import obter_cutscene_fase, obter_cutscene_carregamento
from hud import HUD
from sala import GeradorMapaDeadCells
from saves import SaveLoadSystem
from scene import Scene
from shaders import ShaderManager
import telas
from npc import (
    exportar_estado_lojista,
    carregar_estado_lojista,
    registrar_resultado_run_vila,
    ESTADO_FALAS_LOJISTA,
)

from coletaveis.aneis import Anel


def _shader_desativado_na_sala(scene: Scene) -> bool:
    if mapa.fase != 1 or scene.jogador is None:
        return False

    coord = scene.jogador.sala_atual_coord()
    sala = scene.salas.get(coord)
    if sala is None:
        return False

    arquivo = getattr(sala, "arquivo_tmx", None) or ""
    nome_arq = os.path.basename(str(arquivo)).lower()

    # Tenta extrair o número ao final do nome do arquivo (ex.: "..._1.tmx" ou "..._01.tmx")
    match = re.search(r"_(\d+)\.tmx$", nome_arq)
    num_sala = int(match.group(1)) if match else None

    if num_sala is None:
        return False

    if sala.tipo == TipoSala.TESOURO or "tesouro" in nome_arq:
        return num_sala in {1, 8, 9, 10}

    if sala.tipo == TipoSala.LOJA or "loja" in nome_arq:
        return num_sala in {1, 2, 9, 10}

    return False


def _configurar_minimapa_scene(scene: Scene):
    scene.Ocultar_mapa = MINIMAPA_OCULTO_PADRAO
    scene.teleporte_ativo = TELEPORTE_MINIMAPA_PADRAO


def _criar_stats_padrao() -> dict:
    return {
        "runs_jogadas": 0,
        "runs_vencidas": 0,
        "inimigos_mortos": 0,
        "moedas_coletadas": 0,
        "fases_cutscene_rodaram": set(),
        "cutscenes_boss_vistas": set(),
        "upgrades": {},
        "tela_controles_exibida": False,
    }


def _sincronizar_upgrades_jogador(scene: Scene, stats_save: dict):
    jogador = scene.jogador
    if jogador is not None and hasattr(jogador, "upgrades"):
        jogador.upgrades.carregar_dados(stats_save.get("upgrades"), jogador)
    scene.cutscenes_boss_vistas = set(stats_save.get("cutscenes_boss_vistas", set()))


def _vincular_callbacks_save(
    scene: Scene,
    gerenciador_saves: SaveLoadSystem,
    slot_ativo: int,
    stats_save: dict,
):
    salvar_agora = lambda: gerenciador_saves.salvar_slot(
        slot_ativo, _capturar_estado_save(scene, stats_save)
    )

    scene.cutscenes_boss_vistas = set(stats_save.get("cutscenes_boss_vistas", set()))

    def _ao_ver_cutscene_boss(chave: str):
        stats_save["cutscenes_boss_vistas"].add(chave)
        salvar_agora()

    scene.on_cutscene_boss_vista = _ao_ver_cutscene_boss#type: ignore

    menu_templo = getattr(scene, "menu_templo", None)
    if menu_templo is not None and hasattr(menu_templo, "on_compra_sucesso"):
        menu_templo.on_compra_sucesso = salvar_agora

    for npc_obj in getattr(scene, "npcs", []):
        if getattr(npc_obj, "eh_lojista", False) or getattr(npc_obj, "eh_npc_vila", False):
            npc_obj.on_dialogo_lojista = salvar_agora


def _capturar_estado_save(scene: Scene, stats_save: dict) -> dict:
    jogador = scene.jogador
    if jogador is not None and hasattr(jogador, "upgrades"):
        upgrades_exportados = jogador.upgrades.exportar_dados()
        stats_save["upgrades"] = upgrades_exportados

    stats_save["cutscenes_boss_vistas"].update(
        getattr(scene, "cutscenes_boss_vistas", set())
    )

    return {
        "fase": mapa.fase,
        "manekinekos": getattr(jogador, "manekinekos", 0) if jogador is not None else 0,
        "runs_jogadas": stats_save["runs_jogadas"],
        "runs_vencidas": stats_save["runs_vencidas"],
        "inimigos_mortos": stats_save["inimigos_mortos"],
        "moedas_coletadas": stats_save["moedas_coletadas"],
        "fases_cutscene_rodaram": list(stats_save["fases_cutscene_rodaram"]),
        "cutscenes_boss_vistas": list(stats_save["cutscenes_boss_vistas"]),
        "upgrades": dict(stats_save.get("upgrades", {})),
        "estado_lojista": exportar_estado_lojista(),
        "tela_controles_exibida": bool(stats_save.get("tela_controles_exibida", False)),
    }


def _aplicar_dados_persistentes(dados: dict | None, scene: Scene, stats_save: dict):
    stats_save.clear()
    stats_save.update(_criar_stats_padrao())
    carregar_estado_lojista(dados.get("estado_lojista") if isinstance(dados, dict) else None)

    if not isinstance(dados, dict):
        return

    stats_save["runs_jogadas"] = int(dados.get("runs_jogadas", 0))
    stats_save["runs_vencidas"] = int(dados.get("runs_vencidas", 0))
    stats_save["inimigos_mortos"] = int(dados.get("inimigos_mortos", 0))
    stats_save["moedas_coletadas"] = int(dados.get("moedas_coletadas", 0))
    stats_save["fases_cutscene_rodaram"] = set(dados.get("fases_cutscene_rodaram", []))
    stats_save["cutscenes_boss_vistas"] = set(dados.get("cutscenes_boss_vistas", []))
    stats_save["upgrades"] = dict(dados.get("upgrades", {}))
    # Saves antigos já existentes não precisam abrir a tela de controles novamente
    stats_save["tela_controles_exibida"] = bool(dados.get("tela_controles_exibida", True))

    ESTADO_FALAS_LOJISTA["runs_jogadas"] = max(
        ESTADO_FALAS_LOJISTA["runs_jogadas"], stats_save["runs_jogadas"]
    )
    ESTADO_FALAS_LOJISTA["runs_vencidas"] = max(
        ESTADO_FALAS_LOJISTA["runs_vencidas"], stats_save["runs_vencidas"]
    )

    jogador = scene.jogador
    if jogador is not None:
        if "manekinekos" in dados and hasattr(jogador, "manekinekos"):
            jogador.manekinekos = dados["manekinekos"]
        _sincronizar_upgrades_jogador(scene, stats_save)


def _preparar_inicio_fase_zero(
    dados_save: dict | None,
    stats_save: dict,
    sfx: GerenciarSFX | None = None,
    musica: GerenciadorMusica | None = None,
):
    mapa.fase = 0
    mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
    parallax = ParallaxBackground(fase_inicial=mapa.fase)
    salas = GeradorMapaDeadCells(fase_alvo=mapa.fase).gerar()
    scene = Scene(salas, sfx=sfx, musica=musica)
    _aplicar_dados_persistentes(dados_save, scene, stats_save)
    return parallax, scene


def main():
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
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

    save_folder = "saves"
    if getattr(sys, "frozen", False):
        save_folder = os.path.join(os.path.dirname(sys.executable), save_folder)
    gerenciador_saves = SaveLoadSystem(file_extension=".pkl", save_folder=save_folder)
    config_salva = gerenciador_saves.carregar_config()

    vol_mestre = 1.0
    vol_musica = 0.2
    vol_sfx = 0.8

    if isinstance(config_salva, dict):
        if "controles" in config_salva:
            for acao, binding in config_salva["controles"].items():
                if acao in CONTROLES and isinstance(binding, (tuple, int)):
                    CONTROLES[acao] = binding#type: ignore

        audio_salvo = config_salva.get("audio")
        if isinstance(audio_salvo, dict):
            vol_mestre = float(audio_salvo.get("mestre", vol_mestre))
            vol_musica = float(audio_salvo.get("musica", vol_musica))
            vol_sfx = float(audio_salvo.get("sfx", vol_sfx))

    musica = GerenciadorMusica(volume_musica=vol_musica, volume_mestre=vol_mestre)
    sfx = GerenciarSFX(volume_sfx=vol_sfx, volume_mestre=vol_mestre)

    gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
    salas = gerador.gerar()
    musica.atualizar(mapa.fase)

    scene = Scene(salas, sfx=sfx, musica=musica)
    _configurar_minimapa_scene(scene)

    escolha_save = telas.main_menu(
        shader, clock, gerenciador_saves, sfx=sfx, musica=musica
    )
    slot_ativo = escolha_save.get("slot", 1) if isinstance(escolha_save, dict) else 1
    carregar_existente = (
        bool(escolha_save.get("carregar_existente", False))
        if isinstance(escolha_save, dict)
        else False
    )
    dados_save = (
        escolha_save.get("dados")
        if carregar_existente and isinstance(escolha_save, dict)
        else None
    )

    hud = HUD()
    stats_save = _criar_stats_padrao()
    parallax, scene = _preparar_inicio_fase_zero(
        dados_save, stats_save, sfx=sfx, musica=musica
    )
    _vincular_callbacks_save(scene, gerenciador_saves, slot_ativo, stats_save)

    rodando = True
    tempo = 0.0
    ultima_fase = mapa.fase
    save_inicial_registrado = False
    carregamento_rodou_na_fase: set[int] = set()

    moedas_anteriores_run = getattr(scene.jogador, "moedas", 0) if scene.jogador else 0
    inimigos_vivos_antes = len(getattr(scene, "enemies", []))

    while rodando:
        dt = min(clock.tick(60) / 1000.0, DT_MAX.get(MAX_FPS, 0.016))

        # Contabiliza moedas coletadas na run atual
        if scene.jogador is not None:
            moedas_atuais = getattr(scene.jogador, "moedas", 0)
            if moedas_atuais > moedas_anteriores_run:
                stats_save["moedas_coletadas"] += (moedas_atuais - moedas_anteriores_run)
            moedas_anteriores_run = moedas_atuais

        # Contabiliza inimigos mortos na run atual
        inimigos_atuais = len(getattr(scene, "enemies", []))
        if inimigos_atuais < inimigos_vivos_antes:
            stats_save["inimigos_mortos"] += (inimigos_vivos_antes - inimigos_atuais)
        inimigos_vivos_antes = inimigos_atuais

        # Contabiliza 'runs_jogadas' quando passa da vila (fase 0) para a fase 1
        if not save_inicial_registrado and mapa.fase == 1:
            stats_save["runs_jogadas"] += 1
            gerenciador_saves.salvar_slot(
                slot_ativo, _capturar_estado_save(scene, stats_save)
            )
            save_inicial_registrado = True

        if mapa.fase != ultima_fase:
            ultima_fase = mapa.fase
            mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
            parallax = ParallaxBackground(fase_inicial=mapa.fase)
            carregamento_rodou_na_fase.discard(mapa.fase)
            inimigos_vivos_antes = len(getattr(scene, "enemies", []))
            _vincular_callbacks_save(scene, gerenciador_saves, slot_ativo, stats_save)
            gerenciador_saves.salvar_slot(
                slot_ativo, _capturar_estado_save(scene, stats_save)
            )

        if scene.jogador is not None and not scene.em_cutscene():
            if mapa.fase not in carregamento_rodou_na_fase:
                carregamento_rodou_na_fase.add(mapa.fase)
                cutscene_loading = obter_cutscene_carregamento(mapa.fase)
                if cutscene_loading is not None:
                    scene.iniciar_cutscene(cutscene_loading)

            elif mapa.fase not in stats_save["fases_cutscene_rodaram"]:
                stats_save["fases_cutscene_rodaram"].add(mapa.fase)
                cutscene = obter_cutscene_fase(mapa.fase)
                if cutscene is not None:
                    scene.iniciar_cutscene(cutscene)
                gerenciador_saves.salvar_slot(
                    slot_ativo, _capturar_estado_save(scene, stats_save)
                )

        tempo += 1.0
        scene.window_moved = False

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                gerenciador_saves.salvar_slot(
                    slot_ativo, _capturar_estado_save(scene, stats_save)
                )
                rodando = False
            elif evento.type == pygame.WINDOWMOVED:
                scene.window_moved = True
            elif evento.type == pygame.KEYDOWN:
                scene.keydown = evento.key

                # Permite alternar o minimapa pela tecla configurada em CONTROLES["minimapa"] (caso seja diferente de TAB)
                if (
                    controle_pressionado(CONTROLES["minimapa"], evento.key, 0)
                    and evento.key != pygame.K_TAB
                    and not scene.em_cutscene()
                ):
                    scene.Ocultar_mapa = not scene.Ocultar_mapa

                if evento.key == pygame.K_ESCAPE:
                    acao = telas.options_in_game(shader, clock, sfx=sfx, musica=musica)
                    if acao == "menu":
                        sfx.parar_todos()
                        musica.encerrar_boss_fight(retomar_fase=False)
                        gerenciador_saves.salvar_slot(
                            slot_ativo, _capturar_estado_save(scene, stats_save)
                        )
                        escolha_save = telas.main_menu(
                            shader, clock, gerenciador_saves, sfx=sfx, musica=musica
                        )
                        if isinstance(escolha_save, dict):
                            slot_ativo = escolha_save.get("slot", 1)
                            carregar_existente = bool(
                                escolha_save.get("carregar_existente", False)
                            )
                            dados_save = (
                                escolha_save.get("dados") if carregar_existente else None
                            )
                            parallax, scene = _preparar_inicio_fase_zero(
                                dados_save, stats_save, sfx=sfx, musica=musica
                            )
                            _vincular_callbacks_save(
                                scene, gerenciador_saves, slot_ativo, stats_save
                            )
                            moedas_anteriores_run = (
                                getattr(scene.jogador, "moedas", 0) if scene.jogador else 0
                            )
                            inimigos_vivos_antes = len(getattr(scene, "enemies", []))
                            carregamento_rodou_na_fase.clear()
                            ultima_fase = mapa.fase
                            save_inicial_registrado = False
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                scene.mouseDown = evento.button
                if (
                    controle_pressionado(CONTROLES["minimapa"], None, evento.button)
                    and not scene.em_cutscene()
                ):
                    scene.Ocultar_mapa = not scene.Ocultar_mapa

        if scene.final:
            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            salas = gerador.gerar()
            musica.atualizar(mapa.fase)
            scene = Scene(salas, sfx=sfx, musica=musica)
            _configurar_minimapa_scene(scene)
            _sincronizar_upgrades_jogador(scene, stats_save)
            _vincular_callbacks_save(scene, gerenciador_saves, slot_ativo, stats_save)
            inimigos_vivos_antes = len(getattr(scene, "enemies", []))

        if scene.morte:
            sfx.parar_todos()
            musica.encerrar_boss_fight(retomar_fase=False)
            carregamento_rodou_na_fase.clear()
            manekis_salvos = getattr(scene.jogador, "manekinekos", 0)

            registrar_resultado_run_vila(venceu=False)

            mapa.fase = 0
            mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
            parallax = ParallaxBackground(fase_inicial=mapa.fase)

            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            salas = gerador.gerar()
            scene = Scene(salas, sfx=sfx, musica=musica)
            _configurar_minimapa_scene(scene)
            scene.morte = False

            if scene.jogador is not None and hasattr(scene.jogador, "manekinekos"):
                scene.jogador.manekinekos = manekis_salvos
            _sincronizar_upgrades_jogador(scene, stats_save)
            _vincular_callbacks_save(scene, gerenciador_saves, slot_ativo, stats_save)

            moedas_anteriores_run = 0
            inimigos_vivos_antes = len(getattr(scene, "enemies", []))
            musica.atualizar(mapa.fase)
            ultima_fase = mapa.fase
            save_inicial_registrado = False
            gerenciador_saves.salvar_slot(
                slot_ativo, _capturar_estado_save(scene, stats_save)
            )

        if getattr(scene, "vitoria", False):
            sfx.parar_todos()
            musica.encerrar_boss_fight(retomar_fase=False)
            carregamento_rodou_na_fase.clear()
            manekis_salvos = getattr(scene.jogador, "manekinekos", 0)

            # Contabiliza 'runs_vencidas' ao completar a run na Fase 4
            stats_save["runs_vencidas"] += 1
            registrar_resultado_run_vila(venceu=True)

            mapa.fase = 0
            mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
            parallax = ParallaxBackground(fase_inicial=mapa.fase)

            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            salas = gerador.gerar()
            scene = Scene(salas, sfx=sfx, musica=musica)
            _configurar_minimapa_scene(scene)
            scene.vitoria = False

            if scene.jogador is not None and hasattr(scene.jogador, "manekinekos"):
                scene.jogador.manekinekos = manekis_salvos
            _sincronizar_upgrades_jogador(scene, stats_save)
            _vincular_callbacks_save(scene, gerenciador_saves, slot_ativo, stats_save)

            moedas_anteriores_run = 0
            inimigos_vivos_antes = len(getattr(scene, "enemies", []))
            musica.atualizar(mapa.fase)
            ultima_fase = mapa.fase
            save_inicial_registrado = False
            gerenciador_saves.salvar_slot(
                slot_ativo, _capturar_estado_save(scene, stats_save)
            )

        scene.atualizar(dt)
        musica.atualizar(mapa.fase)

        if mapa.fase == 4:
            sfx.tocar_ondas_praia()
        else:
            sfx.parar_ondas_praia()

        jogador = scene.jogador

        if jogador is not None:
            andando = jogador.vel_x != 0 and not jogador.na_escada
            sfx.atualizar_passos(dt, andando, jogador.no_chao)

        tela_mundo = shader.limpar_display(COR_FUNDO)
        parallax.desenhar(tela_mundo, scene.cam_x, scene.cam_y, fase_atual=mapa.fase)
        scene.desenhar(tela_mundo, dt)

        raio_base = 0.30
        suavidade_base = 0.25
        tem_tocha = bool(
            mapa.fase == 2
            and scene.jogador is not None
            and getattr(scene.jogador, "tem_tocha", False)
        )

        raio_luz_atual = raio_base * 2.0 if tem_tocha else raio_base
        suavidade_atual = suavidade_base * 2.0 if tem_tocha else suavidade_base

        shader_permitido = (
            getattr(scene, "shader_ativo", True)
            and mapa.fase != -1
            and not _shader_desativado_na_sala(scene)
        )

        shader.renderizar(
            tempo=tempo,
            fase=mapa.fase,
            ativo=shader_permitido,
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

        # Exibe a tela de controles automaticamente assim que o jogador entra na vila num novo save
        if (
            not stats_save.get("tela_controles_exibida", False)
            and mapa.fase == 0
            and scene.jogador is not None
            and not scene.em_cutscene()
        ):
            stats_save["tela_controles_exibida"] = True

            def _desenhar_fundo_vila():
                t_mundo = shader.limpar_display(COR_FUNDO)
                parallax.desenhar(t_mundo, scene.cam_x, scene.cam_y, fase_atual=mapa.fase)
                scene.desenhar(t_mundo, 0.0)
                shader.renderizar(
                    tempo=tempo,
                    fase=mapa.fase,
                    ativo=shader_permitido,
                    intensidade=getattr(scene, "intensidade_shader", 1.0),
                    jogador_uv=scene.obter_jogador_uv(),
                    raio_luz=raio_luz_atual,
                    suavidade_luz=suavidade_atual,
                )

            telas.tela_controles(
                shader=shader,
                clock=clock,
                gerenciador_saves=gerenciador_saves,
                render_fundo=_desenhar_fundo_vila,
            )
            gerenciador_saves.salvar_slot(
                slot_ativo, _capturar_estado_save(scene, stats_save)
            )
            clock.tick(60)  # evita salto de dt após fechar a tela de controles

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
