from enum import Enum
import os
import pygame
import mapa
from arte_e_animacao.Animation import Animation
from config import TILE_SIZE, COR_INIMIGO
from drops import gerar_drop
from typing import TYPE_CHECKING
from combat.sword import Sword

if TYPE_CHECKING:
    from scene import Scene

import arte_e_animacao.spritesheet as spritesheet
from colisao import obter_tiles_proximos
from config import TILE_SIZE, COR_INIMIGO, SALA_LARGURA_TILES, SALA_ALTURA_TILES


SPRITE_INIMIGO_PADRAO = "assets/sprites/sprites_inimigos/sprites_inimigo.png"

CONFIG_INIMIGOS_FASE = {
    1: {
        "sprite": SPRITE_INIMIGO_PADRAO,
        "vida": 60,
        "dano": 10,
        "atk_cooldown": 1.0,
        "anims":{
            "idle": {
                "sprite_sheet": SPRITE_INIMIGO_PADRAO,
                "pos_size": (0, 0, 64, 64),
                "quantity": 1,
                "flip": False,
                "loop": True,
            },
            "walking_left": {
                "sprite_sheet": SPRITE_INIMIGO_PADRAO,
                "pos_size": (64, 0, 64, 64),
                "quantity": 2,
                "flip": True,
                "loop": True,
            },
            "walking_right": {
                "sprite_sheet": SPRITE_INIMIGO_PADRAO,
                "pos_size": (64, 0, 64, 64),
                "quantity": 2,
                "flip": False,
                "loop": True,
            },
            "attacking_left": {
                "sprite_sheet": SPRITE_INIMIGO_PADRAO,
                "pos_size": (0, 64, 64, 64),
                "quantity": 3,
                "flip": True,
                "loop": False,
            },
            "attacking_right": {
                "sprite_sheet": SPRITE_INIMIGO_PADRAO,
                "pos_size": (0, 64, 64, 64),
                "quantity": 3,
                "flip": False,
                "loop": False,
            },
        }
    },
    2: {
        "sprite": "assets/sprites/sprites_inimigos/sprites_inimigo_fase_2.png",
        "vida": 80,
        "dano": 20,
        "atk_cooldown": 1.5,
        "anims":{
            "idle": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites_inimigo_fase_2.png",
                "pos_size": (0, 0, 64, 64),
                "quantity": 1,
                "flip": False,
                "loop": True,
            },
            "walking_left": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites_inimigo_fase_2.png",
                "pos_size": (64, 0, 64, 64),
                "quantity": 4,
                "flip": True,
                "loop": True,
            },
            "walking_right": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites_inimigo_fase_2.png",
                "pos_size": (64, 0, 64, 64),
                "quantity": 4,
                "flip": False,
                "loop": True,
            },
            "attacking_left": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites_inimigo_fase_2.png",
                "pos_size": (0, 128, 64, 64),
                "quantity": 5,
                "flip": True,
                "loop": False,
            },
            "attacking_right": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites_inimigo_fase_2.png",
                "pos_size": (0, 128, 64, 64),
                "quantity": 5,
                "flip": False,
                "loop": False,
            },
        }
    },
    3: {
        "sprite": "assets/sprites/sprites_inimigos/sprites byte fase 3 1.png",
        "vida": 100,
        "dano": 30,
        "atk_cooldown": 0.70,
        "anims":{
            "idle": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites byte fase 3 1.png",
                "pos_size": (0, 0, 96, 96),
                "quantity": 1,
                "flip": False,
                "loop": True,
            },
            "walking_left": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites byte fase 3 1.png",
                "pos_size": (0, 0, 96, 96),
                "quantity": 2,
                "flip": True,
                "loop": True,
            },
            "walking_right": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites byte fase 3 1.png",
                "pos_size": (0, 0, 96, 96),
                "quantity": 2,
                "flip": False,
                "loop": True,
            },
            "attacking_left": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites byte fase 3 1.png",
                "pos_size": (0, 96, 96, 96),
                "quantity": 2,
                "flip": True,
                "loop": False,
            },
            "attacking_right": {
                "sprite_sheet": "assets/sprites/sprites_inimigos/sprites byte fase 3 1.png",
                "pos_size": (0, 96, 96, 96),
                "quantity": 2,
                "flip": False,
                "loop": False,
            },
        }
    },
}


class EnemyState(Enum):
    IDLE = 1
    WALKING = 2
    ATTACKING = 3
    HEALING = 4
    DEAD = 5


