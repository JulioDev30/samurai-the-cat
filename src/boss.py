import math
import random
import pygame
from arte_e_animacao import spritesheet
from arte_e_animacao.Animation import Animation
from enemy import Enemy, EnemyState
from particulas import SistemaParticulas


class KnockbackAtivo:
    """Empurra o jogador em sub-passos respeitando colisões com paredes (sem atravessar tiles)."""

    def __init__(self, dir_x: int, forca_x: float, forca_y: float, duracao: float = 0.28):
        self.dir_x = 1 if dir_x >= 0 else -1
        self.vel_x = self.dir_x * float(forca_x)
        self.vel_y = float(forca_y)
        self.duracao = float(duracao)
        self.tempo_restante = float(duracao)
        self._aplicou_y = False

    def atualizar(self, dt: float, jogador, salas) -> bool:
        if jogador is None or not getattr(jogador, "vivo", False) or self.tempo_restante <= 0:
            return False

        if not self._aplicou_y:
            self._aplicou_y = True
            if hasattr(jogador, "vel_y"):
                jogador.vel_y = min(getattr(jogador, "vel_y", 0.0), self.vel_y)
            if hasattr(jogador, "no_chao"):
                jogador.no_chao = False
            if hasattr(jogador, "na_escada"):
                jogador.na_escada = False

        fator = self.tempo_restante / max(self.duracao, 0.001)
        dx_total = self.vel_x * fator * dt

        if salas is not None:
            from colisao import obter_tiles_proximos

            # Divide o deslocamento em passos de no máximo 8px para impedir tunneling em paredes
            passo_max = 8.0
            num_passos = max(1, int(math.ceil(abs(dx_total) / passo_max)))
            dx_passo = dx_total / num_passos

            for _ in range(num_passos):
                jogador.pos_x = getattr(jogador, "pos_x", float(jogador.rect.x)) + dx_passo
                jogador.rect.x = int(round(jogador.pos_x))

                colidiu = False
                for tipo, tile_rect, sala, _, _ in obter_tiles_proximos(jogador, salas):
                    if tipo > 0 and tipo not in sala.tiles_especiais["todos"] and jogador.rect.colliderect(tile_rect):
                        if dx_passo > 0:
                            jogador.rect.right = tile_rect.left
                        elif dx_passo < 0:
                            jogador.rect.left = tile_rect.right
                        jogador.pos_x = float(jogador.rect.x)
                        colidiu = True

                if colidiu:
                    self.tempo_restante = 0.0
                    return False
        else:
            jogador.pos_x = getattr(jogador, "pos_x", float(jogador.rect.x)) + dx_total
            jogador.rect.x = int(round(jogador.pos_x))

        self.tempo_restante -= dt
        return self.tempo_restante > 0


