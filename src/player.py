import pygame
from config import *
from config import SALA_LARGURA_TILES, SALA_ALTURA_TILES, TILE_SIZE
from particulas import SistemaParticulas
from enum import Enum
from typing import TYPE_CHECKING
from upgrades import GerenciadorUpgrades
from arte_e_animacao.Animation import Animation

if TYPE_CHECKING:
    from scene import Scene

from combat.sword import Sword
import colisao
import arte_e_animacao.spritesheet as spritesheet


class PlayerStates(Enum):
    IDLE         = 0
    INIT_WALKING = 1
    WALKING      = 2
    RUNNING      = 3
    DAMAGED      = 4
    ATTACKING    = 5
    JUMPING      = 6
    FALLING      = 7
    CLIMBING     = 8
    HEALING      = 9
    DIED         = 10


class Player:
    def __init__(self, x, y):
        self.vida_maxima = 100
        self.vida = 100
        self.vivo: bool = True
        self.invencivel: bool = False
        self.timer_invencivel: float = 0.0
        self.duracao_invencivel: float = 0.6
        self.bonus_dano = 0
        self.moedas = 0
        self.multiplicador_moedas = 1
        self.manekinekos = 0
        self.nigiris = 0
        self.tem_tocha = False
        self.aneis = []
        self.width = 64
        self.width_atk = 76
        self.height = 85
        self.height_atk = 85
        self.last_width = self.width
        self.last_height = self.height

        # Configuração de dash
        self.dash_velocidade = 700.0
        self.dash_duracao = 0.11
        self.dash_cooldown = 0.50
        self.dash_timer = 0.0
        self.dash_cooldown_timer = 0.0
        self.dash_dir = 1
        self.dando_dash = False
        self.pode_dash_ar = True
        self.rastros_dash = []

        # Configuração de knockback
        self.knockback_vel_x = 0.0
        self.knockback_timer = 0.0
        self.knockback_duracao = 0.22

        self.scale = 0.7

        # Upgrades do Templo
        self.upgrades = GerenciadorUpgrades()
        self.raio_ima = 0
        self.roubo_vida_valor = 0
        self.ataque_relampago_nivel = 0
        self.cooldown_relampago_max = 2.6
        self.cooldown_relampago = 0.0
        self.totens_imortalidade = 0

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

        self.pos_x = float(x)
        self.pos_y = float(y)

        self.vel_x = 0.0
        self.vel_y = 0.0
        self.last_dir_x = 1

        self.velocidade = 300

        self.forca_pulo = -690.0
        self.gravidade = 1980.0
        self.vel_terminal = 900.5
        self.vel_escada = 270.0

        self.no_chao = False
        self.pulos_restantes = 2
        self.pulos_restantes_max = 2

        self.na_escada = False
        self.baus_coletados = 0
        self.estado = PlayerStates.IDLE

        self.keydown = None
        self.mouseDown = 0

        # Cutscene
        self.em_cutscene = False
        self.dir_cutscene = 0

        self.scene: Scene | None = None

        sprite_sheet = spritesheet.Spritesheet("assets/sprites/player/spritesheet_meowsashi.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, self.width, self.height, self.scale)
        sprite_sheet_atk = spritesheet.Spritesheet("assets/sprites/player/spritesheet_meowsashi_atk.png")
        sprite_sheet_escada = spritesheet.Spritesheet("assets/sprites/player/spritesheet_meowsashi_escada.png")
        sprite_sheet_idle_cura = spritesheet.Spritesheet("assets/sprites/player/spritesheet_meowsashi_2.png")

        self.anchor = spritesheet.Anchor.BOTTOM_CENTER
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)

        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)

        self.animations = {
            "idle": Animation(sprite_sheet.get_animation_frames(0, 0, self.width, self.height, 1, self.scale), frame_duration=0.1),
            "idle_left": Animation(sprite_sheet_idle_cura.get_flipped_animation_frames(0, 208, 150, 208, 3, 0.24), frame_duration=0.1),
            "idle_right": Animation(sprite_sheet_idle_cura.get_animation_frames(0, 208, 150, 208, 3, 0.24), frame_duration=0.1),
            "init_walking_left": Animation(sprite_sheet.get_flipped_animation_frames(64, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            "walking_left": Animation(sprite_sheet.get_flipped_animation_frames(64 * 3, 0, self.width, self.height, 5, self.scale), frame_duration=0.1),
            "init_walking_right": Animation(sprite_sheet.get_animation_frames(64, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            "walking_right": Animation(sprite_sheet.get_animation_frames(64 * 3, 0, self.width, self.height, 5, self.scale), frame_duration=0.1),
            "jumping": Animation(sprite_sheet.get_animation_frames(64 * 2, 85, self.width, self.height, 3, self.scale), frame_duration=0.2, loop=False),
            "jumping_walking_left": Animation(sprite_sheet.get_flipped_animation_frames(0, 85 * 2, self.width, self.height, 3, self.scale), frame_duration=0.2, loop=False),
            "jumping_walking_right": Animation(sprite_sheet.get_animation_frames(0, 85 * 2, self.width, self.height, 3, self.scale), frame_duration=0.2, loop=False),
            "attacking_left": Animation(sprite_sheet_atk.get_flipped_animation_frames(0, 85, self.width_atk, self.height_atk, 5, self.scale), frame_duration=0.1),
            "attacking": Animation(sprite_sheet_atk.get_animation_frames(0, 85, self.width_atk, self.height_atk, 5, self.scale), frame_duration=0.1),
            "climbing": Animation(sprite_sheet_escada.get_animation_frames(0, 0, self.width, self.height, 4, self.scale), frame_duration=0.1),
            "inverted_climbing": Animation(sprite_sheet_escada.get_flipped_animation_frames(0, 85, self.width, self.height, 4, self.scale), frame_duration=0.1),
            "died": Animation(sprite_sheet.get_animation_frames(0, 85 * 3, self.width, self.height, 3, self.scale), frame_duration=0.1, loop=False),
            "healing": Animation(sprite_sheet_idle_cura.get_animation_frames(0, 0, 150, 208, 2, 0.24), frame_duration=0.1, loop=False),
        }

        self.tempo_inicio_andar = 0.0
        self.direcao_animacao = "right"
        self.current_animation = self.animations[f"idle_{self.direcao_animacao}"]

        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)
        self.sword = Sword(self, x, y, self.c_width - 30, self.c_height, 0.4)
        self.atacando = False

        self.morte_contador = 0.0  # Contador para controlar o tempo de morte do jogador
        self.morte_duracao = 1.0  # Duração em segundos antes de reiniciar a cena após a morte
        self.dano_void_acumulado = 0.0

        self.particulas = SistemaParticulas()

        #self.equipar_anel("Anel do Fogo") #PARA TESTAR ANÉIS

    def resetar_posicao(self, x, y):
        self.pos_x = float(x)
        self.pos_y = float(y)
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.invencivel = False
        self.timer_invencivel = 0.0
        self.dando_dash = False
        self.dash_timer = 0.0
        self.pode_dash_ar = True
        self.rastros_dash.clear()
        self.knockback_vel_x = 0.0
        self.knockback_timer = 0.0
        self.no_chao = False
        self.pulos_restantes = self.pulos_restantes_max
        self.na_escada = False
        self.dano_void_acumulado = 0.0
        self.estado = PlayerStates.IDLE
        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)

    def aplicar_knockback(self, forca_x: float, forca_y: float = -220.0, duracao: float = 0.22):
        if not self.vivo:
            return
        self.knockback_vel_x = float(forca_x)
        self.knockback_duracao = max(float(duracao), 0.01)
        self.knockback_timer = self.knockback_duracao
        self.vel_y = min(self.vel_y, float(forca_y))
        self.no_chao = False
        self.na_escada = False

    def equipar_anel(self, tipo_anel: str):
        from coletaveis.aneis import CATALOGO_ANEIS

        if tipo_anel in self.aneis:
            return

        dados = CATALOGO_ANEIS.get(tipo_anel)
        if not dados:
            return

        self.aneis.append(tipo_anel)
        efeito = dados.get("efeito")
        if efeito is not None:
            efeito(self)

    def pular(self, dt):
        estava_no_chao = self.no_chao

        if self.na_escada:
            self.na_escada = False
            self.pulos_restantes = max(1, self.pulos_restantes_max - 1)
            if self.scene and self.scene.sfx:
                self.scene.sfx.tocar_pulo()
            self.particulas.emitir_pulo_ar(self.rect.centerx, self.rect.bottom)
        elif self.pulos_restantes > 0:
            self.pulos_restantes -= 1
            if self.scene and self.scene.sfx:
                self.scene.sfx.tocar_pulo()

            if estava_no_chao:
                self.particulas.emitir_pulo_chao(self.rect.centerx, self.rect.bottom)
            else:
                self.particulas.emitir_pulo_ar(self.rect.centerx, self.rect.bottom)
        else:
            return False

        self.vel_y = self.forca_pulo
        self.no_chao = False
        self.estado = PlayerStates.JUMPING
        return True

    def take_damage(self, amount) -> bool:
        if amount <= 0 or not self.vivo or self.invencivel or self.dando_dash:
            return False
        if self.scene is not None and self.scene.Imortal_debug:
            return False

        self.vida = max(0, self.vida - amount)
        if self.vida > 0:
            self.invencivel = True
            self.timer_invencivel = self.duracao_invencivel
        elif self.totens_imortalidade > 0:
            self.totens_imortalidade -= 1
            self.upgrades.niveis["totens_imortalidade"] = self.totens_imortalidade
            self.vida = max(1, int(self.vida_maxima * 0.3))
            self.invencivel = True
            self.timer_invencivel = 2.0
        else:
            self.morrer()

        self.particulas.emitir_dano(self.rect.centerx, self.rect.centery, quantidade=20)
        if self.scene and self.scene.sfx:
            self.scene.sfx.tocar_dano()

        if self.scene:
            if hasattr(self.scene, "aplicar_hitstop"):
                self.scene.aplicar_hitstop(0.09)
            if hasattr(self.scene, "aplicar_screen_shake"):
                self.scene.aplicar_screen_shake(intensidade=11.0, duracao=0.20)

        return True

    def morrer(self):
        if not self.vivo:
            return

        self.vida = 0
        self.vivo = False
        self.morte_contador = 0.0
        self.estado = PlayerStates.DIED
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.na_escada = False
        self.dando_dash = False
        self.rastros_dash.clear()
        self.knockback_vel_x = 0.0
        self.knockback_timer = 0.0
        self.invencivel = False
        self.timer_invencivel = 0.0
        self.sword.atk = False
        self.sword.ativo = False
        self.current_animation = self.animations["died"]
        self.current_animation.reset()
        self.current_animation.paused = False
        self._atualizar_sprite(0.0)

    def verificar_queda_void(self, dt: float):
        if not self.vivo or self.scene is None or not self.scene.salas:
            self.dano_void_acumulado = 0.0
            return

        if self.scene.Imortal_debug:
            self.dano_void_acumulado = 0.0
            return

        gx, gy = self.sala_atual_coord()

        # Se o jogador está dentro de uma sala existente, não está no void
        if (gx, gy) in self.scene.salas:
            self.dano_void_acumulado = 0.0
            return

        # Só ignora o void se houver uma sala logo abaixo para onde o jogador pode cair
        if (gx, gy + 1) in self.scene.salas:
            self.dano_void_acumulado = 0.0
            return

        # Acumula 30 de dano por segundo enquanto estiver no void
        self.dano_void_acumulado += 30.0 * dt
        dano_inteiro = int(self.dano_void_acumulado)

        if dano_inteiro <= 0:
            return

        self.dano_void_acumulado -= dano_inteiro
        self.vida = max(0, self.vida - dano_inteiro)

        if self.vida <= 0:
            self.totens_imortalidade = 0
            self.morrer()

    def _aplicar_perigo_tile(self, tile_rect, dano: int):
        if self.rect.colliderect(tile_rect):
            self.rect.bottom = tile_rect.top
            self.vel_y = self.forca_pulo
            self.no_chao = True
            self.pulos_restantes = self.pulos_restantes_max
            self.pode_dash_ar = True
            self.dando_dash = False
            self.pos_y = float(self.rect.y)
            self.take_damage(dano)

    def _aplicar_perigo_tile_invertido(self, tile_rect, dano: int):
        if self.rect.colliderect(tile_rect):
            self.rect.top = tile_rect.bottom
            self.vel_y = max(self.vel_y, 200.0)
            self.dando_dash = False
            self.pos_y = float(self.rect.y)
            self.take_damage(dano)

    def iniciar_dash(self):
        if self.dando_dash or self.dash_cooldown_timer > 0.0:
            return False
        if not self.no_chao and not self.pode_dash_ar:
            return False

        self.dando_dash = True
        self.dash_timer = self.dash_duracao
        self.dash_cooldown_timer = self.dash_cooldown
        self.dash_dir = self.last_dir_x if self.last_dir_x != 0 else 1
        self.na_escada = False
        self.knockback_vel_x = 0.0
        self.knockback_timer = 0.0

        if not self.no_chao:
            self.pode_dash_ar = False

        if self.scene and self.scene.sfx:
            self.scene.sfx.tocar_dash()

        self.dash_eletrico_ativo = False
        if self.ataque_relampago_nivel > 0 and self.cooldown_relampago <= 0.0:
            from upgrades import CorteRelampago
            self.cooldown_relampago = self.cooldown_relampago_max
            self.dash_eletrico_ativo = True
            projetil = CorteRelampago(self, self.ataque_relampago_nivel)
            if self.scene and hasattr(self.scene, "projeteis"):
                self.scene.projeteis.append(projetil)

        return True

    def aplicar_roubo_de_vida(self):
        if self.roubo_vida_valor > 0 and self.vivo and self.vida < self.vida_maxima:
            self.vida = min(self.vida_maxima, self.vida + self.roubo_vida_valor)

    def sala_atual_coord(self):
        sala_largura_px = SALA_LARGURA_TILES * TILE_SIZE
        sala_altura_px = SALA_ALTURA_TILES * TILE_SIZE
        return (int(self.rect.centerx // sala_largura_px), int(self.rect.centery // sala_altura_px))

    def _em_dialogo(self) -> bool:
        if self.scene is None:
            return False
        if hasattr(self.scene, "em_dialogo_npc") and self.scene.em_dialogo_npc():
            return True
        return any(npc is not None and getattr(npc, "dialogo_ativo", False) for npc in getattr(self.scene, "npcs", []))

    tilesnaotratados = set()

    def atualizar(self, dt: float):
        if self.scene is None:
            return

        if not self.vivo:
            self.morte_contador += dt
            if self.morte_contador >= self.morte_duracao:
                self.scene.morte = True
            self.particulas.atualizar(dt)
            self._atualizar_sprite(dt)
            return

        em_dialogo = self._em_dialogo()
        if em_dialogo:
            self.keydown = None
            self.mouseDown = 0
            self.dando_dash = False
            self.na_escada = False

        if self.dash_cooldown_timer > 0.0:
            self.dash_cooldown_timer = max(0.0, self.dash_cooldown_timer - dt)

        if self.cooldown_relampago > 0.0:
            self.cooldown_relampago = max(0.0, self.cooldown_relampago - dt)

        for rastro in self.rastros_dash[:]:
            rastro["alpha"] -= 900 * dt
            if rastro["alpha"] <= 0:
                self.rastros_dash.remove(rastro)

        if not self.em_cutscene and not em_dialogo:
            if controle_pressionado(CONTROLES["dash"], self.keydown, self.mouseDown):
                self.iniciar_dash()

        if self.invencivel:
            self.timer_invencivel -= dt
            if self.timer_invencivel <= 0.0:
                self.timer_invencivel = 0.0
                self.invencivel = False

        self.sword.others = self.scene.entidades  # type: ignore

        if self.sword:
            self.sword.atualizar(dt)
        self.vel_x = 0

        if self.scene and self.scene.Infinite_jump_debug:
            self.pulos_restantes = self.pulos_restantes_max

        teclas = pygame.key.get_pressed()
        botoes_mouse = pygame.mouse.get_pressed(num_buttons=5)

        dir_x = (
            int(controle_pressionando(CONTROLES["direita"], teclas, botoes_mouse) or teclas[pygame.K_RIGHT])
            - int(controle_pressionando(CONTROLES["esquerda"], teclas, botoes_mouse) or teclas[pygame.K_LEFT])
        )

        pulou_agora = False

        if em_dialogo:
            dir_x = 0
        elif self.em_cutscene:
            dir_x = self.dir_cutscene
        else:
            if controle_pressionado(CONTROLES["pular"], self.keydown, self.mouseDown):
                pulou_agora = self.pular(dt)
                if pulou_agora and self.na_escada:
                    self.na_escada = False
            elif controle_pressionado(CONTROLES["ataque"], self.keydown, self.mouseDown):
                self.sword.Atk()
                self.estado = PlayerStates.ATTACKING

                offset_x = self.last_dir_x * (self.rect.width * 0.7)
                self.particulas.emitir_cortes(
                    self.rect.centerx + offset_x,
                    self.rect.centery,
                    direcao=self.last_dir_x,
                )

                if self.scene and self.scene.sfx:
                    self.scene.sfx.tocar_espada()
            if controle_pressionado(CONTROLES["curar"], self.keydown, self.mouseDown):
                self.estado = PlayerStates.HEALING

        self.particulas.atualizar(dt)

        subindo = False if em_dialogo else (controle_pressionando(CONTROLES["subir"], teclas, botoes_mouse) or bool(teclas[pygame.K_UP]))
        descendo = False if em_dialogo else (controle_pressionando(CONTROLES["descer"], teclas, botoes_mouse) or bool(teclas[pygame.K_DOWN]))

        self.vel_x = dir_x * self.velocidade

        if self.knockback_timer > 0.0:
            fator_kb = self.knockback_timer / self.knockback_duracao
            self.vel_x += self.knockback_vel_x * fator_kb
            self.knockback_timer = max(0.0, self.knockback_timer - dt)
            if self.knockback_timer <= 0.0:
                self.knockback_vel_x = 0.0

        if dir_x != 0 and not self.dando_dash:
            self.last_dir_x = dir_x

        # Sincroniza estado da escada com a máquina de estados
        if self.na_escada:
            self.estado = PlayerStates.CLIMBING
        elif self.estado == PlayerStates.CLIMBING:
            self.estado = PlayerStates.IDLE if self.no_chao else PlayerStates.FALLING

        self.current_animation.paused = False

        match self.estado:

            case PlayerStates.CLIMBING:
                if subindo:
                    nova_animacao = self.animations["climbing"]
                    if self.current_animation is not nova_animacao:
                        self.current_animation = nova_animacao
                        self.current_animation.reset()
                    self.current_animation.paused = False
                elif descendo:
                    nova_animacao = self.animations["inverted_climbing"]
                    if self.current_animation is not nova_animacao:
                        self.current_animation = nova_animacao
                        self.current_animation.reset()
                    self.current_animation.paused = False
                else:
                    if self.current_animation not in (self.animations["climbing"], self.animations["inverted_climbing"]):
                        self.current_animation = self.animations["climbing"]
                        self.current_animation.reset()
                    self.current_animation.paused = True

            case PlayerStates.HEALING:
                if self.current_animation is not self.animations["healing"]:
                    self.current_animation = self.animations["healing"]
                    self.current_animation.reset()
                if self.current_animation.finished:
                    self.usar_nigiri(percentual_cura=10)
                    self.estado = PlayerStates.IDLE
                    self.current_animation = self.animations[f"idle_{self.direcao_animacao}"]
                    self.current_animation.reset()

            case PlayerStates.IDLE:
                if dir_x == 0:
                    self.direcao_animacao = "left" if self.last_dir_x < 0 else "right"
                    self.current_animation = self.animations[f"idle_{self.direcao_animacao}"]
                else:
                    self.direcao_animacao = "left" if dir_x < 0 else "right"
                    self.tempo_inicio_andar = 0.0
                    self.current_animation = self.animations[f"init_walking_{self.direcao_animacao}"]
                    self.current_animation.reset()
                    self.estado = PlayerStates.INIT_WALKING

            case PlayerStates.INIT_WALKING:
                if dir_x == 0:
                    self.estado = PlayerStates.IDLE
                    self.direcao_animacao = "left" if self.last_dir_x < 0 else "right"
                    self.current_animation = self.animations[f"idle_{self.direcao_animacao}"]
                else:
                    self.tempo_inicio_andar += dt
                    self.direcao_animacao = "left" if dir_x < 0 else "right"

                    if self.tempo_inicio_andar >= 0.3:
                        self.estado = PlayerStates.WALKING
                        self.current_animation = self.animations[f"walking_{self.direcao_animacao}"]
                        self.current_animation.reset()
                    else:
                        self.current_animation = self.animations[f"init_walking_{self.direcao_animacao}"]

            case PlayerStates.WALKING:
                if dir_x == 0:
                    self.estado = PlayerStates.IDLE
                    self.direcao_animacao = "left" if self.last_dir_x < 0 else "right"
                    self.current_animation = self.animations[f"idle_{self.direcao_animacao}"]
                else:
                    self.direcao_animacao = "left" if dir_x < 0 else "right"
                    self.current_animation = self.animations[f"walking_{self.direcao_animacao}"]

            case PlayerStates.ATTACKING:
                if not self.sword.ativo:
                    self.estado = PlayerStates.IDLE
                else:
                    if self.last_dir_x < 0:
                        self.current_animation = self.animations["attacking_left"]
                    else:
                        self.current_animation = self.animations["attacking"]

            case PlayerStates.JUMPING | PlayerStates.FALLING:
                if self.no_chao:
                    self.pulos_restantes = self.pulos_restantes_max
                    self.pode_dash_ar = True

                    if dir_x == 0:
                        self.estado = PlayerStates.IDLE
                        self.direcao_animacao = "left" if self.last_dir_x < 0 else "right"
                        nome_animacao = f"idle_{self.direcao_animacao}"
                    else:
                        self.estado = PlayerStates.WALKING
                        nome_animacao = "walking_left" if dir_x < 0 else "walking_right"
                else:
                    if self.vel_y >= 0:
                        self.estado = PlayerStates.FALLING

                    if dir_x < 0:
                        nome_animacao = "jumping_walking_left"
                    elif dir_x > 0:
                        nome_animacao = "jumping_walking_right"
                    else:
                        nome_animacao = "jumping"

                nova_animacao = self.animations[nome_animacao]

                if pulou_agora or self.current_animation is not nova_animacao:
                    self.current_animation = nova_animacao
                    self.current_animation.reset()
            case _:
                pass

        if self.dando_dash:
            self.dash_timer -= dt
            self.vel_x = self.dash_dir * self.dash_velocidade
            self.vel_y = 0.0

            fantasma = self.sprite.copy()
            cor_rastro = (255, 155, 40, 255) if getattr(self, "dash_eletrico_ativo", False) else (120, 200, 255, 255)
            fantasma.fill(cor_rastro, special_flags=pygame.BLEND_RGBA_MULT)
            self.rastros_dash.append({
                "sprite": fantasma,
                "x": self.image_rect.x,
                "y": self.image_rect.y,
                "alpha": 160,
            })

            if self.dash_timer <= 0.0:
                self.dando_dash = False
                self.dash_eletrico_ativo = False
                self.vel_x = 0.0

        # --- MOVIMENTO E COLISÃO HORIZONTAL (X) ---
        self.pos_x += self.vel_x * dt
        self.rect.x = int(self.pos_x)
        assert self.scene is not None
        tiles = colisao.obter_tiles_proximos(self, self.scene.salas)

        tocando_escada = False

        for tipo, tile_rect, sala, tx, ty in tiles:
            T_especiais = sala.tiles_especiais
            if tipo > 0 and tipo not in T_especiais["todos"] and self.rect.colliderect(tile_rect):
                if self.vel_x > 0:
                    self.rect.right = tile_rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile_rect.right
                self.pos_x = float(self.rect.x)
                self.knockback_vel_x = 0.0
                self.knockback_timer = 0.0
                if self.dando_dash:
                    self.dando_dash = False

            elif (tipo in T_especiais["escada"]) and self.rect.colliderect(tile_rect):
                tocando_escada = True

            elif (tipo in T_especiais["espinho"]) and self.rect.colliderect(tile_rect):
                self._aplicar_perigo_tile(tile_rect, dano=1)

            elif (tipo in T_especiais.get("espinho_invertido", ())) and self.rect.colliderect(tile_rect):
                self._aplicar_perigo_tile_invertido(tile_rect, dano=1)

            elif (tipo in T_especiais.get("lava", ())) and self.rect.colliderect(tile_rect):
                self._aplicar_perigo_tile(tile_rect, dano=3)

            elif self.rect.colliderect(tile_rect):
                if tipo not in self.tilesnaotratados:
                    self.tilesnaotratados.add(tipo)
                    print(f"Tile não tratado: {tipo}")

            if not self.vivo:
                return

        # --- CONTROLE DE ENTRADA/SAÍDA DA ESCADA ---
        if tocando_escada and (subindo or descendo) and not pulou_agora and not self.dando_dash:
            self.na_escada = True
            self.pulos_restantes = self.pulos_restantes_max
            self.pode_dash_ar = True
        elif not tocando_escada:
            self.na_escada = False

        # --- MOVIMENTO E COLISÃO VERTICAL (Y) ---
        if not self.dando_dash:
            if self.na_escada and not self.em_cutscene and not em_dialogo:
                self.vel_y = 0
                if subindo:
                    self.vel_y = -self.vel_escada
                elif descendo:
                    self.vel_y = self.vel_escada
            else:
                self.vel_y = min(self.vel_y + self.gravidade * dt, self.vel_terminal)

        fundo_anterior = self.rect.bottom
        self.pos_y += self.vel_y * dt
        self.rect.y = int(self.pos_y)
        self.no_chao = False

        tiles = colisao.obter_tiles_proximos(self, self.scene.salas)
        for tipo, tile_rect, sala, tx, ty in tiles:
            T_especiais = sala.tiles_especiais
            if tipo > 0 and tipo not in T_especiais["todos"] and self.rect.colliderect(tile_rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile_rect.top
                    self.vel_y = 0
                    self.no_chao = True
                    self.pulos_restantes = self.pulos_restantes_max
                    self.pode_dash_ar = True

                    if self.na_escada and descendo:
                        self.na_escada = False

                    if self.estado in (PlayerStates.JUMPING, PlayerStates.FALLING, PlayerStates.CLIMBING):
                        self.estado = PlayerStates.IDLE
                elif self.vel_y < 0:
                    self.rect.top = tile_rect.bottom
                    self.vel_y = 0

                self.pos_y = float(self.rect.y)

            elif (tipo in T_especiais["espinho"]) and self.rect.colliderect(tile_rect):
                self._aplicar_perigo_tile(tile_rect, dano=1)

            elif (tipo in T_especiais.get("espinho_invertido", ())) and self.rect.colliderect(tile_rect):
                self._aplicar_perigo_tile_invertido(tile_rect, dano=1)

            elif (tipo in T_especiais.get("lava", ())) and self.rect.colliderect(tile_rect):
                self._aplicar_perigo_tile(tile_rect, dano=3)

            # Topo da escada (plataforma semi-sólida)
            elif (tipo in T_especiais["escada"]) and self.vel_y > 0 and not descendo:
                plat_rect = pygame.Rect(tile_rect.x, tile_rect.y, TILE_SIZE, TILE_SIZE // 3)
                if self.rect.colliderect(plat_rect) and fundo_anterior <= plat_rect.top + 6:
                    self.rect.bottom = plat_rect.top
                    self.vel_y = 0
                    self.no_chao = True
                    self.pode_dash_ar = True
                    if self.estado in (PlayerStates.JUMPING, PlayerStates.FALLING, PlayerStates.CLIMBING):
                        self.estado = PlayerStates.IDLE
                    self.pulos_restantes = self.pulos_restantes_max
                    self.pos_y = float(self.rect.y)

            if not self.vivo:
                return

        coord_atual = self.sala_atual_coord()
        if coord_atual in self.scene.salas:
            self.scene.salas[coord_atual].descoberta = True
            self.dano_void_acumulado = 0.0
        else:
            self.verificar_queda_void(dt)

        self._atualizar_sprite(dt)

    def _atualizar_sprite(self, dt: float):
        self.current_animation.update(dt)
        self.sprite = self.current_animation.get_current_frame()

        self.image_rect = spritesheet.align_image_to_collision(
            self.sprite,
            self.rect,
            self.anchor,
            (self.c_offset_x, self.c_offset_y),
        )

    def draw(self, tela, cam_x=0, cam_y=0):
        if self.sword and self.scene and self.scene.Entities_colision_debug:
            self.sword.desenhar(tela, cam_x, cam_y)

        rect_img_tela = pygame.Rect(
            self.image_rect.x - cam_x,
            self.image_rect.y - cam_y,
            self.image_rect.width,
            self.image_rect.height,
        )

        self.particulas.desenhar(tela, cam_x, cam_y)
        for rastro in self.rastros_dash:
            rastro["sprite"].set_alpha(int(rastro["alpha"]))
            tela.blit(rastro["sprite"], (rastro["x"] - cam_x, rastro["y"] - cam_y))

        if not self.invencivel or int(self.timer_invencivel * 15) % 2 == 0:
            tela.blit(self.sprite, rect_img_tela)

        if not self.scene:
            return
        if self.scene.All_colision_debug or self.scene.Entities_colision_debug:
            rect_c_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
            pygame.draw.rect(tela, (255, 0, 0), rect_c_tela, 1)

    def usar_nigiri(self, percentual_cura=10):
        if not self.vivo:
            self.estado = PlayerStates.IDLE
            return False
        if self.nigiris <= 0:
            print("Sem nigiris restantes")
            self.estado = PlayerStates.IDLE
            return False
        if self.vida == self.vida_maxima:
            print("Vida já está cheia")
            self.estado = PlayerStates.IDLE
            return False
        else:
            self.nigiris -= 1
            cura = int(self.vida_maxima * percentual_cura) // 100
            self.vida = min(self.vida_maxima, self.vida + cura)
            print(f"Nigiri consumido! + {cura} HP! {self.nigiris} restantes")
            self.scene.sfx.tocar_nigiri()  # type: ignore
            self.estado = PlayerStates.IDLE
            return True