class Enemy:
    def __init__(self, x, y, fase_alvo: int | None = None):
        fase_atual = fase_alvo if fase_alvo is not None else mapa.fase
        cfg = CONFIG_INIMIGOS_FASE.get(fase_atual, CONFIG_INIMIGOS_FASE[1])

        self.width = 64
        self.height = 64
        self.last_width = self.width
        self.last_height = self.height

        self.scale = 0.7

        self.c_width = 40
        self.c_height = 65
        self.c_offset_x = 0
        self.c_offset_y = 0

        self.rect = pygame.Rect(
            x + self.c_offset_x,
            y + self.c_offset_y,
            self.c_width * self.scale,
            self.c_height * self.scale,
        )

        self.speed = 100.0
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.pos_x = float(x)
        self.pos_y = float(y)

        self.last_dir_x = 1

        self.gravidade = 1980.0
        self.vel_terminal = 900.5

        self.vida = cfg["vida"]
        self.vida_maxima = cfg["vida"]
        self.dano = cfg["dano"]
        self.cor = COR_INIMIGO

        self.scene: Scene | None = None

        self.vivo = True

        self.anchor = spritesheet.Anchor.BOTTOM_CENTER
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)

        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        self.estado = EnemyState.IDLE

        self.sword = Sword(self, x, y, self.c_width - 30, self.c_height, 0.4)
        self.sword.damage["Player"] = self.dano

        cfg_visual = cfg if os.path.isfile(cfg["sprite"]) else CONFIG_INIMIGOS_FASE[1]
        folhas = {}
        self.animations = {}
        for anim_name, anim_data in cfg_visual["anims"].items():
            caminho = anim_data["sprite_sheet"]
            if caminho not in folhas:
                folhas[caminho] = spritesheet.Spritesheet(caminho)
            folha = folhas[caminho]
            quantity = anim_data.get("quantity", 1)
            scale = anim_data.get("scale", self.scale)
            loop = anim_data.get("loop", True)
            extrair_frames = (
                folha.get_flipped_animation_frames if anim_data.get("flip") else folha.get_animation_frames
            )
            frames = extrair_frames(*anim_data["pos_size"], quantity, scale)
            frame_duration = self.sword.duracao / quantity if anim_name.startswith("attacking_") else 0.1
            self.animations[anim_name] = Animation(frames, frame_duration=frame_duration, loop=loop)

        self.current_animation = self.animations["idle"]
        self.sprite = self.current_animation.get_current_frame()
        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)

        self.atk_cooldown = cfg["atk_cooldown"]
        self.atk_timer = 0.0
        self.atacou = False

        self.raio_perceguicao = 320
        self.perto = False
        self.distancia_parada = 30

        self.atacando = False

    def set_sprite_and_sprite_sheet(self, sprite_sheet_path, sprite_x, sprite_y, sprite_width, sprite_height):
        sprite_sheet = spritesheet.Spritesheet(sprite_sheet_path)
        self.sprite = sprite_sheet.get_scaled_image(sprite_x, sprite_y, sprite_width, sprite_height, self.scale)

    def new_animations(self, Animation_dict: dict[str, Animation]):
        self.animations = Animation_dict
        self._mudar_estado(self.estado)

    def _mudar_estado(self, estado):
        direcao = "left" if self.last_dir_x < 0 else "right"
        match estado:
            case EnemyState.WALKING:
                nome = f"walking_{direcao}"
            case EnemyState.ATTACKING:
                nome = f"attacking_{direcao}"
            case EnemyState.HEALING:
                nome = f"healing_{direcao}"
            case _:
                nome = "idle"

        animacao = self.animations.get(nome, self.animations["idle"])
        if estado != self.estado or animacao is not self.current_animation:
            self.estado = estado
            self.current_animation = animacao
            animacao.reset()

    def iniciar_cura(self):
        if not self.vivo or self.sword.ativo or self.estado is EnemyState.HEALING:
            return False

        direcao = "left" if self.last_dir_x < 0 else "right"
        if f"healing_{direcao}" not in self.animations:
            return False

        self._mudar_estado(EnemyState.HEALING)
        return True

    def curar(self):
        #nao chame esta funcao diretamente Rafael
        #use o iniciar_cura() ele chama essa funcao automaticamente
        pass

    def die(self):
        self.cor = (0, 255, 0)
        self.vivo = False
        self.estado = EnemyState.DEAD
        gerar_drop(self.scene, self.rect.centerx, self.rect.centery)

    def take_damage(self, amount, critico: bool = False) -> bool:
        if amount <= 0 or not self.vivo:
            return False
        print(f"Inimigo recebeu {amount} de dano.")
        self.vida -= amount

        if self.scene:
            self.scene.criar_popup_dano(
                self.rect.centerx,
                self.rect.top,
                int(amount),
                critico=critico,
            )

        if self.vida <= 0:
            self.vida = 0
            self.die()
            print(self.__hash__())

        return True

    def sala_atual_coord(self):
        sala_largura_px = SALA_LARGURA_TILES * TILE_SIZE
        sala_altura_px = SALA_ALTURA_TILES * TILE_SIZE
        return (
            int(self.rect.centerx // sala_largura_px),
            int(self.rect.centery // sala_altura_px),
        )
    
    def atualizar(self, dt):
        if not self.vivo:
            return

        if not self.scene or not self.scene.jogador:
            return

        self.sword.others = self.scene.entidades  # type: ignore
        self.sword.atualizar(dt)
        self.current_animation.update(dt)

        em_cura = self.estado is EnemyState.HEALING
        pode_agir = not em_cura and not self.sword.ativo
        distancia_x = self.scene.jogador.rect.centerx - self.rect.centerx
        distancia_y = self.scene.jogador.rect.centery - self.rect.centery

        self.perto = (
            abs(distancia_x) <= self.raio_perceguicao
            and abs(distancia_y) <= self.raio_perceguicao
        )
        self.vel_x = 0.0
        if pode_agir and self.perto and distancia_x != 0:
            self.last_dir_x = -1 if distancia_x < 0 else 1

            if abs(distancia_x) > self.distancia_parada:
                self.vel_x = self.speed * self.last_dir_x

        tiles = obter_tiles_proximos(self, self.scene.salas)
        chao = [
            tile_rect
            for tipo, tile_rect, sala, _, _ in tiles
            if tipo > 0 and (tipo not in sala.tiles_especiais["todos"] or tipo in sala.tiles_especiais["espinho"])
        ]

        pe_y = self.rect.bottom
        proximo_centro_x = int(self.pos_x + self.vel_x * dt) + self.rect.width // 2

        tem_apoio = any(
            tile.top == pe_y
            and tile.left < self.rect.right
            and tile.right > self.rect.left
            for tile in chao
        )
        tem_apoio_no_proximo_passo = any(
            tile.top == pe_y and tile.left <= proximo_centro_x < tile.right
            for tile in chao
        )

        if self.vel_x != 0 and tem_apoio and not tem_apoio_no_proximo_passo:
            self.vel_x = 0.0

        pos_x_anterior = self.pos_x
        self.pos_x += self.vel_x * dt
        self.rect.x = int(self.pos_x)
        assert self.scene is not None
        tiles = obter_tiles_proximos(self, self.scene.salas)

        for tipo, tile_rect, sala, tx, ty in tiles:
            T_especiais = sala.tiles_especiais
            if tipo > 0 and (tipo not in T_especiais["todos"] or tipo in T_especiais["espinho"]) and self.rect.colliderect(tile_rect):
                if self.vel_x > 0:
                    self.rect.right = tile_rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile_rect.right
                self.pos_x = float(self.rect.x)

        self.vel_y = min(self.vel_y + self.gravidade * dt, self.vel_terminal)
        self.pos_y += self.vel_y * dt
        self.rect.y = int(self.pos_y)
        for tipo, tile_rect, sala, tx, ty in tiles:
            T_especiais = sala.tiles_especiais
            if tipo > 0 and tipo not in T_especiais["todos"] and self.rect.colliderect(tile_rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile_rect.top
                elif self.vel_y < 0:
                    self.rect.top = tile_rect.bottom
                self.pos_y = float(self.rect.y)

        if abs(distancia_x) <= self.distancia_parada and abs(distancia_y) <= self.distancia_parada:
            self.atk_timer = max(0.0, self.atk_timer - dt)
            if self.atk_timer == 0 and pode_agir:
                self.atk_timer = self.atk_cooldown
                self.sword.Atk()
                if self.scene.sfx:
                    self.scene.sfx.tocar_espada()

        if em_cura:
            if self.current_animation.finished:
                self._mudar_estado(EnemyState.IDLE)
                self.curar()
        elif self.sword.ativo:
            self._mudar_estado(EnemyState.ATTACKING)
        elif (self.pos_x - pos_x_anterior) * self.vel_x > 0:
            self._mudar_estado(EnemyState.WALKING)
        else:
            self._mudar_estado(EnemyState.IDLE)

        self.sprite = self.current_animation.get_current_frame()
        self.image_rect = spritesheet.align_image_to_collision(
            self.sprite,
            self.rect,
            self.anchor,
            (self.c_offset_x, self.c_offset_y),
        )

    def draw(self, tela, cam_x=0, cam_y=0):
        if not self.vivo:
            return
        rect_img_tela = pygame.Rect(
            self.image_rect.x - cam_x,
            self.image_rect.y - cam_y,
            self.image_rect.width,
            self.image_rect.height,
        )
        tela.blit(self.sprite, rect_img_tela)
        if not self.scene:
            return
        if self.scene.All_colision_debug or self.scene.Entities_colision_debug:
            rect_c_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
            pygame.draw.rect(tela, (255, 0, 0), rect_c_tela, 1)
