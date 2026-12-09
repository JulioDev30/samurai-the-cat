import pygame
from Animation import Animation
from config import TILE_SIZE, COR_INIMIGO, SALA_LARGURA_TILES, SALA_ALTURA_TILES, TILES_ESPECIAIS, TILES_MEIO_SOLIDOS

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from scene import Scene
    
import spritesheet

class Enemy:
    def __init__(self, x, y):
        
        self.width = 64
        self.height = 64
        self.last_width = self.width
        self.last_height = self.height
        
        self.scale = 0.7  # Escala para reduzir o tamanho do sprite
        
        self.c_width = 40
        self.c_height = 65
        self.c_offset_x = 0
        self.c_offset_y = 0
        
        
        self.rect = pygame.Rect(x + self.c_offset_x, y + self.c_offset_y, self.c_width * self.scale, self.c_height * self.scale)

        self.pos_x = float(x)
        self.pos_y = float(y)

        self.vida = 10  # Vida inicial do inimigo
        self.cor = COR_INIMIGO  # Cor do inimigo, definida no arquivo de configuração
        
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente
        
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/sprites_inimigos/sprites_inimigo.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, self.width, self.height, self.scale)
        
        self.vivo = True  # Estado de vida do inimigo, inicialmente vivo
        
        self.anchor = spritesheet.Anchor.BOTTOM_CENTER
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)
        
        # IMPORTANTE: Atualiza pos_x e pos_y com o novo topleft calculado pela âncora
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)

        self.vel_y = 0.0
        self.gravidade = 1980.0
        self.vel_terminal = 900.5
        self.no_chao = False
        
        self.animations = {
            "idle": Animation(sprite_sheet.get_animation_frames(0, 0, self.width, self.height, 1, self.scale), frame_duration=0.1),
            "walking_left": Animation(sprite_sheet.get_flipped_animation_frames(64, 0, self.width, self.height, 2, self.scale), frame_duration=0.1),
            "walking_right": Animation(sprite_sheet.get_animation_frames(64, 0, self.width, self.height, 2, self.scale), frame_duration=0.1),
            # Adicione outras animações aqui conforme necessário
        }
        
        self.current_animation = self.animations["idle"]
        
        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)
        
        self.atk_cooldown = 1.0  # Cooldown de ataque em segundos
        self.atk_timer = 0.0  # Timer para controlar o cooldown de ataque
        self.atacou = False  # Flag para indicar se o inimigo atacou recentemente
        
    def set_sprite_and_sprite_sheet(self, sprite_sheet_path, sprite_x, sprite_y, sprite_width, sprite_height):
        sprite_sheet = spritesheet.Spritesheet(sprite_sheet_path)
        self.sprite = sprite_sheet.get_scaled_image(sprite_x, sprite_y, sprite_width, sprite_height, self.scale)
        
    def new_animations(self,Animation_dict:dict[str, Animation]):
        self.animations = Animation_dict
        self.current_animation = self.animations["idle"] # type: ignore


    def die(self):
        self.cor = (0, 255, 0)  # Muda a cor do inimigo para preto quando ele morre
        self.vivo = False  # Marca o inimigo como morto
    def take_damage(self, amount):
        if not self.vivo:
            return  # Se o inimigo já estiver morto, não faz nada
        print(f"Inimigo recebeu {amount} de dano.")
        self.vida -= amount
        if self.vida <= 0:
            self.vida = 0
            self.die()  # Chama o método de morte quando a vida chega a zero, para evitar matar o inimigo mais de uma vez
            print(self.__hash__())

    def obter_tiles_proximos(self, salas):
            sala_largura_px = SALA_LARGURA_TILES * TILE_SIZE
            sala_altura_px = SALA_ALTURA_TILES * TILE_SIZE
            
            gx_min = int((self.rect.left - TILE_SIZE) // sala_largura_px)
            gx_max = int((self.rect.right + TILE_SIZE) // sala_largura_px)
            gy_min = int((self.rect.top - TILE_SIZE) // sala_altura_px)
            gy_max = int((self.rect.bottom + TILE_SIZE) // sala_altura_px)
    
            tiles = []
            for gx in range(gx_min, gx_max + 1):
                for gy in range(gy_min, gy_max + 1):
                    sala = salas.get((gx, gy))
                    if not sala:
                        continue
                    base_x = gx * sala_largura_px
                    base_y = gy * sala_altura_px
                    tx_min = max(0, int((self.rect.left - base_x) // TILE_SIZE) - 1)
                    tx_max = min(SALA_LARGURA_TILES - 1, int((self.rect.right - base_x) // TILE_SIZE) + 1)
                    ty_min = max(0, int((self.rect.top - base_y) // TILE_SIZE) - 1)
                    ty_max = min(SALA_ALTURA_TILES - 1, int((self.rect.bottom - base_y) // TILE_SIZE) + 1)
    
                    for ty in range(ty_min, ty_max + 1):
                        for tx in range(tx_min, tx_max + 1):
                            tipo = sala.grid[ty][tx]
                            if tipo not in TILES_ESPECIAIS: 
                                if tipo not in TILES_MEIO_SOLIDOS:
                                    rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    
                                else:
                                    rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE // 2)
                                tiles.append((tipo, rect, sala, tx, ty))
            return tiles
            
    
    def atualizar(self, dt):
        if not self.vivo:
            return

        if self.scene is not None and self.scene.jogador is not None:
            salas = self.scene.salas
            largura_sala = SALA_LARGURA_TILES * TILE_SIZE
            altura_sala = SALA_ALTURA_TILES * TILE_SIZE

            # Busca tiles em qualquer area, inclusive 6 blocos abaixo.
            def tiles_na_area(area):
                encontrados = []

                gx_min = area.left // largura_sala
                gx_max = (area.right - 1) // largura_sala
                gy_min = area.top // altura_sala
                gy_max = (area.bottom - 1) // altura_sala

                for gx in range(gx_min, gx_max + 1):
                    for gy in range(gy_min, gy_max + 1):
                        sala = salas.get((gx, gy))
                        if sala is None:
                            continue

                        base_x = gx * largura_sala
                        base_y = gy * altura_sala

                        tx_min = max(
                            0, (area.left - base_x) // TILE_SIZE
                        )
                        tx_max = min(
                            SALA_LARGURA_TILES - 1,
                            (area.right - 1 - base_x) // TILE_SIZE
                        )
                        ty_min = max(
                            0, (area.top - base_y) // TILE_SIZE
                        )
                        ty_max = min(
                            SALA_ALTURA_TILES - 1,
                            (area.bottom - 1 - base_y) // TILE_SIZE
                        )

                        for ty in range(ty_min, ty_max + 1):
                            for tx in range(tx_min, tx_max + 1):
                                tipo = sala.grid[ty][tx]

                                if tipo <= 0:
                                    continue

                                if tipo in TILES_MEIO_SOLIDOS:
                                    altura_tile = TILE_SIZE // 2
                                else:
                                    altura_tile = TILE_SIZE

                                tile_rect = pygame.Rect(
                                    base_x + tx * TILE_SIZE,
                                    base_y + ty * TILE_SIZE,
                                    TILE_SIZE,
                                    altura_tile
                                )

                                if area.colliderect(tile_rect):
                                    encontrados.append(
                                        (tipo, tile_rect)
                                    )

                return encontrados

            def colide_solido(area):
                return any(
                    tipo not in TILES_MEIO_SOLIDOS
                    for tipo, _ in tiles_na_area(area)
                )

            # Verifica se existe piso logo abaixo dos pes.
            pes = pygame.Rect(
                self.rect.left,
                self.rect.bottom,
                self.rect.width,
                2
            )

            self.no_chao = (
                self.vel_y >= 0
                and any(
                    tile.top >= self.rect.bottom
                    for _, tile in tiles_na_area(pes)
                )
            )

            # 1. Define a direcao em relacao ao jogador.
            x_jogador = self.scene.jogador.rect.centerx
            x_inimigo = self.rect.centerx

            if x_jogador > x_inimigo:
                direcao_x = 1
            elif x_jogador < x_inimigo:
                direcao_x = -1
            else:
                direcao_x = 0

            velocidade = 100

            proximo_x = (
                self.pos_x + direcao_x * velocidade * dt
            )

            teste_x = self.rect.copy()
            teste_x.x = int(proximo_x)

            # 2. Detecta obstaculos na direcao do movimento.
            obstaculos = [
                tile
                for tipo, tile in tiles_na_area(teste_x)
                if tipo not in TILES_MEIO_SOLIDOS
            ]

            conseguiu_subir = False

            # Tenta subir obstaculos de ate 2 blocos.
            if obstaculos and direcao_x != 0 and self.no_chao:

                for subida in range(1, 2 * TILE_SIZE + 1):
                    candidato = teste_x.move(0, -subida)

                    # Nao pode terminar dentro de um bloco.
                    if colide_solido(candidato):
                        continue

                    # Nao pode atravessar um teto ao subir.
                    espaco_acima = pygame.Rect(
                        self.rect.x,
                        self.rect.y - subida,
                        self.rect.width,
                        subida
                    )

                    if colide_solido(espaco_acima):
                        continue

                    # Precisa haver apoio no topo do obstaculo.
                    if direcao_x > 0:
                        ponta_x = candidato.right - 1
                    else:
                        ponta_x = candidato.left

                    pe_frente = pygame.Rect(
                        ponta_x,
                        candidato.bottom,
                        1,
                        2
                    )

                    tem_apoio = any(
                        tile.top == candidato.bottom
                        for _, tile in tiles_na_area(pe_frente)
                    )

                    if not tem_apoio:
                        continue

                    # Subida instantanea, sem animacao.
                    self.rect.x = candidato.x
                    self.rect.y = candidato.y

                    self.pos_x = float(self.rect.x)
                    self.pos_y = float(self.rect.y)

                    self.vel_y = 0
                    self.no_chao = True
                    conseguiu_subir = True
                    break

            
            # 3. Travessia instantanea de vaos de ate 2 blocos.
            teleportou_vao = False

            if (
                direcao_x != 0
                and self.no_chao
                and not obstaculos
                and not conseguiu_subir
            ):
                # Sensor pequeno na frente dos pes.
                if direcao_x > 0:
                    frente_x = self.rect.right + 2
                else:
                    frente_x = self.rect.left - 5

                sensor_borda = pygame.Rect(
                    frente_x,
                    self.rect.bottom,
                    3,
                    2
                )

                # Verifica se ainda existe chao na mesma altura.
                chao_na_frente = any(
                    tile.top == self.rect.bottom
                    for _, tile in tiles_na_area(sensor_borda)
                )

                # So tenta atravessar se chegou a uma borda.
                if not chao_na_frente:

                    # Procura plataformas depois de 1 ou 2 blocos.
                    for distancia in (1, 2):

                        destino = self.rect.copy()

                        if direcao_x > 0:
                            destino.left = (
                                self.rect.right
                                + distancia * TILE_SIZE
                                + 2
                            )
                        else:
                            destino.right = (
                                self.rect.left
                                - distancia * TILE_SIZE
                                - 2
                            )

                        # Sensor para verificar o piso de chegada.
                        sensor_pouso = pygame.Rect(
                            destino.centerx - 2,
                            destino.bottom,
                            4,
                            2
                        )

                        # Procura apoio na mesma altura, respeitando
                        # o limite de 2 blocos a partir da borda.
                        piso_destino = []

                        for tipo, tile in tiles_na_area(sensor_pouso):
                            if tile.top != destino.bottom:
                                continue

                            if direcao_x > 0:
                                distancia_piso = (
                                    tile.left - self.rect.right
                                )
                            else:
                                distancia_piso = (
                                    self.rect.left - tile.right
                                )

                            if 0 <= distancia_piso <= 2 * TILE_SIZE + 4:
                                piso_destino.append(tile)

                        if not piso_destino:
                            continue

                        # Nao permite atravessar paredes.
                        inicio_x = min(
                            self.rect.left, destino.left
                        )
                        final_x = max(
                            self.rect.right, destino.right
                        )

                        corredor = pygame.Rect(
                            inicio_x,
                            self.rect.top,
                            final_x - inicio_x,
                            self.rect.height
                        )

                        if colide_solido(corredor):
                            continue

                        # Teleporta para a plataforma de chegada.
                        self.rect.topleft = destino.topleft

                        # Sincroniza as posicoes reais.
                        self.pos_x = float(self.rect.x)
                        self.pos_y = float(self.rect.y)

                        self.vel_y = 0
                        self.no_chao = True

                        teleportou_vao = True
                        break


            # 3. Sensor de precipicios e movimento horizontal.
            if not conseguiu_subir and not teleportou_vao:

                if (
                    direcao_x != 0
                    and self.no_chao
                    and not obstaculos
                ):
                    if direcao_x > 0:
                        sensor_x = self.rect.right + 2
                    else:
                        sensor_x = self.rect.left - 5

                    # Procura um piso ate 6 blocos abaixo.
                    sensor = pygame.Rect(
                        sensor_x,
                        self.rect.bottom,
                        3,
                        6 * TILE_SIZE + 1
                    )

                    tem_piso = any(
                        self.rect.bottom <= tile.top
                        <= self.rect.bottom + 6 * TILE_SIZE
                        for _, tile in tiles_na_area(sensor)
                    )

                    if not tem_piso:
                        direcao_x = 0

                if direcao_x != 0 and obstaculos:
                    # Parede alta: bloqueia o movimento.
                    self.rect.x = teste_x.x

                    for tile in obstaculos:
                        if direcao_x > 0:
                            self.rect.right = min(
                                self.rect.right,
                                tile.left
                            )
                        else:
                            self.rect.left = max(
                                self.rect.left,
                                tile.right
                            )

                    self.pos_x = float(self.rect.x)

                elif direcao_x != 0:
                    # Movimento horizontal normal.
                    self.pos_x += (
                        direcao_x * velocidade * dt
                    )
                    self.rect.x = int(self.pos_x)

            # 4. Gravidade.
            self.vel_y = min(
                self.vel_y + self.gravidade * dt,
                self.vel_terminal
            )

            fundo_anterior = self.rect.bottom
            topo_anterior = self.rect.top

            self.pos_y += self.vel_y * dt
            self.rect.y = int(self.pos_y)

            self.no_chao = False

            # 5. Colisao vertical.
            for tipo, tile in tiles_na_area(self.rect):

                if (
                    self.vel_y > 0
                    and fundo_anterior <= tile.top
                ):
                    # Caiu sobre uma superficie.
                    self.rect.bottom = tile.top
                    self.pos_y = float(self.rect.y)
                    self.vel_y = 0
                    self.no_chao = True

                elif (
                    self.vel_y < 0
                    and tipo not in TILES_MEIO_SOLIDOS
                    and topo_anterior >= tile.bottom
                ):
                    # Bateu a cabeca no teto.
                    self.rect.top = tile.bottom
                    self.pos_y = float(self.rect.y)
                    self.vel_y = 0

            # Mantem o estado do chao estavel entre frames.
            if not self.no_chao and self.vel_y >= 0:
                pes = pygame.Rect(
                    self.rect.left,
                    self.rect.bottom,
                    self.rect.width,
                    2
                )

                self.no_chao = any(
                    tile.top >= self.rect.bottom
                    for _, tile in tiles_na_area(pes)
                )

        # 6. Sistema de ataque original.
        if self.atk_timer > 0:
            self.atk_timer -= dt

        if self.atk_timer <= 0 and not self.atacou:
            self.atacou = True
            self.atk_timer = self.atk_cooldown

        if self.scene:
            for entidade in self.scene.entidades:
                if (
                    entidade is not self
                    and not isinstance(entidade, Enemy)
                    and self.rect.colliderect(entidade.rect)
                ):
                    if (
                        hasattr(entidade, "take_damage")
                        and self.atacou
                    ):
                        entidade.take_damage(10)

                        print(
                            f"Inimigo {self.__hash__()} "
                            f"atacou a entidade "
                            f"{entidade.__hash__()}."
                        )

                        self.atacou = False
        else:
            print("Cena não definida para o inimigo.")

        # 7. Atualizacao visual original.
        self.image_rect = spritesheet.align_image_to_collision(
            self.sprite,
            self.rect,
            self.anchor,
            (self.c_offset_x, self.c_offset_y)
        )

        self.current_animation.update(dt)
        self.sprite = (
            self.current_animation.get_current_frame()
        )
 
        
    def draw(self, tela, cam_x = 0, cam_y = 0):
        if not self.vivo:
            return  # Se o inimigo estiver morto, não desenha nada
        # Calcula a posição visual na tela aplicando o deslocamento da câmera
        rect_img_tela = pygame.Rect(
            self.image_rect.x - cam_x, 
            self.image_rect.y - cam_y, 
            self.image_rect.width, 
            self.image_rect.height
        )
        tela.blit(self.sprite, rect_img_tela)
        if not self.scene:
            return  # Se a cena não estiver definida, não faz nada
        if self.scene.All_colision_debug or self.scene.Entities_colision_debug:
            rect_c_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
            pygame.draw.rect(tela, (255, 0, 0), rect_c_tela, 1)