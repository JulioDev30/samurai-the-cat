from coletaveis.coletavel import Coletavel
from coletaveis.moeda import Moeda
from coletaveis.nigiri import Nigiri
from coletaveis.manekiNeko import ManekiNeko
from coletaveis.bau import Bau
from coletaveis.tocha import Tocha
from cutscene import Cutscene
import pygame
import mapa
from config import *
from sala import TipoSala
import random
from spawn import SpawnPoint
from portal import Portal
from npc import NPC

import enemy
from player import Player


class Scene:
    def __init__(self, salas, sfx=None):
        self.salas = salas
        self.sfx = sfx
        self.screen = None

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

        self.cutscene_atual: Cutscene | None = None

        self.final = False
        self.morte = False

        self.mapaGerado = False
        self.deadzone_w = 50
        self.deadzone_h = 150

        self.All_colision_debug = False
        self.Entities_colision_debug = False
        self.Coletables_colision_debug = False
        self.Tile_colision_debug = False
        self.Infinite_jump_debug = False
        self.Imortal_debug = False
        self.Ocultar_mapa = False
        self.Enquadrar_camera_Sala = True

        self.shader_ativo = True
        self.intensidade_shader = 1.0

        self._gerar_objetos_tmx()

    def iniciar_cutscene(self, cutscene: Cutscene):
        if self.jogador is None:
            return
        self.cutscene_atual = cutscene
        self.cutscene_atual.iniciar(self.jogador)

    def em_cutscene(self) -> bool:
        return self.cutscene_atual is not None and self.cutscene_atual.ativa

    def encaixar_jogador_no_chao(self, margem_tiles: int = 4):
        if self.jogador is None:
            return

        coord = self.jogador.sala_atual_coord()
        sala = self.salas.get(coord)
        if sala is None:
            return

        base_x = coord[0] * SALA_LARGURA_TILES * TILE_SIZE
        base_y = coord[1] * SALA_ALTURA_TILES * TILE_SIZE

        # Coluna central do jogador em tiles locais da sala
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
                # 1 = parede, 2 = plataforma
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


    # def update_camera(self):
    #     if self.jogador is None:
    #         return
    #     sala_w_px = SALA_LARGURA_TILES * TILE_SIZE
    #     sala_h_px = SALA_ALTURA_TILES * TILE_SIZE

    #     centro_cam_x = self.cam_x + LARGURA_TELA // 2
    #     centro_cam_y = self.cam_y + ALTURA_TELA // 2

    #     diff_x = self.jogador.rect.centerx - centro_cam_x
    #     diff_y = self.jogador.rect.centery - centro_cam_y

    #     meia_dz_w = self.deadzone_w // 2
    #     meia_dz_h = self.deadzone_h // 2

    #     if diff_x > meia_dz_w:
    #         centro_cam_x = self.jogador.rect.centerx - meia_dz_w
    #     elif diff_x < -meia_dz_w:
    #         centro_cam_x = self.jogador.rect.centerx + meia_dz_w

    #     if diff_y > meia_dz_h:
    #         centro_cam_y = self.jogador.rect.centery - meia_dz_h
    #     elif diff_y < -meia_dz_h:
    #         centro_cam_y = self.jogador.rect.centery + meia_dz_h

    #     alvo_cam_x = centro_cam_x - LARGURA_TELA // 2
    #     alvo_cam_y = centro_cam_y - ALTURA_TELA // 2

    #     self.cam_x += (alvo_cam_x - self.cam_x) * 0.12
    #     self.cam_y += (alvo_cam_y - self.cam_y) * 0.12

    #     coord_atual = self.jogador.sala_atual_coord()

    #     if coord_atual in self.salas and self.Enquadrar_camera_Sala:
    #         base_x = coord_atual[0] * SALA_LARGURA_TILES * TILE_SIZE
    #         base_y = coord_atual[1] * SALA_ALTURA_TILES * TILE_SIZE

    #         min_cam_x = base_x
    #         max_cam_x = base_x + sala_w_px - LARGURA_TELA
    #         min_cam_y = base_y
    #         max_cam_y = base_y + sala_h_px - ALTURA_TELA

    #         self.cam_x = max(min(self.cam_x, max_cam_x), min_cam_x)
    #         self.cam_y = max(min(self.cam_y, max_cam_y), min_cam_y)
    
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

        self.spawn_portal.clear()
        self.spawn_enemies.clear()
        self.npcs.clear()
        self.coletaveis.clear()
        self.cutscene_atual = None
        self.entidades = [self.jogador] if self.jogador else []
        self.mapaGerado = False
        self.final = False
        self._gerar_objetos_tmx()

    def Keyboard(self):
        if self.jogador is None or self.em_cutscene():
            return

        if self.keydown == pygame.K_m:
            self.mostrar_mapa_completo = not self.mostrar_mapa_completo
        elif self.keydown == pygame.K_r:
            from sala import GeradorMapaDeadCells

            print(f"[INFO] A reiniciar o mapa da Fase {mapa.fase}...")
            gerador = GeradorMapaDeadCells(fase_alvo=mapa.fase)
            self.salas = gerador.gerar()
            self._reiniciar_estado_cena()
        if pygame.key.get_mods() & pygame.KMOD_SHIFT:
            if self.keydown == pygame.K_c:
                self.Coletables_colision_debug = not self.Coletables_colision_debug
            elif self.keydown == pygame.K_p:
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
        if self.mouseDown == 1:
            if self.window_moved:
                print("Window moved, ignoring mouse click.")
            else:
                for coord_sala, rect_portal in self.rects_portais.items():
                    if rect_portal.collidepoint(pygame.mouse.get_pos()):
                        if self.teletransportar_jogador(self.jogador, self.salas, coord_sala):
                            #self.cam_x = self.jogador.rect.centerx - LARGURA_TELA // 2
                            #self.cam_y = self.jogador.rect.centery - ALTURA_TELA // 2
                            self.update_camera(imediato=True)
                        break

    def atualizar(self, dt):
        if self.jogador is None:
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
                if not self.em_cutscene():
                    npc.atualizar(dt)

        for entidade in self.entidades:
            if hasattr(entidade, "scene"):
                if entidade.scene is None or entidade.scene != self:
                    entidade.scene = self
            if isinstance(entidade, Player):
                entidade.atualizar(dt)
            elif hasattr(entidade, "atualizar"):
                entidade.atualizar(dt)

        for coletavel in self.coletaveis:
            if coletavel is not None:
                if hasattr(coletavel, "scene"):
                    if coletavel.scene is None or coletavel.scene != self:
                        coletavel.scene = self
                if not self.em_cutscene():
                    coletavel.atualizar(dt)

        self.jogador.keydown = None if self.em_cutscene() else self.keydown
        self.jogador.mouseDown = 0 if self.em_cutscene() else self.mouseDown

        self.Keyboard()

        self.update_camera()

        self.keydown = None
        self.mouseDown = 0

        if not self.em_cutscene():
            coord_atual = self.jogador.sala_atual_coord()
            sala_atual = self.salas.get(coord_atual)

            if sala_atual and sala_atual.tipo == TipoSala.SAIDA:
                teclas_interacao = pygame.key.get_pressed()
                interagindo = teclas_interacao[pygame.K_e] or teclas_interacao[pygame.K_w]

                if interagindo:
                    for portal in self.spawn_portal:
                        if portal is not None and portal.tipo == "saida" and self.jogador.rect.colliderect(portal.rect):
                            print("[INFO] Jogador ativou o portal de saída! Avançando para a próxima fase...")
                            self.avancar_proxima_fase()
                            if self.sfx is not None:
                              self.sfx.tocar_portal()
                            return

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
        self.spawn_enemies.clear()
        self.spawn_portal.clear()
        self.npcs.clear()
        self.coletaveis.clear()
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
                    portal = Portal(px, py, largura_portal, altura_portal, tipo="saida")
                    portal.scene = self
                    self.spawn_portal.append(portal)
                continue

            portal_encontrado_na_sala = False

            for obj in sala.tmx_data.objects:
                x_mundo = obj.x + base_x
                y_mundo = obj.y + base_y

                if obj.type == "enemy":
                    spawn = SpawnPoint(x_mundo, y_mundo)
                    spawn.scene = self
                    self.spawn_enemies.append(spawn)

                elif obj.type == "spawn" and sala.tipo == TipoSala.INICIO:
                    spawn_jogador = (x_mundo, y_mundo)

                elif sala.tipo == TipoSala.SAIDA and (obj.type == "portal" or obj.name == "portal"):
                    portal = Portal(x_mundo, y_mundo, largura_portal, altura_portal, tipo="saida")
                    portal.scene = self
                    self.spawn_portal.append(portal)
                    portal_encontrado_na_sala = True

                elif obj.type == "coletavel":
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

                elif obj.type == "npc":
                    props = getattr(obj, "properties", None) or {}
                    arquivo_fala = props.get("arquivo") or props.get("fala")

                    if not arquivo_fala:
                        if sala.tipo == TipoSala.LOJA:
                            indice_loja = random.randint(1, 1)
                            arquivo_fala = f"loja_fase{mapa.fase}_{indice_loja}.json"
                        else:
                            arquivo_fala = "tutorial_vila.json"

                    caminho_sprite = props.get("sprite")
                    npc_obj = NPC(x_mundo, y_mundo, arquivo_fala, sprite_path=caminho_sprite)
                    npc_obj.scene = self
                    self.npcs.append(npc_obj)

                if obj.type == "saida":
                    self.final = True

            if sala.tipo == TipoSala.SAIDA and not portal_encontrado_na_sala:
                if sala.pos_portal:
                    tx, ty = sala.pos_portal
                    px = base_x + tx * TILE_SIZE
                    py = base_y + (ty - 2) * TILE_SIZE
                else:
                    px = base_x + (SALA_LARGURA_TILES // 2) * TILE_SIZE
                    py = base_y + (SALA_ALTURA_TILES - 4) * TILE_SIZE
                portal = Portal(px, py, largura_portal, altura_portal, tipo="saida")
                portal.scene = self
                self.spawn_portal.append(portal)

        if spawn_jogador is not None:
            self.spawn_x, self.spawn_y = spawn_jogador

        if self.jogador is not None:
            self.jogador.resetar_posicao(self.spawn_x, self.spawn_y)
            self.encaixar_jogador_no_chao()
            self.update_camera(imediato=True)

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

            if (base_px + SALA_LARGURA_TILES * TILE_SIZE < 0 or base_px > LARGURA_TELA or
                    base_py + SALA_ALTURA_TILES * TILE_SIZE < 0 or base_py > ALTURA_TELA):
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
                                    if (self.All_colision_debug or self.Tile_colision_debug) and not (layer.name == "camada de blocos 1" or "fundo" in layer.name or "background" in layer.name):
                                        original_tile_id = sala.tmx_data.get_tile_gid(x, y, layer_idx)
                                        if original_tile_id != 0:
                                            rect_c_tela = pygame.Rect(base_px + x * TILE_SIZE, base_py + y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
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
                            pygame.draw.rect(tela, COR_PORTAL, (rect.x + 2, rect.y - 8, TILE_SIZE - 4, TILE_SIZE + 8), border_radius=4)
                        elif tile == TILE_SAIDA:
                            COR_PORTA_SAIDA = (255, 140, 0)
                            pygame.draw.rect(tela, COR_PORTA_SAIDA, (rect.x + 2, rect.y - 8, TILE_SIZE - 4, TILE_SIZE + 8), border_radius=4)

            label = fonte.render(sala.tipo.name, True, cor_tint)
            tela.blit(label, (base_px + 14, base_py + 12))

        for portal in self.spawn_portal:
            if portal is not None:
                portal.desenhar(tela, cam_x, cam_y)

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
            if sala.tem_portal and (sala.descoberta or mostrar_tudo):
                pygame.draw.circle(superficie_mini, COR_PORTAL, (rx + cel_w // 2, ry + cel_h // 2), 3)
                rects_portais[(gx, gy)] = pygame.Rect(painel_x + rx - 3, painel_y + ry - 3, cel_w + 6, cel_h + 6)
            if (gx, gy) == (jx, jy):
                pygame.draw.rect(superficie_mini, (255, 255, 255), (rx - 2, ry - 2, cel_w + 4, cel_h + 4), width=1, border_radius=3)

        superficie_mini.blit(fonte_mini.render("MAPA COMPLETO [M] | CLIQUE P/ TELEPORTAR", True, COR_TEXTO), (10, 8))
        tela.blit(superficie_mini, (painel_x, painel_y))
        return rects_portais

    def teletransportar_jogador(self, jogador, salas, coord_destino):
        sala = salas.get(coord_destino)
        if not sala or not sala.tem_portal or not sala.pos_portal:
            return False
        tx, ty = sala.pos_portal
        base_x = coord_destino[0] * SALA_LARGURA_TILES * TILE_SIZE
        base_y = coord_destino[1] * SALA_ALTURA_TILES * TILE_SIZE
        jogador.pos_x = base_x + tx * TILE_SIZE + TILE_SIZE // 2
        jogador.pos_y = base_y + (ty + 1) * TILE_SIZE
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

        if not self.Ocultar_mapa and self.jogador is not None:
            self.rects_portais = self.desenhar_minimapa(
                screen,
                self.salas,
                self.jogador,
                self.mostrar_mapa_completo,
                self.fonte_mini,
            )

        for npc in self.npcs:
            if npc is not None and hasattr(npc, "desenhar_dialogo_ui"):
                npc.desenhar_dialogo_ui(screen)

    def desenhar(self, screen, dt):
        self.screen = screen
        self.desenhar_mundo(screen, self.salas, self.jogador, int(self.cam_x), int(self.cam_y), self.fonte)
