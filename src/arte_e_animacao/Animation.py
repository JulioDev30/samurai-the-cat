import math
import random
import pygame


class Rotacao3DColetavel:
    """
    Aplica efeito pseudo-3D (rotação em eixo Y, espessura lateral,
    brilho especular e flutuação com sombra) em qualquer sprite ou Animation.
    """

    def __init__(
        self,
        velocidade_giro: float = 3.2,
        espessura_3d: int = 3,
        amplitude_flutuacao: float = 4.0,
        velocidade_flutuacao: float = 3.5,
        cor_borda: tuple[int, int, int] = (95, 70, 30),
        brilho_frente: bool = True,
        fase_aleatoria: bool = True,
    ):
        self.angulo = random.uniform(0.0, math.tau) if fase_aleatoria else 0.0
        self.tempo = random.uniform(0.0, math.tau) if fase_aleatoria else 0.0
        self.velocidade_giro = velocidade_giro
        self.espessura_3d = espessura_3d
        self.amplitude_flutuacao = amplitude_flutuacao
        self.velocidade_flutuacao = velocidade_flutuacao
        self.cor_borda = cor_borda
        self.brilho_frente = brilho_frente

    def update(self, dt: float):
        self.tempo += dt
        self.angulo = (self.angulo + self.velocidade_giro * dt) % math.tau

    def _gerar_lateral(self, sprite_escalado: pygame.Surface) -> pygame.Surface:
        mascara = pygame.mask.from_surface(sprite_escalado)
        return mascara.to_surface(
            setcolor=(*self.cor_borda, 255),
            unsetcolor=(0, 0, 0, 0),
        )

    def draw(
        self,
        superficie: pygame.Surface,
        sprite_original: pygame.Surface,
        centro_x: float,
        centro_y: float,
        desenhar_sombra: bool = True,
    ):
        largura_orig, altura_orig = sprite_original.get_size()
        if largura_orig <= 0 or altura_orig <= 0:
            return

        # 1. Projeção horizontal do giro (-1.0 a 1.0)
        fator_giro = math.cos(self.angulo)
        escala_x = abs(fator_giro)
        nova_largura = max(2, int(largura_orig * escala_x))

        # Espelha quando o objeto passa pelos 90° (mostrando o verso)
        sprite_face = (
            pygame.transform.flip(sprite_original, True, False)
            if fator_giro < 0
            else sprite_original
        )
        sprite_rot = pygame.transform.scale(sprite_face, (nova_largura, altura_orig))

        # 2. Flutuação vertical suave
        offset_y = math.sin(self.tempo * self.velocidade_flutuacao) * self.amplitude_flutuacao
        pos_y = centro_y + offset_y

        # 3. Sombra oval no chão (responde à altura da flutuação)
        if desenhar_sombra:
            fator_altura = (offset_y + self.amplitude_flutuacao) / max(1.0, self.amplitude_flutuacao * 2.0)
            larg_sombra = max(4, int(largura_orig * (0.45 + 0.30 * fator_altura)))
            alt_sombra = max(3, int(altura_orig * 0.16))

            sombra = pygame.Surface((larg_sombra, alt_sombra), pygame.SRCALPHA)
            pygame.draw.ellipse(
                sombra,
                (0, 0, 0, int(65 + 45 * fator_altura)),
                (0, 0, larg_sombra, alt_sombra),
            )
            superficie.blit(
                sombra,
                (int(centro_x - larg_sombra / 2), int(centro_y + altura_orig / 2 + 2)),
            )

        # 4. Espessura 3D (borda lateral visível durante o giro)
        if self.espessura_3d > 0 and escala_x < 0.92:
            direcao = -1 if math.sin(self.angulo) >= 0 else 1
            desloc_x = int(direcao * self.espessura_3d * (1.0 - escala_x * 0.5))
            if desloc_x != 0:
                lateral = self._gerar_lateral(sprite_rot)
                rect_lateral = lateral.get_rect(center=(int(centro_x + desloc_x), int(pos_y)))
                superficie.blit(lateral, rect_lateral)

        # 5. Sprite principal rotacionado
        rect_final = sprite_rot.get_rect(center=(int(centro_x), int(pos_y)))
        superficie.blit(sprite_rot, rect_final)

        # 6. Brilho metálico/especular ao passar de frente
        if self.brilho_frente and escala_x > 0.94:
            brilho = sprite_rot.copy()
            brilho.fill((40, 40, 30, 0), special_flags=pygame.BLEND_RGB_ADD)
            superficie.blit(brilho, rect_final)


class Animation:
    def __init__(
        self,
        frames: list[pygame.Surface],
        frame_duration: float = 0.1,
        loop: bool = True,
        efeito_3d: Rotacao3DColetavel | None = None,
    ):
        self.frames = frames
        self.frame_duration = frame_duration
        self.loop = loop
        self.current_frame = 0
        self.elapsed_time = 0.0
        self.finished = False
        self.paused = False
        self.efeito_3d = efeito_3d

    def update(self, dt: float):
        if self.efeito_3d is not None:
            self.efeito_3d.update(dt)

        if self.finished or self.paused:
            return

        self.elapsed_time += dt
        if self.elapsed_time > self.frame_duration:
            frames_to_advance = int(self.elapsed_time // self.frame_duration)
            self.elapsed_time %= self.frame_duration
            self.current_frame += frames_to_advance
            if self.current_frame >= len(self.frames):
                if self.loop:
                    self.current_frame %= len(self.frames)
                else:
                    self.current_frame = len(self.frames) - 1
                    self.finished = True

    def get_current_frame(self) -> pygame.Surface:
        return self.frames[self.current_frame]

    def draw_3d(
        self,
        superficie: pygame.Surface,
        centro_x: float,
        centro_y: float,
        desenhar_sombra: bool = True,
    ):
        """Desenha o frame atual com rotação 3D (se ativada) ou normal."""
        frame = self.get_current_frame()
        if self.efeito_3d is not None:
            self.efeito_3d.draw(superficie, frame, centro_x, centro_y, desenhar_sombra)
        else:
            rect = frame.get_rect(center=(int(centro_x), int(centro_y)))
            superficie.blit(frame, rect)

    def reset(self):
        self.current_frame = 0
        self.elapsed_time = 0.0
        self.finished = False
