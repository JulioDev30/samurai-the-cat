import os
import pygame
import random

RAIZ_PROJETO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

class GerenciarSFX:
    def __init__(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)

        caminho = os.path.normpath(
            os.path.join(RAIZ_PROJETO, "assets/sounds/passos/passos_grama.wav")
        )
        self.som_passo = None
        self.canal_passo = pygame.mixer.Channel(1)
        self.tempo_parado = 0.0
        self.tolerancia_parada = 0.08  # ignora micro-oscilações de 1 frame no chão

        if os.path.exists(caminho):
            self.som_passo = pygame.mixer.Sound(caminho)
            self.som_passo.set_volume(0.35)
        else:
            print(f"[ÁUDIO] Passo não encontrado: {caminho}")

    def atualizar_passos(self, dt: float, andando: bool, no_chao: bool = True):
        if self.som_passo is None:
            return

        if andando and no_chao:
            self.tempo_parado = 0.0
            if not self.canal_passo.get_busy():
                self.canal_passo.play(self.som_passo, loops=-1)
        else:
            self.tempo_parado += dt
            if self.tempo_parado >= self.tolerancia_parada and self.canal_passo.get_busy():
                self.canal_passo.stop()

class GerenciadorMusica:
    TRILHAS_POR_FASE = {
        0: ("assets/sounds/background/fase_vila.ogg", 0.2),
        1: ("assets/sounds/background/fase_floresta.ogg", 0.2),
        2: ("assets/sounds/background/fase_batalha.ogg", 0.2),
        3: ("assets/sounds/background/fase_fogo.ogg", 0.2),
    }

    def __init__(self):
        self.fase_atual: int | None = None
        self.faixa_atual: str | None = None

    def atualizar(self, fase: int):
        if fase == self.fase_atual and pygame.mixer.music.get_busy():
            return

        self.fase_atual = fase
        dados = self.TRILHAS_POR_FASE.get(fase)
        if dados is None:
            print(f"[ÁUDIO] Nenhuma trilha configurada para a fase {fase}")
            return

        arquivo, volume = dados
        caminho = os.path.normpath(os.path.join(RAIZ_PROJETO, arquivo))

        if caminho == self.faixa_atual and pygame.mixer.music.get_busy():
            return

        if not os.path.exists(caminho):
            print(f"[ÁUDIO] ERRO: Arquivo não encontrado em: {caminho}")
            return

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.fadeout(200)
        pygame.mixer.music.load(caminho)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(loops=-1, fade_ms=600)
        self.faixa_atual = caminho
        print(f"[ÁUDIO] Trocou para Fase {fase}: {caminho}")