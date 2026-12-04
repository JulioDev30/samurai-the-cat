import os
import pygame

RAIZ_PROJETO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

class GerenciarSFX:
    def __init__(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)

        caminho = os.path.normpath(
            os.path.join(RAIZ_PROJETO, "assets/sounds/sound_effects/footstep_grass.wav")
        )
        self.som_passo = None
        self.canal_passo = pygame.mixer.Channel(1)
        self.tempo_parado = 0.0
        self.tolerancia_parada = 0.08  # ignora micro-oscilações de 1 frame no chão

        self.volume_base_passo = 0.35
        self.volume_global = 1.0

        if os.path.exists(caminho):
            self.som_passo =pygame.mixer.Sound(caminho)
            self.definir_volume(self.volume_global)
        else:
            print(f"[ÁUDIO] Passo não encontrado: {caminho}")

    def definir_volume(self, novo_volume: float):
        # O valume vai ficar no intervalo 0.0 -> 1.0
        self.volume_global = max(0.0, min(1.0, novo_volume))
        if self.som_passo:
            self.som_passo.set_volume(self.volume_base_passo * self.volume_global)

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
        0: ("assets/sounds/background/fase_vila.ogg"),
        1: ("assets/sounds/background/fase_floresta.ogg"),
        2: ("assets/sounds/background/fase_batalha.ogg"),
        3: ("assets/sounds/background/fase_fogo.ogg"),
    }

    def __init__(self):
        self.fase_atual: int | None = None
        self.faixa_atual: str | None = None
        self.volume_global: float = 1.0 # Variável que define o volume do jogo Juju

    def definir_volume(self, novo_volume: float):
        self.volume_global = max(0.0, min(1.0, novo_volume))
        pygame.mixer.music.set_volume(self.volume_global)

    def atualizar(self, fase: int):
        if fase == self.fase_atual and pygame.mixer.music.get_busy():
            return

        dados = self.TRILHAS_POR_FASE.get(fase)
        if dados is None:
            print(f"[ÁUDIO] Nenhuma trilha configurada para a fase {fase}")
            return

        arquivo = dados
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
        pygame.mixer.music.set_volume(self.volume_global)
        pygame.mixer.music.play(loops=-1, fade_ms=600)
        self.faixa_atual = caminho
        print(f"[ÁUDIO] Trocou para Fase {fase}: {caminho}")
