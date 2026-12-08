import math
import random
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from scene import Scene
import pygame
import arte_e_animacao.spritesheet as spritesheet
from subtitle import distancia_ate_jogador


class Coletavel:
    def __init__(
        self,
        x,
        y,
        w,
        h,
        tipo,
        scale=0.3,
        requer_interacao=False,
        distancia_interacao=150,
        rotacao_3d: bool = True,
        velocidade_giro: float = 3.2,
        espessura_3d: int = 3,
        cor_borda: tuple[int, int, int] = (95, 70, 30),
        amplitude_flutuacao: float = 3.0,
        velocidade_flutuacao: float = 3.5,
    ):
        self.x = x
        self.y = y
        self.tipo = tipo
        self.width = w
        self.height = h
        self.scale = scale
        self.spr_scale = scale
        self.rect = pygame.Rect(x, y, self.width * scale, self.height * scale)
        self.scene: Scene | None = None
        self.coletado = False
        self.requer_interacao = requer_interacao
        self.distancia_interacao = distancia_interacao
        self._tecla_e_anterior = False
        self.sprite_sheet: spritesheet.Spritesheet | None = None
        self.sprite: pygame.Surface | None = None
        self.anchor = spritesheet.Anchor.BOTTOM_CENTER
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)

        # Configurações do efeito 3D
        self.rotacao_3d = rotacao_3d
        self.velocidade_giro = velocidade_giro
        self.espessura_3d = espessura_3d
        self.cor_borda = cor_borda
        self.amplitude_flutuacao = amplitude_flutuacao
        self.velocidade_flutuacao = velocidade_flutuacao
        self._angulo_3d = random.uniform(0.0, math.tau)
        self._tempo_3d = random.uniform(0.0, math.tau)

    def set_sprite_for_Sprite_sheet(self, sprite_sheet: spritesheet.Spritesheet):
        self.sprite_sheet = sprite_sheet
        self.sprite = self.sprite_sheet.get_scaled_image(0, 0, self.width, self.height, self.spr_scale)

    def coletar(self):
        if not self.coletado:
            self.coletado = True
            print("Coletável coletado!")

    def atualizar(self, dt):
        if self.coletado:
            return

        if self.rotacao_3d:
            self._tempo_3d += dt
            self._angulo_3d = (self._angulo_3d + self.velocidade_giro * dt) % math.tau

        if not self.scene or not self.scene.jogador:
            return

        jogador = self.scene.jogador

        if self.requer_interacao:
            tecla_e = bool(pygame.key.get_pressed()[pygame.K_e])
            pressionou_e = tecla_e and not self._tecla_e_anterior
            self._tecla_e_anterior = tecla_e

            distancia = distancia_ate_jogador(self, jogador)
            if pressionou_e and distancia <= self.distancia_interacao:
                self.coletar()
        else:
            if self.rect.colliderect(jogador.rect):
                self.coletar()

    def _gerar_sprite_3d(self, sprite_original: pygame.Surface) -> tuple[pygame.Surface, float]:
        largura_orig, altura_orig = sprite_original.get_size()
        if largura_orig <= 0 or altura_orig <= 0:
            return sprite_original, 0.0

        # 1. Compressão horizontal (cos) e espelhamento ao mostrar o verso
        fator_giro = math.cos(self._angulo_3d)
        escala_x = abs(fator_giro)
        nova_largura = max(2, int(largura_orig * escala_x))

        sprite_face = (
            pygame.transform.flip(sprite_original, True, False)
            if fator_giro < 0
            else sprite_original
        )
        sprite_rot = pygame.transform.scale(sprite_face, (nova_largura, altura_orig))

        # 2. Superfície do mesmo tamanho original para manter o centro alinhado
        saida = pygame.Surface((largura_orig, altura_orig), pygame.SRCALPHA)
        centro_x = largura_orig // 2
        centro_y = altura_orig // 2

        # 3. Espessura lateral 3D
        if self.espessura_3d > 0 and escala_x < 0.92:
            direcao = -1 if math.sin(self._angulo_3d) >= 0 else 1
            desloc_x = int(direcao * self.espessura_3d * (1.0 - escala_x * 0.5))
            if desloc_x != 0:
                mascara = pygame.mask.from_surface(sprite_rot)
                lateral = mascara.to_surface(
                    setcolor=(*self.cor_borda, 255),
                    unsetcolor=(0, 0, 0, 0),
                )
                saida.blit(lateral, lateral.get_rect(center=(centro_x + desloc_x, centro_y)))

        # 4. Sprite principal
        rect_rot = sprite_rot.get_rect(center=(centro_x, centro_y))
        saida.blit(sprite_rot, rect_rot)

        # 5. Brilho especular ao ficar de frente
        if escala_x > 0.94:
            brilho = sprite_rot.copy()
            brilho.fill((40, 40, 30, 0), special_flags=pygame.BLEND_RGB_ADD)
            saida.blit(brilho, rect_rot)

        offset_y = math.sin(self._tempo_3d * self.velocidade_flutuacao) * self.amplitude_flutuacao
        return saida, offset_y

    def draw(self, tela, cam_x=0, cam_y=0):
        if self.coletado or not self.sprite:
            return

        if self.rotacao_3d:
            sprite_final, offset_y = self._gerar_sprite_3d(self.sprite)
        else:
            sprite_final, offset_y = self.sprite, 0.0

        rect_img_tela = sprite_final.get_rect(
            center=(self.rect.centerx - cam_x, self.rect.centery - cam_y + offset_y)
        )
        tela.blit(sprite_final, rect_img_tela)

        if not self.scene:
            return
        if self.scene.All_colision_debug or self.scene.Coletables_colision_debug:
            rect_c_tela = pygame.Rect(
                self.rect.x - cam_x,
                self.rect.y - cam_y,
                self.rect.width,
                self.rect.height,
            )
            pygame.draw.rect(tela, (0, 255, 0), rect_c_tela, 1)
