from boss import Boss
from coletaveis.coletavel import Coletavel
from coletaveis.moeda import Moeda
from coletaveis.nigiri import Nigiri
from coletaveis.manekiNeko import ManekiNeko
from coletaveis.bau import Bau
from coletaveis.tocha import Tocha
from coletaveis.loja import gerar_loja
from cutscene import Cutscene
import pygame
import mapa
from config import *
from sala import TipoSala
import random
from spawn import SpawnPoint
from portal import Portal
from npc import NPC, registrar_derrota_boss, registrar_vitoria_run
from particulas import SistemaParticulas
from upgrades import CorteRelampago
from templo import EstatuaTemplo, MenuTemplo
from popup_dano import PopupDano
import enemy
from player import Player

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from audio import GerenciadorMusica

class Scene:
    def __init__(self, salas, sfx=None, musica=None):
        self.salas = salas
        self.sfx = sfx
        self.musica: GerenciadorMusica | None = musica
        self.screen = None
        self.vitoria = False

        self.spawn_x = (SALA_LARGURA_TILES // 2) * TILE_SIZE
        self.spawn_y = (SALA_ALTURA_TILES - 4) * TILE_SIZE
        self.jogador: Player | None = Player(self.spawn_x, self.spawn_y)

        self.cam_x = self.jogador.rect.centerx - LARGURA_TELA // 2
        self.cam_y = self.jogador.rect.centery - ALTURA_TELA // 2

        self.mostrar_mapa_completo = False
        self.rects_portais = {}
        self.enemies: list[enemy.Enemy] = []
        self.fonte = pygame.font.Font(None, 20)
        self.fonte_ui = pygame.font.Font(None, 24)
        self.fonte_mini = pygame.font.Font(None, 18)

        self.keydown = None
        self.mouseDown = 0
        self.window_moved = False

        self.spawn_portal: list[Portal] = []
        self.spawn_enemies: list[SpawnPoint | None] = []
        self.npcs: list[NPC] = []
        self.entidades: list[Player | enemy.Enemy | NPC] = [self.jogador]
        self.coletaveis: list[Coletavel | None] = []
        self.particulas = SistemaParticulas()

        self.cutscene_atual: Cutscene | None = None
        self.cutscenes_boss_vistas: set[str] = set()
        self.on_cutscene_boss_vista = None

        self.final = False
        self.morte = False

        self._salas_vila: dict | None = None
        self._retorno_vila_pos: tuple[float, float] | None = None
        self._retorno_vila_sala: tuple[int, int] | None = None

        self.mapaGerado = False
        self.deadzone_w = 50
        self.deadzone_h = 150

        self.All_colision_debug = False
        self.Entities_colision_debug = False
        self.Coletables_colision_debug = False
        self.Tile_colision_debug = False
        self.Infinite_jump_debug = False
        self.Ocultar_mapa = True
        self.teleporte_ativo = False
        self.Enquadrar_camera_Sala = True

        self.shader_ativo = True
        self.intensidade_shader = 1.0
        self.hitstop_timer = 0.0

        self.shake_timer = 0.0
        self.shake_duracao = 0.0
        self.shake_intensidade = 0.0
        self.shake_offset_x = 0
        self.shake_offset_y = 0

        self.estatua_templo: EstatuaTemplo | None = None
        self.menu_templo = MenuTemplo()
        self.projeteis: list[CorteRelampago] = []
        self.popups_dano: list[PopupDano] = []

        self.arena_boss_fechada: bool = False
        self.arena_boss_concluida: bool = False
        self.arena_boss_coord: tuple[int, int] | None = None
        self.barreiras_arena_boss: list[pygame.Rect] = []
        self.cutscene_derrota_boss_rodou: bool = False

        self._gerar_objetos_tmx()

    def iniciar_cutscene(self, cutscene: Cutscene, permitir_morto: bool = False):
        if self.jogador is None or (not self.jogador.vivo and not permitir_morto):
            return
        self.cutscene_atual = cutscene
        self.cutscene_atual.iniciar(self.jogador)

    def em_cutscene(self) -> bool:
        return self.cutscene_atual is not None and self.cutscene_atual.ativa

    def em_dialogo_npc(self) -> bool:
        return any(npc is not None and getattr(npc, "dialogo_ativo", False) for npc in self.npcs)

    def aplicar_hitstop(self, duracao: float = 0.09):
        # Congela o mundo por alguns milissegundos
        self.hitstop_timer = max(self.hitstop_timer, duracao)

    def aplicar_screen_shake(self, intensidade: float = 8.0, duracao: float = 0.18):
        # Aplica tremor de camera
        if intensidade >= self.shake_intensidade or self.shake_timer <= 0.0:
            self.shake_intensidade = intensidade
        self.shake_duracao = max(self.shake_duracao, duracao)
        self.shake_timer = max(self.shake_timer, duracao)

    def criar_popup_dano(self, x: float, y: float, valor : int, critico: bool = False):
        self.popups_dano.append(PopupDano(x, y, valor, critico))

    def _atualizar_screen_shake(self, dt: float):
        if self.shake_timer <= 0.0:
            self.shake_timer = 0.0
            self.shake_intensidade = 0.0
            self.shake_offset_x = 0
            self.shake_offset_y = 0
            return

        self.shake_timer = max(0.0, self.shake_timer - dt)
        fator = self.shake_timer / max(self.shake_duracao, 0.001)
        amplitude_atual = self.shake_intensidade * fator

        self.shake_offset_x = int(round(random.uniform(-amplitude_atual, amplitude_atual)))
        self.shake_offset_y = int(round(random.uniform(-amplitude_atual, amplitude_atual)))

    def encaixar_jogador_no_chao(self, margem_tiles: int = 4):
        if self.jogador is None:
            return

        coord = self.jogador.sala_atual_coord()
        sala = self.salas.get(coord)
        if sala is None:
            return

        base_x = coord[0] * SALA_LARGURA_TILES * TILE_SIZE
        base_y = coord[1] * SALA_ALTURA_TILES * TILE_SIZE

        tile_x = int((self.jogador.rect.centerx - base_x) // TILE_SIZE)
        tile_y_inicial = int((self.jogador.rect.bottom - base_y) // TILE_SIZE)

        limite_y = min(SALA_ALTURA_TILES - 1, tile_y_inicial + margem_tiles)

        for ty in range(max(0, tile_y_inicial), limite_y + 1):
            solido = False

            if sala.tmx_data is not None:
                for layer_idx, layer in enumerate(sala.tmx_data.layers):
                    if hasattr(layer, "data") and 0 <= tile_x < sala.tmx_data.width and 0 <= ty < sala.tmx_data.height:
                        nome_layer = (layer.name or "").lower()
                        if "fundo" in nome_layer or "background" in nome_layer:
                            continue
                        gid = sala.tmx_data.get_tile_gid(tile_x, ty, layer_idx)
                        if gid != 0:
                            solido = True
                            break
            elif sala.grid is not None and 0 <= ty < len(sala.grid) and 0 <= tile_x < len(sala.grid[ty]):
                if sala.grid[ty][tile_x] in (1, 2):
                    solido = True

            if solido:
                topo_chao_y = base_y + ty * TILE_SIZE
                self.jogador.rect.bottom = topo_chao_y
                if hasattr(self.jogador, "pos_y"):
                    self.jogador.pos_y = float(self.jogador.rect.y)
                if hasattr(self.jogador, "vel_y"):
                    self.jogador.vel_y = 0.0
                if hasattr(self.jogador, "no_chao"):
                    self.jogador.no_chao = True
                break

    def obter_jogador_uv(self) -> tuple[float, float]:
        if self.jogador is None:
            return (0.5, 0.5)
        tela_x = self.jogador.rect.centerx - self.cam_x
        tela_y = self.jogador.rect.centery - self.cam_y
        u = max(0.0, min(1.0, tela_x / max(LARGURA_TELA, 1)))
        v = max(0.0, min(1.0, tela_y / max(ALTURA_TELA, 1)))
        return (u, v)

    def voltar_para_vila(self):
        from sala import GeradorMapaDeadCells

        destino_pos = self._retorno_vila_pos
        salas_salvas = self._salas_vila

        mapa.fase = 0
        mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])

        if salas_salvas:
            self.salas = salas_salvas
            self._gerar_objetos_tmx()
        else:
            self.salas.clear()
            self.salas = GeradorMapaDeadCells(fase_alvo=mapa.fase).gerar()
            self._reiniciar_estado_cena()

        if destino_pos is None:
            for portal in self.spawn_portal:
                if portal is not None and portal.nome == "porta_2":
                    destino_pos = (float(portal.rect.centerx), float(portal.rect.bottom))
                    break

        if destino_pos is not None and self.jogador is not None:
            px, base_y = destino_pos
            x_topo = px - self.jogador.rect.width / 2
            y_topo = base_y - self.jogador.rect.height

            if hasattr(self.jogador, "resetar_posicao"):
                self.jogador.resetar_posicao(x_topo, y_topo)
            else:
                self.jogador.rect.midbottom = (int(px), int(base_y))
                if hasattr(self.jogador, "pos_x"):
                    self.jogador.pos_x = float(self.jogador.rect.x)
                if hasattr(self.jogador, "pos_y"):
                    self.jogador.pos_y = float(self.jogador.rect.y)

            self.jogador.vel_x = 0.0
            self.jogador.vel_y = 0.0
            if hasattr(self.jogador, "na_escada"):
                self.jogador.na_escada = False

            self.encaixar_jogador_no_chao()
            self.update_camera(imediato=True)

        self._retorno_vila_pos = None
        self._retorno_vila_sala = None

    def update_camera(self, dt=1 / 60, *, imediato=False):
        if self.jogador is None:
            return

        def limitar(valor, minimo, maximo):
            return max(minimo, min(valor, maximo))

        def margem_vizinha(coord, distancia):
            if coord not in self.salas:
                return 0

            inicio = 6 * TILE_SIZE
            faixa = 4 * TILE_SIZE
            return TILE_SIZE * limitar((inicio - distancia) / faixa, 0, 1)

        px, py = self.jogador.rect.center
        centro_x = px - LARGURA_TELA // 2
        centro_y = py - ALTURA_TELA // 2
        zona_x = 0 if imediato else self.deadzone_w // 2
        zona_y = 0 if imediato else self.deadzone_h // 2

        alvo_x = limitar(self.cam_x, centro_x - zona_x, centro_x + zona_x)
        alvo_y = limitar(self.cam_y, centro_y - zona_y, centro_y + zona_y)

        gx, gy = self.jogador.sala_atual_coord()
        if self.Enquadrar_camera_Sala and (gx, gy) in self.salas:
            sala_w = SALA_LARGURA_TILES * TILE_SIZE
            sala_h = SALA_ALTURA_TILES * TILE_SIZE
            esquerda, topo = gx * sala_w, gy * sala_h
            direita, fundo = esquerda + sala_w, topo + sala_h

            margem_esq = margem_vizinha((gx - 1, gy), px - esquerda)
            margem_dir = margem_vizinha((gx + 1, gy), direita - px)
            margem_cima = margem_vizinha((gx, gy - 1), py - topo)
            margem_baixo = margem_vizinha((gx, gy + 1), fundo - py)

            alvo_x = limitar(
                alvo_x,
                esquerda - margem_esq,
                direita - LARGURA_TELA + margem_dir,
            )
            alvo_y = limitar(
                alvo_y,
                topo - margem_cima,
                fundo - ALTURA_TELA + margem_baixo,
            )

        if imediato:
            self.cam_x, self.cam_y = alvo_x, alvo_y
            return

        suavizacao = 1 - 0.88 ** (dt * 60)
        passo_maximo = 1440 * dt

        def aproximar(atual, alvo):
            diferenca = alvo - atual
            if abs(diferenca) <= 0.5:
                return alvo
            passo = limitar(diferenca * suavizacao, -passo_maximo, passo_maximo)
            return atual + passo

        self.cam_x = aproximar(self.cam_x, alvo_x)
        self.cam_y = aproximar(self.cam_y, alvo_y)

    def _reiniciar_estado_cena(self):
        self.spawn_x = (SALA_LARGURA_TILES // 2) * TILE_SIZE
        self.spawn_y = (SALA_ALTURA_TILES - 4) * TILE_SIZE
        if self.jogador:
            self.jogador.resetar_posicao(self.spawn_x, self.spawn_y)

        if self.musica is not None:
            self.musica.encerrar_boss_fight(retomar_fase=True)

        self.spawn_portal.clear()
        self.spawn_enemies.clear()
        self.npcs.clear()
        self.coletaveis.clear()
        self.particulas.particulas.clear()
        self.hitstop_timer = 0.0
        self.shake_timer = 0.0
        self.shake_intensidade = 0.0
        self.shake_offset_x = 0
        self.shake_offset_y = 0
        self.cutscene_atual = None
        self.estatua_templo = None
        self.menu_templo.fechar()
        self.projeteis.clear()
        self.popups_dano.clear()
        self.arena_boss_fechada = False
        self.arena_boss_concluida = False
        self.arena_boss_coord = None
        self.barreiras_arena_boss.clear()
        self.cutscene_derrota_boss_rodou = False
        self.entidades = [self.jogador] if self.jogador else []
        self.mapaGerado = False
        self.final = False
        self.vitoria = False
        self._gerar_objetos_tmx()

    def Keyboard(self):
        if self.jogador is None or not self.jogador.vivo or self.em_cutscene():
            return

        if self.keydown == pygame.K_TAB:
            self.Ocultar_mapa = not self.Ocultar_mapa

        if pygame.key.get_mods() & pygame.KMOD_SHIFT:
            if self.keydown == pygame.K_m:
                self.mostrar_mapa_completo = not self.mostrar_mapa_completo
            elif self.keydown == pygame.K_p:
                self.teleporte_ativo = not self.teleporte_ativo
                if not self.teleporte_ativo:
                    self.rects_portais.clear()
                print(f"[INFO] Teleporte no minimapa: {'ATIVADO' if self.teleporte_ativo else 'DESATIVADO'}")
            elif self.keydown == pygame.K_r:
                from sala import GeradorMapaDeadCells

                print(f"[INFO] A reiniciar o mapa da Fase {mapa.fase}...")
                gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
                self.salas = gerador.gerar()
                self._reiniciar_estado_cena()
            elif self.keydown == pygame.K_c:
                self.Coletables_colision_debug = not self.Coletables_colision_debug
            elif self.keydown == pygame.K_o:
                self.All_colision_debug = not self.All_colision_debug
            elif self.keydown == pygame.K_t:
                self.Tile_colision_debug = not self.Tile_colision_debug
            elif self.keydown == pygame.K_e:
                self.Entities_colision_debug = not self.Entities_colision_debug
            elif self.keydown == pygame.K_j:
                self.Infinite_jump_debug = not self.Infinite_jump_debug
            elif self.keydown == pygame.K_i:
                self.Imortal_debug = not self.Imortal_debug
        if self.keydown == pygame.K_F1:
            self.Ocultar_mapa = not self.Ocultar_mapa
        if self.keydown == pygame.K_F2:
            self.Enquadrar_camera_Sala = not self.Enquadrar_camera_Sala
        if self.keydown == pygame.K_F3:
            self.shader_ativo = not self.shader_ativo
        if self.mouseDown == 1 and self.teleporte_ativo and not self.Ocultar_mapa:
            if self.window_moved:
                print("Window moved, ignoring mouse click.")
            else:
                for coord_sala, rect_portal in self.rects_portais.items():
                    if rect_portal.collidepoint(pygame.mouse.get_pos()):
                        if self.teletransportar_jogador(self.jogador, self.salas, coord_sala):
                            self.update_camera(imediato=True)
                        break

        # Spawn do boss temporario para teste
        if self.keydown == pygame.K_F4:
            if self.jogador is not None:
                boss = Boss(self.jogador.rect.centerx + 200, self.jogador.rect.centery)
                self.entidades.append(boss)
                print("[INFO] Boss spawnado para teste.")

    def atualizar(self, dt):
        if self.jogador is None:
            return

        self._atualizar_screen_shake(dt)
        if self.hitstop_timer > 0.0:
            self.hitstop_timer = max(0.0, self.hitstop_timer - dt)
            self.update_camera(dt)
            self.keydown = None
            self.mouseDown = 0
            return

        if self.jogador.vivo and self.menu_templo.ativo:
            self.menu_templo.atualizar(dt, self.keydown, self.mouseDown, self.jogador, self.sfx)
            self.keydown = None
            self.mouseDown = 0
            return

        if self.cutscene_atual is not None and self.cutscene_atual.ativa:
            self.cutscene_atual.atualizar(dt, self.jogador, self)
            if self.cutscene_atual.concluida:
                self.cutscene_atual = None

        for spawns in self.spawn_enemies:
            if spawns is not None:
                spawns.atualizar(dt)
                if spawns.scene is None:
                    spawns.scene = self

        for portal in self.spawn_portal:
            if portal is not None:
                portal.atualizar(dt)
                if portal.scene is None:
                    portal.scene = self

        for npc in self.npcs:
            if npc is not None:
                if npc.scene is None or npc.scene != self:
                    npc.scene = self
                if self.jogador.vivo and not self.em_cutscene():
                    npc.atualizar(dt)

        bloqueado_dialogo = self.em_cutscene() or self.em_dialogo_npc()

        self.jogador.keydown = None if bloqueado_dialogo else self.keydown
        self.jogador.mouseDown = 0 if bloqueado_dialogo else self.mouseDown

        if self.em_dialogo_npc():
            self.jogador.vel_x = 0.0

        for entidade in self.entidades:
            if hasattr(entidade, "scene"):
                if entidade.scene is None or entidade.scene != self:
                    entidade.scene = self
            if isinstance(entidade, Player):
                if not self.em_dialogo_npc():
                    entidade.atualizar(dt)
            elif hasattr(entidade, "atualizar"):
                if not bloqueado_dialogo:
                    entidade.atualizar(dt)

        self._atualizar_arena_boss()

        if self.salas and self.jogador.rect.top >= self._limite_inferior_mapa:
            self.jogador.morrer()

        for coletavel in self.coletaveis:
            if coletavel is not None:
                if hasattr(coletavel, "scene"):
                    if coletavel.scene is None or coletavel.scene != self:
                        coletavel.scene = self
                if self.jogador.vivo and not self.em_cutscene():
                    coletavel.atualizar(dt)

        self.particulas.atualizar(dt)
        self.projeteis = [p for p in self.projeteis if p.atualizar(dt, self)]

        for popup in self.popups_dano:
            popup.update(dt)
        self.popups_dano = [p for p in self.popups_dano if p.vivo]

        self.Keyboard()

        keydown, mouse_down = self.keydown, self.mouseDown
        self.keydown = None
        self.mouseDown = 0

        self.update_camera()

        if self.jogador.vivo and not self.em_cutscene():
            coord_atual = self.jogador.sala_atual_coord()
            sala_atual = self.salas.get(coord_atual)

            interagindo = (
                controle_pressionado(CONTROLES["interagir"], keydown, mouse_down)
                or controle_pressionado(CONTROLES["subir"], keydown, mouse_down)
            )

            if interagindo:
                if (
                    mapa.fase == mapa.FASE_ALTERNATIVA
                    and self.estatua_templo is not None
                    and self.jogador.rect.colliderect(self.estatua_templo.rect.inflate(24, 16))
                ):
                    self.menu_templo.abrir()
                    return

                for portal in self.spawn_portal:
                    if portal is None or not self.jogador.rect.colliderect(portal.rect):
                        continue

                    if portal.nome in ("porta", "porta_2"):
                        if mapa.fase == mapa.FASE_ALTERNATIVA:
                            print("[INFO] Jogador entrou pela porta na fase -1! Voltando para a vila...")
                            self.voltar_para_vila()
                        else:
                            print("[INFO] Jogador entrou pela porta! Indo para fase alternativa de 1 sala...")
                            if mapa.fase == 0 and self.salas:
                                self._salas_vila = self.salas
                            self._retorno_vila_pos = (
                                float(portal.rect.centerx),
                                float(portal.rect.bottom),
                            )
                            if self.jogador is not None and hasattr(self.jogador, "sala_atual_coord"):
                                self._retorno_vila_sala = self.jogador.sala_atual_coord()
                            self.entrar_fase_alternativa()
                        if self.sfx is not None:
                            self.sfx.tocar_portal()
                        return

                    if sala_atual and sala_atual.tipo == TipoSala.SAIDA and portal.tipo == "saida":
                        if self.sfx is not None:
                            self.sfx.tocar_portal()

                        if mapa.fase >= 4:
                            print("[INFO] Run vencida! Voltando para a vila...")
                            registrar_vitoria_run()
                            self.vitoria = True
                        else:
                            print("[INFO] Jogador ativou o portal de saída! Avançando para a próxima fase...")
                            self.avancar_proxima_fase()

                        return

    def entrar_fase_alternativa(self):
        mapa.fase = mapa.FASE_ALTERNATIVA
        mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[1])
        self.salas.clear()
        self.salas = mapa.gerar_mapa_sala_unica()
        self._reiniciar_estado_cena()

    def avancar_proxima_fase(self):
        mapa.fase += 1
        print(f"[INFO] Subindo para a Fase {mapa.fase}...")

        mapa.FASE_ATIVA = mapa.CONFIG_FASES.get(mapa.fase, mapa.CONFIG_FASES[3])
        self.salas.clear()

        from sala import GeradorMapaDeadCells

        gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
        self.salas = gerador.gerar()
        self._reiniciar_estado_cena()

    def _gerar_objetos_tmx(self):
        self.Imortal_debug = False
        ultima_linha = max((gy for _, gy in self.salas), default=-1)
        self._limite_inferior_mapa = (ultima_linha + 1) * SALA_ALTURA_TILES * TILE_SIZE
        self.spawn_enemies.clear()
        self.spawn_portal.clear()
        self.npcs.clear()
        self.coletaveis.clear()
        self.estatua_templo = None
        self.arena_boss_fechada = False
        self.arena_boss_concluida = False
        self.arena_boss_coord = None
        self.barreiras_arena_boss.clear()
        self.cutscene_derrota_boss_rodou = False
        self.entidades = [self.jogador] if self.jogador else []
        self.final = False

        spawn_jogador = None
        largura_portal = TILE_SIZE * 2
        altura_portal = TILE_SIZE * 3

        for (gx, gy), sala in self.salas.items():
            base_x = gx * SALA_LARGURA_TILES * TILE_SIZE
            base_y = gy * SALA_ALTURA_TILES * TILE_SIZE

            if sala.tmx_data is None:
                if sala.tipo == TipoSala.SAIDA:
                    px = base_x + (SALA_LARGURA_TILES // 2) * TILE_SIZE
                    py = base_y + (SALA_ALTURA_TILES - 4) * TILE_SIZE
                    portal = Portal(px, py, largura_portal, altura_portal, tipo="saida", nome="portal")
                    portal.scene = self
                    self.spawn_portal.append(portal)
                continue

            portal_encontrado_na_sala = False
            spawns_itens_loja: list[tuple[float, float]] = []

            for obj in sala.tmx_data.objects:
                x_mundo = obj.x + base_x
                y_mundo = obj.y + base_y
                nome_obj = (obj.name or "").strip().lower()
                tipo_obj = (obj.type or "").strip().lower()

                if tipo_obj == "enemy":
                    if nome_obj == "boss":
                        boss = Boss(x_mundo, y_mundo)
                        boss.scene = self
                        self.entidades.append(boss)
                    else:
                        spawn = SpawnPoint(x_mundo, y_mundo)
                        spawn.scene = self
                        self.spawn_enemies.append(spawn)

                elif tipo_obj == "spawn" and sala.tipo == TipoSala.INICIO:
                    spawn_jogador = (x_mundo, y_mundo)

                elif nome_obj in ("porta", "porta_2") or tipo_obj in ("porta", "porta_2"):
                    nome_portal = nome_obj if nome_obj in ("porta", "porta_2") else tipo_obj
                    props = getattr(obj, "properties", None) or {}
                    sprite_porta = props.get("sprite") if nome_portal == "porta_2" else None
                    portal = Portal(
                        x_mundo,
                        y_mundo,
                        largura_portal,
                        altura_portal,
                        tipo="porta_alternativa",
                        nome=nome_portal,
                        sprite_path=sprite_porta,
                    )
                    portal.scene = self
                    self.spawn_portal.append(portal)

                elif sala.tipo == TipoSala.SAIDA and (tipo_obj == "portal" or nome_obj == "portal"):
                    portal = Portal(
                        x_mundo,
                        y_mundo,
                        largura_portal,
                        altura_portal,
                        tipo="saida",
                        nome="portal",
                    )
                    portal.scene = self
                    self.spawn_portal.append(portal)
                    portal_encontrado_na_sala = True

                elif tipo_obj == "item":
                    spawns_itens_loja.append((x_mundo, y_mundo))

                elif tipo_obj == "coletavel":
                    if obj.name == "moeda":
                        coletavel = Moeda(x_mundo, y_mundo, 91, 93, valor=1)
                    elif obj.name == "nigiri":
                        coletavel = Nigiri(x_mundo, y_mundo, 91, 93, 10)
                    elif obj.name == "bau":
                        coletavel = Bau(x_mundo, y_mundo, 91, 93)
                    elif obj.name == "tocha":
                        coletavel = Tocha(x_mundo, y_mundo, 91, 93)
                    else:
                        continue

                    coletavel.scene = self
                    self.coletaveis.append(coletavel)

                elif tipo_obj == "npc":
                    props = getattr(obj, "properties", None) or {}
                    arquivo_fala = props.get("arquivo") or props.get("fala")
                    eh_lojista = sala.tipo == TipoSala.LOJA and not arquivo_fala
                    eh_npc_vila = (mapa.fase == 0) and not eh_lojista

                    if not arquivo_fala and not eh_lojista:
                        arquivo_fala = "tutorial_vila.json"

                    npc_obj = NPC(
                        x_mundo,
                        y_mundo,
                        arquivo_fala,
                        eh_lojista=eh_lojista,
                        eh_npc_vila=eh_npc_vila,
                    )
                    npc_obj.scene = self
                    self.npcs.append(npc_obj)

                elif nome_obj in ("estatua", "totem") or tipo_obj in ("estatua", "totem"):
                    props = getattr(obj, "properties", None) or {}
                    sprite = props.get("estatua_sprite") or props.get("sprite")
                    self.estatua_templo = EstatuaTemplo(x_mundo, y_mundo, sprite_path=sprite)

                if tipo_obj == "saida":
                    self.final = True

            if spawns_itens_loja:
                gerar_loja(self, spawns_itens_loja)

            if sala.tipo == TipoSala.SAIDA and not portal_encontrado_na_sala:
                if sala.pos_portal:
                    tx, ty = sala.pos_portal
                    px = base_x + tx * TILE_SIZE
                    py = base_y + (ty - 2) * TILE_SIZE
                else:
                    px = base_x + (SALA_LARGURA_TILES // 2) * TILE_SIZE
                    py = base_y + (SALA_ALTURA_TILES - 4) * TILE_SIZE
                portal = Portal(px, py, largura_portal, altura_portal, tipo="saida", nome="portal")
                portal.scene = self
                self.spawn_portal.append(portal)

        if spawn_jogador is not None:
            self.spawn_x, self.spawn_y = spawn_jogador

        if self.jogador is not None:
            self.jogador.resetar_posicao(self.spawn_x, self.spawn_y)
            self.encaixar_jogador_no_chao()
            self.update_camera(imediato=True)

        # Fallback caso a estatua não seja renderizada
        if mapa.fase == mapa.FASE_ALTERNATIVA and self.estatua_templo is None and self.jogador is not None:
            ex = self.jogador.rect.centerx + TILE_SIZE * 3
            ey = self.jogador.rect.bottom - TILE_SIZE * 3
            self.estatua_templo = EstatuaTemplo(ex, ey)

    def _encontrar_boss_vivo(self) -> Boss | None:
        for entidade in self.entidades:
            if isinstance(entidade, Boss) and entidade.vivo:
                return entidade
        return None

    def _construir_barreiras_sala(self, coord: tuple[int, int]) -> list[pygame.Rect]:
        """Encontra todas as passagens abertas nas 4 bordas da sala e cria barreiras sólidas."""
        sala = self.salas.get(coord)
        if sala is None:
            return []

        gx, gy = coord
        base_x = gx * SALA_LARGURA_TILES * TILE_SIZE
        base_y = gy * SALA_ALTURA_TILES * TILE_SIZE
        barreiras: list[pygame.Rect] = []

        def tile_solido(tx: int, ty: int) -> bool:
            if sala.tmx_data is not None:
                for layer_idx, layer in enumerate(sala.tmx_data.layers):
                    if hasattr(layer, "data") and 0 <= tx < sala.tmx_data.width and 0 <= ty < sala.tmx_data.height:
                        nome_layer = (layer.name or "").lower()
                        if "fundo" in nome_layer or "background" in nome_layer:
                            continue
                        gid = sala.tmx_data.get_tile_gid(tx, ty, layer_idx)
                        if gid != 0 and gid not in sala.tiles_especiais["todos"]:
                            return True
                return False
            if sala.grid is not None and 0 <= ty < len(sala.grid) and 0 <= tx < len(sala.grid[ty]):
                return sala.grid[ty][tx] == 1
            return False

        # Bordas esquerda (tx=0) e direita (tx=SALA_LARGURA_TILES - 1)
        for tx in (0, SALA_LARGURA_TILES - 1):
            for ty in range(SALA_ALTURA_TILES):
                if not tile_solido(tx, ty):
                    barreiras.append(
                        pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    )

        # Bordas superior (ty=0) e inferior (ty=SALA_ALTURA_TILES - 1)
        for ty in (0, SALA_ALTURA_TILES - 1):
            for tx in range(1, SALA_LARGURA_TILES - 1):
                if not tile_solido(tx, ty):
                    barreiras.append(
                        pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    )

        return barreiras

    def _registrar_cutscene_boss_vista(self, chave: str) -> bool:
        """Retorna True se era a primeira vez e já marca como vista (disparando save)."""
        primeira_vez = chave not in self.cutscenes_boss_vistas
        if primeira_vez:
            self.cutscenes_boss_vistas.add(chave)
            if callable(self.on_cutscene_boss_vista):
                self.on_cutscene_boss_vista(chave)
        return primeira_vez

    def _atualizar_arena_boss(self):
        if mapa.fase != 4 or self.jogador is None:
            return

        from config import (
            obter_cutscene_boss_inicio,
            obter_cutscene_boss_derrota,
            obter_cutscene_boss_vitoria,
        )

        boss = self._encontrar_boss_vivo()

        # 1. Cutscene de DERROTA se o jogador morrer durante a luta contra o Boss
        if self.arena_boss_fechada and not self.jogador.vivo:
            if not getattr(self, "cutscene_derrota_boss_rodou", False):
                self.cutscene_derrota_boss_rodou = True
                if self.musica is not None:
                    self.musica.encerrar_boss_fight(retomar_fase=False)
                registrar_derrota_boss()
                primeira_vez = self._registrar_cutscene_boss_vista("boss_derrota")
                self.iniciar_cutscene(
                    obter_cutscene_boss_derrota(primeira_vez=primeira_vez),
                    permitir_morto=True,
                )
            if self.em_cutscene():
                self.morte = False
            return

        # 2. Cutscene de VITÓRIA quando o Boss é derrotado
        if self.arena_boss_fechada:
            if boss is None:
                self.arena_boss_fechada = False
                self.arena_boss_concluida = True
                self.barreiras_arena_boss.clear()
                self.aplicar_screen_shake(8.0, 0.25)
                if self.musica is not None:
                    self.musica.encerrar_boss_fight(retomar_fase=True)
                primeira_vez = self._registrar_cutscene_boss_vista("boss_vitoria")
                self.iniciar_cutscene(
                    obter_cutscene_boss_vitoria(primeira_vez=primeira_vez)
                )
                return

            # Impede o jogador de atravessar as barreiras fechadas
            for barreira in self.barreiras_arena_boss:
                if self.jogador.rect.colliderect(barreira):
                    dx_esq = abs(self.jogador.rect.right - barreira.left)
                    dx_dir = abs(barreira.right - self.jogador.rect.left)
                    dy_cima = abs(self.jogador.rect.bottom - barreira.top)
                    dy_baixo = abs(barreira.bottom - self.jogador.rect.top)
                    menor = min(dx_esq, dx_dir, dy_cima, dy_baixo)

                    if menor == dx_esq:
                        self.jogador.rect.right = barreira.left
                        self.jogador.pos_x = float(self.jogador.rect.x)
                    elif menor == dx_dir:
                        self.jogador.rect.left = barreira.right
                        self.jogador.pos_x = float(self.jogador.rect.x)
                    elif menor == dy_cima:
                        self.jogador.rect.bottom = barreira.top
                        self.jogador.pos_y = float(self.jogador.rect.y)
                        self.jogador.vel_y = 0.0
                        self.jogador.no_chao = True
                    else:
                        self.jogador.rect.top = barreira.bottom
                        self.jogador.pos_y = float(self.jogador.rect.y)
                        self.jogador.vel_y = 0.0
            return

        # 3. Cutscene de INÍCIO DA LUTA quando o jogador entra na sala do Boss
        if not self.arena_boss_concluida and boss is not None:
            coord_boss = (
                int(boss.rect.centerx // (SALA_LARGURA_TILES * TILE_SIZE)),
                int(boss.rect.centery // (SALA_ALTURA_TILES * TILE_SIZE)),
            )
            coord_jogador = self.jogador.sala_atual_coord()

            if coord_jogador == coord_boss:
                gx, gy = coord_boss
                base_x = gx * SALA_LARGURA_TILES * TILE_SIZE
                base_y = gy * SALA_ALTURA_TILES * TILE_SIZE
                largura_sala = SALA_LARGURA_TILES * TILE_SIZE
                altura_sala = SALA_ALTURA_TILES * TILE_SIZE

                interior = pygame.Rect(
                    base_x + TILE_SIZE + 4,
                    base_y + TILE_SIZE + 4,
                    largura_sala - (TILE_SIZE * 2 + 8),
                    altura_sala - (TILE_SIZE * 2 + 8),
                )
                if interior.contains(self.jogador.rect):
                    self.arena_boss_fechada = True
                    self.arena_boss_coord = coord_boss
                    self.barreiras_arena_boss = self._construir_barreiras_sala(coord_boss)
                    self.aplicar_screen_shake(10.0, 0.25)
                    if self.musica is not None:
                        self.musica.iniciar_boss_fight()
                    primeira_vez = self._registrar_cutscene_boss_vista("boss_inicio")
                    self.iniciar_cutscene(
                        obter_cutscene_boss_inicio(primeira_vez=primeira_vez)
                    )

    def desenhar_mundo(self, tela, salas, jogador, cam_x, cam_y, fonte):
        cores_tipo = {
            TipoSala.INICIO: COR_INICIO,
            TipoSala.COMBATE: COR_COMBATE,
            TipoSala.COMBATE_FINAL: COR_COMBATE_FINAL,
            TipoSala.TESOURO: COR_TESOURO,
            TipoSala.LOJA: COR_LOJA,
            TipoSala.SAIDA: COR_SAIDA,
        }

        for (gx, gy), sala in salas.items():
            base_px = gx * SALA_LARGURA_TILES * TILE_SIZE - cam_x
            base_py = gy * SALA_ALTURA_TILES * TILE_SIZE - cam_y

            if (
                base_px + SALA_LARGURA_TILES * TILE_SIZE < 0
                or base_px > LARGURA_TELA
                or base_py + SALA_ALTURA_TILES * TILE_SIZE < 0
                or base_py > ALTURA_TELA
            ):
                continue

            cor_tint = cores_tipo[sala.tipo]

            if sala.tmx_data is not None:
                for layer_idx, layer in enumerate(sala.tmx_data.layers):
                    if hasattr(layer, "data"):
                        for y in range(sala.tmx_data.height):
                            for x in range(sala.tmx_data.width):
                                img_tile = sala.tmx_data.get_tile_image(x, y, layer_idx)
                                if img_tile:
                                    tela.blit(img_tile, (base_px + x * TILE_SIZE, base_py + y * TILE_SIZE))
                                    if (
                                        (self.All_colision_debug or self.Tile_colision_debug)
                                        and not (
                                            layer.name == "camada de blocos 1"
                                            or "fundo" in layer.name
                                            or "background" in layer.name
                                        )
                                    ):
                                        original_tile_id = sala.tmx_data.get_tile_gid(x, y, layer_idx)
                                        if original_tile_id != 0:
                                            rect_c_tela = pygame.Rect(
                                                base_px + x * TILE_SIZE,
                                                base_py + y * TILE_SIZE,
                                                TILE_SIZE,
                                                TILE_SIZE,
                                            )
                                            pygame.draw.rect(tela, (255, 255, 0), rect_c_tela, 1)

                objetos_tmx = list(sala.tmx_data.objects)
                for obj_idx, obj in enumerate(objetos_tmx):
                    if obj_idx == len(objetos_tmx) - 1:
                        self.mapaGerado = True
                    if obj.type == "saida":
                        self.final = True
            else:
                for y in range(len(sala.grid)):
                    for x in range(len(sala.grid[y])):
                        tile = sala.grid[y][x]
                        if tile == 0:
                            continue
                        rect = pygame.Rect(base_px + x * TILE_SIZE, base_py + y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                        if tile == 1:
                            pygame.draw.rect(tela, COR_PAREDE, rect)
                        elif tile == 2:
                            pygame.draw.rect(tela, COR_PLATAFORMA, (rect.x, rect.y, TILE_SIZE, TILE_SIZE // 3))
                        elif tile == 3:
                            pygame.draw.rect(tela, COR_ESCADA, (rect.x + 6, rect.y, TILE_SIZE - 12, TILE_SIZE))
                        elif tile == 4:
                            pygame.draw.rect(tela, COR_INIMIGO, (rect.x + 3, rect.y + 3, TILE_SIZE - 6, TILE_SIZE - 3))
                        elif tile == 5:
                            pygame.draw.rect(tela, COR_BAU, (rect.x + 3, rect.y + 8, TILE_SIZE - 6, TILE_SIZE - 8))
                        elif tile == 6:
                            pygame.draw.rect(
                                tela,
                                COR_PORTAL,
                                (rect.x + 2, rect.y - 8, TILE_SIZE - 4, TILE_SIZE + 8),
                                border_radius=4,
                            )
                        elif tile == TILE_SAIDA:
                            COR_PORTA_SAIDA = (255, 140, 0)
                            pygame.draw.rect(
                                tela,
                                COR_PORTA_SAIDA,
                                (rect.x + 2, rect.y - 8, TILE_SIZE - 4, TILE_SIZE + 8),
                                border_radius=4,
                            )

            label = fonte.render(sala.tipo.name, True, cor_tint)
            tela.blit(label, (base_px + 14, base_py + 12))

        for portal in self.spawn_portal:
            if portal is not None:
                portal.desenhar(tela, cam_x, cam_y)

        for barreira in self.barreiras_arena_boss:
            rect_tela = pygame.Rect(
                barreira.x - cam_x,
                barreira.y - cam_y,
                barreira.width,
                barreira.height,
            )
            pygame.draw.rect(tela, (45, 22, 26), rect_tela)
            pygame.draw.rect(tela, (190, 55, 55), rect_tela, width=2)
            for offset in range(6, barreira.width - 4, 8):
                pygame.draw.line(
                    tela,
                    (140, 45, 45),
                    (rect_tela.x + offset, rect_tela.top + 2),
                    (rect_tela.x + offset, rect_tela.bottom - 2),
                    2,
                )

        if self.estatua_templo is not None and self.jogador is not None:
            perto = self.jogador.rect.colliderect(self.estatua_templo.rect.inflate(24, 16))
            self.estatua_templo.desenhar(tela, cam_x, cam_y, perto, fonte)

        for npc in self.npcs:
            if npc is not None:
                npc.desenhar(tela, cam_x, cam_y)

        for entidade in self.entidades:
            if isinstance(entidade, Player):
                entidade.draw(tela, cam_x, cam_y)
            elif isinstance(entidade, enemy.Enemy):
                entidade.draw(tela, cam_x, cam_y)

        for coletavel in self.coletaveis:
            if coletavel is not None and not coletavel.coletado:
                coletavel.draw(tela, cam_x, cam_y)

        self.particulas.desenhar(tela, cam_x, cam_y)

        for projetil in self.projeteis:
            projetil.desenhar(tela, cam_x, cam_y)

        for popup in self.popups_dano:
            popup.draw(tela, cam_x, cam_y)

        for spawn in self.spawn_enemies:
            if spawn is not None:
                spawn.draw(tela, cam_x, cam_y)

    def desenhar_minimapa(self, tela, salas, jogador, mostrar_tudo, fonte_mini):
        cores_tipo = {
            TipoSala.INICIO: COR_INICIO,
            TipoSala.COMBATE: COR_COMBATE,
            TipoSala.COMBATE_FINAL: COR_COMBATE_FINAL,
            TipoSala.TESOURO: COR_TESOURO,
            TipoSala.LOJA: COR_LOJA,
            TipoSala.SAIDA: COR_SAIDA,
        }

        painel_w, painel_h = 420, 220
        painel_x = LARGURA_TELA - painel_w - 20
        painel_y = 20

        superficie_mini = pygame.Surface((painel_w, painel_h), pygame.SRCALPHA)
        superficie_mini.fill((12, 14, 20, 225))
        pygame.draw.rect(superficie_mini, (70, 78, 100, 255), (0, 0, painel_w, painel_h), width=2, border_radius=6)

        cel_w, cel_h, espaco = 16, 8, 4
        jx, jy = jogador.sala_atual_coord()
        centro_x = painel_w // 2 - cel_w // 2
        centro_y = painel_h // 2 - cel_h // 2 + 8
        rects_portais = {}

        for (gx, gy), sala in salas.items():
            if not mostrar_tudo and not sala.descoberta:
                continue
            rx = centro_x + (gx - jx) * (cel_w + espaco)
            ry = centro_y + (gy - jy) * (cel_h + espaco)
            if rx < -cel_w or rx > painel_w or ry < 26 or ry > painel_h - 6:
                continue

            cor = cores_tipo[sala.tipo]
            if not sala.descoberta:
                cor = (cor[0] // 2, cor[1] // 2, cor[2] // 2)

            if "L" in sala.conexoes:
                pygame.draw.rect(superficie_mini, (160, 170, 190), (rx + cel_w, ry + cel_h // 2 - 2, espaco, 4))
            if "S" in sala.conexoes:
                pygame.draw.rect(superficie_mini, (160, 170, 190), (rx + cel_w // 2 - 2, ry + cel_h, 4, espaco))

            pygame.draw.rect(superficie_mini, cor, (rx, ry, cel_w, cel_h), border_radius=2)
            if self.teleporte_ativo and sala.tem_portal and (sala.descoberta or mostrar_tudo):
                pygame.draw.circle(superficie_mini, COR_PORTAL, (rx + cel_w // 2, ry + cel_h // 2), 3)
                rects_portais[(gx, gy)] = pygame.Rect(painel_x + rx - 3, painel_y + ry - 3, cel_w + 6, cel_h + 6)
            if (gx, gy) == (jx, jy):
                pygame.draw.rect(
                    superficie_mini,
                    (255, 255, 255),
                    (rx - 2, ry - 2, cel_w + 4, cel_h + 4),
                    width=1,
                    border_radius=3,
                )

        tecla_mapa = nome_controle(CONTROLES.get("minimapa", ("teclado", pygame.K_TAB)))
        superficie_mini.blit(fonte_mini.render(f"MAPA [{tecla_mapa}]", True, COR_TEXTO), (10, 8))
        tela.blit(superficie_mini, (painel_x, painel_y))
        return rects_portais

    def teletransportar_jogador(self, jogador, salas, coord_destino):
        sala = salas.get(coord_destino)
        if not sala or not sala.tem_portal or not sala.pos_portal:
            return False
        tx, ty = sala.pos_portal
        base_x = coord_destino[0] * SALA_LARGURA_TILES * TILE_SIZE
        base_y = coord_destino[1] * SALA_ALTURA_TILES * TILE_SIZE
        linha_chao = ty if sala.grid[ty][tx] > 0 else ty + 1
        jogador.rect.midbottom = (
            base_x + tx * TILE_SIZE + TILE_SIZE // 2,
            base_y + linha_chao * TILE_SIZE,
        )
        jogador.pos_x = float(jogador.rect.x)
        jogador.pos_y = float(jogador.rect.y)
        jogador.vel_x = 0
        jogador.vel_y = 0
        jogador.na_escada = False
        sala.descoberta = True

        if self.sfx is not None:
            self.sfx.tocar_portal()

        return True

    def desenhar_ui(self, screen):
        if self.em_cutscene() and self.cutscene_atual is not None:
            self.cutscene_atual.desenhar_ui(screen, self.fonte_ui)
            return

        if self.menu_templo.ativo:
            self.menu_templo.desenhar(screen, self.jogador)
            return

        if not self.Ocultar_mapa and self.jogador is not None:
            self.rects_portais = self.desenhar_minimapa(
                screen,
                self.salas,
                self.jogador,
                self.mostrar_mapa_completo,
                self.fonte_mini,
            )
        else:
            self.rects_portais = {}

        for npc in self.npcs:
            if npc is not None and hasattr(npc, "desenhar_dialogo_ui"):
                npc.desenhar_dialogo_ui(screen)

    def desenhar(self, screen, dt):
        self.screen = screen
        cam_final_x = int(self.cam_x) + self.shake_offset_x
        cam_final_y = int(self.cam_y) + self.shake_offset_y
        self.desenhar_mundo(screen, self.salas, self.jogador, cam_final_x, cam_final_y, self.fonte)