class ProjetilBoss:
    """Onda de choque invisível na geometria e formada visualmente por partículas."""

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        largura: int,
        altura: int,
        dano: int,
        duracao: float = 2.5,
        cor_principal: tuple[int, int, int] = (255, 110, 30),
        cor_nucleo: tuple[int, int, int] = (255, 235, 150),
        furia: bool = False,
        knockback_x: float = 690.0,
        knockback_y: float = -390.0,
        on_hit_knockback=None,
    ):
        self.rect = pygame.Rect(int(x), int(y), largura, altura)
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.dano = int(dano)
        self.duracao = float(duracao)
        self.ativo = True
        self.furia = furia
        self.knockback_x = float(knockback_x)
        self.knockback_y = float(knockback_y)
        self.on_hit_knockback = on_hit_knockback
        self._timer_particulas = 0.0

    def atualizar(self, dt: float, scene, particulas: SistemaParticulas | None = None) -> bool:
        if not self.ativo:
            return False

        self.duracao -= dt
        if self.duracao <= 0:
            self.ativo = False
            return False

        self.pos_x += self.vx * dt
        self.pos_y += self.vy * dt
        self.rect.x = int(self.pos_x)
        self.rect.y = int(self.pos_y)

        if particulas is not None:
            self._timer_particulas += dt
            if self._timer_particulas >= 0.015:
                self._timer_particulas = 0.0
                dir_x = 1 if self.vx >= 0 else -1
                particulas.emitir_frente_onda_choque(
                    self.rect.centerx,
                    self.rect.bottom,
                    dir_x=dir_x,
                    furia=self.furia,
                )

        jogador = getattr(scene, "jogador", None)
        if jogador is not None and getattr(jogador, "vivo", False):
            if self.rect.colliderect(jogador.rect):
                acertou = True
                if hasattr(jogador, "take_damage"):
                    acertou = bool(jogador.take_damage(self.dano))
                if acertou:
                    dir_kb = 1 if self.vx >= 0 else -1
                    if self.on_hit_knockback is not None:
                        self.on_hit_knockback(dir_kb, self.knockback_x, self.knockback_y)
                if particulas is not None:
                    particulas.emitir_onda_choque_boss(
                        self.rect.centerx, self.rect.bottom, furia=self.furia
                    )
                self.ativo = False
                return False

        return True

    def desenhar(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        # A onda de choque é renderizada exclusivamente pelas partículas
        return


class Boss(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.scale = 1.3
        self.width = 64
        self.height = 128
        self.vida = 1000
        self.vida_maxima = 1000
        self.em_cutscene = False

        # Valores base (dobram na segunda fase)
        self.speed_base = 80.0
        self.speed = self.speed_base
        self.atk_cooldown_base = self.atk_cooldown
        self.dano_espada_base = 40
        self.dano_investida_base = 30
        self.dano_onda_base = 25
        self.vel_investida_base = 540.0
        self.vel_onda_base = 340.0

        # Forças base de knockback
        self.kb_espada_x_base = 630.0
        self.kb_espada_y_base = -345.0
        self.kb_investida_x_base = 960.0
        self.kb_investida_y_base = -450.0
        self.kb_onda_x_base = 690.0
        self.kb_onda_y_base = -390.0

        # Cooldowns base dos ataques especiais (caem pela metade na segunda fase)
        self.cd_global_especial_base = 2.2
        self.cd_investida_base = 6.0
        self.cd_onda_choque_base = 7.5

        self.raio_perceguicao = 750
        self.distancia_parada = 48

        # Ajusta hitbox proporcional ao tamanho do Boss
        self.c_width = 46
        self.c_height = 92
        self._ultimo_sprite_outline = None
        self._pontos_outline_cache: list[tuple[int, int]] = []
        self.rect.width = int(self.c_width * self.scale)
        self.rect.height = int(self.c_height * self.scale)
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)

        sprite_sheet = spritesheet.Spritesheet("assets/sprites/boss/spritesheet boss 1.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, self.width, self.height, self.scale)

        self.sword.damage["Player"] = self.dano_espada_base
        self.sword.duracao = 0.45
        # Mantemos knockback_x = 0 na Sword para não duplicar o KnockbackAtivo do Boss
        if hasattr(self.sword, "knockback_x"):
            self.sword.knockback_x = 0.0

        sprite_sheet_2 = spritesheet.Spritesheet("assets/sprites/boss/Spritesheet boss 2.png")
        sprite_sheet_3 = spritesheet.Spritesheet("assets/sprites/boss/boss derrotado.png")

        self.animations = {
            "idle": Animation(
                sprite_sheet.get_animation_frames(0, 0, self.width, self.height, 1, self.scale),
                frame_duration=0.1,
            ),
            "walking_left": Animation(
                sprite_sheet.get_flipped_animation_frames(64, 0, self.width, self.height, 3, self.scale),
                frame_duration=0.1,
            ),
            "walking_right": Animation(
                sprite_sheet.get_animation_frames(64, 0, self.width, self.height, 3, self.scale),
                frame_duration=0.1,
            ),
            "attacking_left": Animation(
                sprite_sheet.get_flipped_animation_frames(128, 0, self.width, self.height, 3, self.scale),
                frame_duration=0.1,
            ),
            "attacking_right": Animation(
                sprite_sheet.get_animation_frames(128, 0, self.width, self.height, 3, self.scale),
                frame_duration=0.1,
            ),
            # 3 frames x 1.0s = 3.0 segundos de duração total da animação de cura
            "healing_left": Animation(
                sprite_sheet_2.get_flipped_animation_frames(0, 0, 74, 96, 3, self.scale),
                frame_duration=1.0,
                loop=False,
            ),
            "healing_right": Animation(
                sprite_sheet_2.get_animation_frames(0, 0, 74, 96, 3, self.scale),
                frame_duration=1.0,
                loop=False,
            ),
            "died_left": Animation(
                sprite_sheet_3.get_flipped_animation_frames(0, 0, 96, 80, 3, self.scale),
                frame_duration=0.15,
                loop=False,
            ),
            "died_right": Animation(
                sprite_sheet_3.get_animation_frames(0, 0, 96, 80, 3, self.scale),
                frame_duration=0.15,
                loop=False,
            ),
            "sitting": Animation(
                sprite_sheet_3.get_animation_frames(0, 0, 96, 80, 2, self.scale),
                frame_duration=0.15,
                loop=False,
            ),
        }

        # Último frame da animação de ataque é mais largo que o padrão
        self.animations["attacking_left"].frames[-1] = sprite_sheet.flip_image(
            sprite_sheet.get_scaled_image(64 * 2, 128, self.width + 9, self.height, self.scale),
            True,
        )
        self.animations["attacking_right"].frames[-1] = sprite_sheet.get_scaled_image(
            64 * 2, 128, self.width + 9, self.height, self.scale
        )

        # Controle dos ataques especiais e da segunda fase
        self.ataque_especial_atual: str | None = None
        self.timer_especial: float = 0.0
        self.fase_especial: str = ""  # "telegrafo" | "execucao" | "subindo"
        self.dir_investida: int = 1
        self.ja_atingiu_investida: bool = False
        self.slam_impactou: bool = False
        self._segunda_fase_ativada: bool = False
        self._tempo_aura: float = 0.0
        self._knockback_jogador: KnockbackAtivo | None = None

        # Cooldowns individuais e global entre especiais
        self.cd_global_especial: float = 2.0
        self.cd_investida: float = 0.0
        self.cd_onda_choque: float = 0.0
        self.cd_cura: float = 12.0
        self.curas_restantes: int = 2

        self.projeteis_boss: list[ProjetilBoss] = []
        self.particulas = SistemaParticulas()

    @property
    def em_furia(self) -> bool:
        return self.vida < self.vida_maxima * 0.5

    def aplicar_knockback(self, dir_x: int, forca_x: float, forca_y: float, duracao: float = 0.28):
        # Usa exclusivamente KnockbackAtivo (com sub-passos) para não dobrar o deslocamento
        self._knockback_jogador = KnockbackAtivo(dir_x, forca_x, forca_y, duracao)
        if self.scene and self.scene.jogador:
            jogador = self.scene.jogador
            if hasattr(jogador, "knockback_vel_x"):
                jogador.knockback_vel_x = 0.0
            if hasattr(jogador, "knockback_timer"):
                jogador.knockback_timer = 0.0

    def _aplicar_atributos_fase(self):
        furia = self.em_furia
        mult_status = 2.0 if furia else 1.0
        mult_cd = 0.5 if furia else 1.0

        self.speed = self.speed_base * mult_status
        self.sword.damage["Player"] = int(self.dano_espada_base * mult_status)
        if hasattr(self.sword, "knockback_x"):
            self.sword.knockback_x = 0.0
        self.atk_cooldown = self.atk_cooldown_base * mult_cd

        if furia and not self._segunda_fase_ativada:
            self._segunda_fase_ativada = True
            self.atk_timer = min(self.atk_timer, self.atk_cooldown)
            self.cd_global_especial *= 0.5
            self.cd_investida *= 0.5
            self.cd_onda_choque *= 0.5

            self.particulas.emitir_onda_choque_boss(
                self.rect.centerx, self.rect.bottom, furia=True
            )
            if self.scene and hasattr(self.scene, "aplicar_screen_shake"):
                self.scene.aplicar_screen_shake(12.0, 0.30)
        elif not furia and self._segunda_fase_ativada:
            self._segunda_fase_ativada = False

    def curar(self):
        cura = 150
        self.vida = min(self.vida_maxima, self.vida + cura)
        if self.scene and hasattr(self.scene, "aplicar_screen_shake"):
            self.scene.aplicar_screen_shake(6.0, 0.15)

    def _iniciar_investida(self, dir_x: int):
        furia = self.em_furia
        self.ataque_especial_atual = "investida"
        self.fase_especial = "telegrafo"
        self.timer_especial = 0.28 if furia else 0.48
        self.dir_investida = dir_x if dir_x != 0 else 1
        self.last_dir_x = self.dir_investida
        self.ja_atingiu_investida = False
        self.cd_investida = self.cd_investida_base * (0.5 if furia else 1.0)
        self.cd_global_especial = self.cd_global_especial_base * (0.5 if furia else 1.0)

    def _iniciar_onda_choque(self):
        furia = self.em_furia
        self.ataque_especial_atual = "onda_choque"
        self.fase_especial = "subindo"
        self.timer_especial = 0.55
        self.vel_y = -620.0
        self.slam_impactou = False
        self.cd_onda_choque = self.cd_onda_choque_base * (0.5 if furia else 1.0)
        self.cd_global_especial = (self.cd_global_especial_base + 0.3) * (0.5 if furia else 1.0)
        self.particulas.emitir_pulo_chao(self.rect.centerx, self.rect.bottom, quantidade=14)

    def _gerar_ondas_chao(self):
        furia = self.em_furia
        mult = 2.0 if furia else 1.0
        mult_kb = 1.35 if furia else 1.0
        vel_onda = self.vel_onda_base * mult
        dano_onda = int(self.dano_onda_base * mult)
        altura_onda = 26
        y_onda = self.rect.bottom - altura_onda

        self.particulas.emitir_onda_choque_boss(
            self.rect.centerx, self.rect.bottom, furia=furia
        )

        for direcao in (-1, 1):
            onda = ProjetilBoss(
                x=self.rect.centerx - 14,
                y=y_onda,
                vx=direcao * vel_onda,
                vy=0.0,
                largura=28,
                altura=altura_onda,
                dano=dano_onda,
                duracao=2.2,
                cor_principal=(255, 80, 35) if furia else (255, 110, 30),
                cor_nucleo=(255, 235, 150),
                furia=furia,
                knockback_x=self.kb_onda_x_base * mult_kb,
                knockback_y=self.kb_onda_y_base * mult_kb,
                on_hit_knockback=self.aplicar_knockback,
            )
            self.projeteis_boss.append(onda)

        if self.scene and hasattr(self.scene, "aplicar_screen_shake"):
            self.scene.aplicar_screen_shake(10.0, 0.22)

    def _atualizar_ataque_especial(self, dt: float) -> bool:
        """Executa o especial ativo. Retorna True se o especial assumiu o controle deste frame."""
        if self.ataque_especial_atual is None or not self.scene or not self.scene.jogador:
            return False

        jogador = self.scene.jogador
        self.timer_especial -= dt

        if self.ataque_especial_atual == "investida":
            if self.fase_especial == "telegrafo":
                self.vel_x = 0.0
                self._mudar_estado(EnemyState.IDLE)
                if self.timer_especial <= 0:
                    self.fase_especial = "execucao"
                    self.timer_especial = 0.26 if self.em_furia else 0.34
                    self.sword.Atk()
                    if self.scene.sfx:
                        self.scene.sfx.tocar_espada()
            elif self.fase_especial == "execucao":
                mult = 2.0 if self.em_furia else 1.0
                mult_kb = 1.35 if self.em_furia else 1.0
                vel_dash = self.vel_investida_base * mult
                dano_dash = int(self.dano_investida_base * mult)

                self.pos_x += self.dir_investida * vel_dash * dt
                self.rect.x = int(self.pos_x)
                self._mudar_estado(EnemyState.ATTACKING)

                if (
                    not self.ja_atingiu_investida
                    and jogador.vivo
                    and self.rect.colliderect(jogador.rect)
                ):
                    self.ja_atingiu_investida = True
                    if jogador.take_damage(dano_dash):
                        self.aplicar_knockback(
                            self.dir_investida,
                            self.kb_investida_x_base * mult_kb,
                            self.kb_investida_y_base * mult_kb,
                            duracao=0.32,
                        )

                if self.timer_especial <= 0:
                    self.ataque_especial_atual = None

            self.current_animation.update(dt)
            self.sprite = self.current_animation.get_current_frame()
            self.image_rect = spritesheet.align_image_to_collision(
                self.sprite, self.rect, self.anchor, (self.c_offset_x, self.c_offset_y)
            )
            return True

        if self.ataque_especial_atual == "onda_choque":
            self.vel_y = min(self.vel_y + self.gravidade * 1.25 * dt, self.vel_terminal)
            self.pos_y += self.vel_y * dt
            self.rect.y = int(self.pos_y)

            from colisao import obter_tiles_proximos

            tiles = obter_tiles_proximos(self, self.scene.salas)
            tocou_chao = False
            for tipo, tile_rect, sala, _, _ in tiles:
                if tipo > 0 and tipo not in sala.tiles_especiais["todos"] and self.rect.colliderect(tile_rect):
                    if self.vel_y > 0:
                        self.rect.bottom = tile_rect.top
                        self.pos_y = float(self.rect.y)
                        self.vel_y = 0.0
                        tocou_chao = True

            if tocou_chao and not self.slam_impactou:
                self.slam_impactou = True
                self._gerar_ondas_chao()
                self.timer_especial = 0.25

            if self.slam_impactou and self.timer_especial <= 0:
                self.ataque_especial_atual = None

            self.current_animation.update(dt)
            self.sprite = self.current_animation.get_current_frame()
            self.image_rect = spritesheet.align_image_to_collision(
                self.sprite, self.rect, self.anchor, (self.c_offset_x, self.c_offset_y)
            )
            return True

        return False

    def _desenhar_contorno_sprite(
        self,
        tela: pygame.Surface,
        cam_x: float,
        cam_y: float,
        cor: tuple[int, int, int] = (255, 60, 60),
        espessura: int = 2,
    ):
        if self.sprite is None:
            return

        if self._ultimo_sprite_outline is not self.sprite:
            self._ultimo_sprite_outline = self.sprite
            mascara = pygame.mask.from_surface(self.sprite, threshold=127)
            self._pontos_outline_cache = mascara.outline()

        if len(self._pontos_outline_cache) >= 3:
            off_x = int(self.image_rect.x - cam_x)
            off_y = int(self.image_rect.y - cam_y)
            pontos_tela = [(px + off_x, py + off_y) for px, py in self._pontos_outline_cache]
            pygame.draw.lines(tela, cor, True, pontos_tela, espessura)

    def atualizar(self, dt):
        if not self.vivo or not self.scene or not self.scene.jogador:
            return

        jogador = self.scene.jogador

        # Mantém o Boss parado e em idle durante qualquer cutscene
        if getattr(self, "em_cutscene", False) or getattr(jogador, "em_cutscene", False):
            self.vel_x = 0.0
            self.ataque_especial_atual = None
            self._knockback_jogador = None
            if hasattr(self, "sword"):
                self.sword.atk = False
                self.sword.ativo = False

            self.vel_y = min(self.vel_y + self.gravidade * dt, self.vel_terminal)
            self.pos_y += self.vel_y * dt
            self.rect.y = int(self.pos_y)

            from colisao import obter_tiles_proximos

            for tipo, tile_rect, sala, _, _ in obter_tiles_proximos(self, self.scene.salas):
                if tipo > 0 and tipo not in sala.tiles_especiais["todos"] and self.rect.colliderect(tile_rect):
                    if self.vel_y > 0:
                        self.rect.bottom = tile_rect.top
                        self.pos_y = float(self.rect.y)
                        self.vel_y = 0.0

            self._mudar_estado(EnemyState.IDLE)
            self.current_animation = self.animations["idle"]
            self.current_animation.update(dt)
            self.sprite = self.current_animation.get_current_frame()
            self.image_rect = spritesheet.align_image_to_collision(
                self.sprite, self.rect, self.anchor, (self.c_offset_x, self.c_offset_y)
            )
            return

        if self._knockback_jogador is not None:
            if not self._knockback_jogador.atualizar(dt, jogador, self.scene.salas):
                self._knockback_jogador = None

        self._tempo_aura += dt
        self._aplicar_atributos_fase()

        self.particulas.atualizar(dt)
        self.projeteis_boss = [
            p for p in self.projeteis_boss if p.atualizar(dt, self.scene, self.particulas)
        ]

        self.cd_global_especial = max(0.0, self.cd_global_especial - dt)
        self.cd_investida = max(0.0, self.cd_investida - dt)
        self.cd_onda_choque = max(0.0, self.cd_onda_choque - dt)
        self.cd_cura = max(0.0, self.cd_cura - dt)

        vida_antes_golpe = getattr(jogador, "vida", 0)

        if self._atualizar_ataque_especial(dt):
            self.sword.others = self.scene.entidades  # type: ignore
            self.sword.atualizar(dt)
            if self.sword.ativo and getattr(jogador, "vida", 0) < vida_antes_golpe:
                mult_kb = 1.35 if self.em_furia else 1.0
                dir_kb = 1 if jogador.rect.centerx >= self.rect.centerx else -1
                self.aplicar_knockback(
                    dir_kb,
                    self.kb_espada_x_base * mult_kb,
                    self.kb_espada_y_base * mult_kb,
                )
            return

        dist_x = jogador.rect.centerx - self.rect.centerx
        dist_y = jogador.rect.centery - self.rect.centery
        abs_dx = abs(dist_x)
        dir_x = -1 if dist_x < 0 else 1

        if (
            self.estado is not EnemyState.HEALING
            and not self.sword.ativo
            and abs_dx <= self.raio_perceguicao
            and abs(dist_y) <= 260
        ):
            # Cura somente quando estiver com metade ou menos da vida
            if (
                self.vida <= self.vida_maxima * 0.5
                and self.curas_restantes > 0
                and self.cd_cura <= 0.0
                and abs_dx > 130
            ):
                if self.iniciar_cura():
                    self.curas_restantes -= 1
                    self.cd_cura = 15.0
                    self.cd_global_especial = 2.0 * (0.5 if self.em_furia else 1.0)
                    return

            if self.cd_global_especial <= 0.0:
                opcoes: list[str] = []
                if 130 <= abs_dx <= 380 and self.cd_investida <= 0.0:
                    opcoes.append("investida")
                if abs_dx <= 280 and self.cd_onda_choque <= 0.0:
                    opcoes.append("onda_choque")

                if opcoes:
                    escolha = random.choice(opcoes)
                    if escolha == "investida":
                        self._iniciar_investida(dir_x)
                        return
                    elif escolha == "onda_choque":
                        self._iniciar_onda_choque()
                        return

        vida_antes_golpe = getattr(jogador, "vida", 0)
        super().atualizar(dt)

        if getattr(jogador, "vida", 0) < vida_antes_golpe:
            mult_kb = 1.35 if self.em_furia else 1.0
            dir_kb = 1 if jogador.rect.centerx >= self.rect.centerx else -1
            self.aplicar_knockback(
                dir_kb,
                self.kb_espada_x_base * mult_kb,
                self.kb_espada_y_base * mult_kb,
            )

    def draw(self, tela, cam_x=0, cam_y=0):
        if not self.vivo:
            return

        super().draw(tela, cam_x, cam_y)

        if self.em_furia:
            pulso = 0.5 + 0.5 * math.sin(self._tempo_aura * 9.0)
            vermelho = int(205 + 50 * pulso)
            brilho = int(25 + 45 * pulso)
            espessura = 3 if (self.ataque_especial_atual == "investida" and self.fase_especial == "telegrafo") else 2
            self._desenhar_contorno_sprite(
                tela, cam_x, cam_y, cor=(vermelho, brilho, brilho), espessura=espessura
            )
        elif self.ataque_especial_atual == "investida" and self.fase_especial == "telegrafo":
            self._desenhar_contorno_sprite(tela, cam_x, cam_y, cor=(255, 50, 50), espessura=3)

        for projetil in self.projeteis_boss:
            projetil.desenhar(tela, cam_x, cam_y)

        self.particulas.desenhar(tela, cam_x, cam_y)