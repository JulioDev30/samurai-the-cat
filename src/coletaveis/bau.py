from coletaveis.coletavel import Coletavel
import arte_e_animacao.spritesheet as spritesheet
import pygame
from subtitle import criar_subtitulo
from typing import TYPE_CHECKING
import drops

if TYPE_CHECKING:
    from scene import Scene

BAU_DISTANCE = 150


class Bau(Coletavel):
    def __init__(self, x, y, w, h):
        self.scale = 0.16
        super().__init__(x, y, w, h, "bau", self.scale, requer_interacao=True, distancia_interacao=BAU_DISTANCE)

        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/sheet_bau_1.png")
        frame_w = sprite_sheet.image.get_width() // 2
        frame_h = sprite_sheet.image.get_height() // 2

        self.frames = [
            sprite_sheet.get_scaled_image(0,       0,       frame_w, frame_h, self.scale),  # 11 (fechado)
            sprite_sheet.get_scaled_image(frame_w, 0,       frame_w, frame_h, self.scale),  # 12 (abrindo 1)
            sprite_sheet.get_scaled_image(0,       frame_h, frame_w, frame_h, self.scale),  # 21 (abrindo 2)
            sprite_sheet.get_scaled_image(frame_w, frame_h, frame_w, frame_h, self.scale),  # 22 (aberto)
        ]

        self.sprite = self.frames[0]
        self.rect = self.sprite.get_rect(midbottom=self.rect.midbottom)

        self.abrindo = False
        self.aberto = False
        self.tempo_abertura = 0
        self.duracao_frame_ms = 90

    def coletar(self):
        if self.abrindo or self.aberto:
            return

        super().coletar()

        # Mantém o baú visível no mapa e trava nova interação
        self.coletado = False
        self.requer_interacao = False
        self.abrindo = True
        self.tempo_abertura = pygame.time.get_ticks()

        if self.scene and self.scene.sfx:
            self.scene.sfx.tocar_bau()

        if not self.scene or self.scene.jogador is None:
            return

        valores = [5, 25, 90, 15, 20]
        drops.gerar_drop(self.scene, self.x, self.y, valores)

    def _atualizar_frame_animacao(self):
        if not self.abrindo:
            return

        decorrido = pygame.time.get_ticks() - self.tempo_abertura
        indice = decorrido // self.duracao_frame_ms

        if indice >= len(self.frames) - 1:
            self.sprite = self.frames[-1]  # Trava no frame 22 (aberto)
            self.abrindo = False
            self.aberto = True
        else:
            self.sprite = self.frames[indice]

    def draw(self, tela, cam_x=0, cam_y=0):
        self._atualizar_frame_animacao()

        rect_tela = pygame.Rect(
            self.rect.x - cam_x,
            self.rect.y - cam_y,
            self.rect.width,
            self.rect.height,
        )
        if self.sprite is not None:
            tela.blit(self.sprite, rect_tela)
        else:
            pygame.draw.rect(tela, (255, 140, 0), rect_tela, border_radius=6)

        if self.scene and (self.scene.All_colision_debug or self.scene.Coletables_colision_debug):
            pygame.draw.rect(tela, (0, 255, 200), rect_tela, 1)

        # Só mostra "[E] Abrir" enquanto estiver fechado
        if not self.abrindo and not self.aberto:
            fonte = getattr(self.scene, "fonte_ui", None) or pygame.font.Font(None, 24)
            if self.scene and self.scene.jogador is not None:
                criar_subtitulo(self.scene.jogador, self, BAU_DISTANCE, fonte, rect_tela, tela, "E", "Abrir")
