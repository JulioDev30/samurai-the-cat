import os
import pygame

RAIZ_PROJETO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class GerenciadorMusica:
    TRILHAS_POR_FASE = {
        0: ("assets/sounds/fase_vila.ogg", 0.2),
        1: ("assets/sounds/fase_floresta.ogg", 0.2),
        2: ("assets/sounds/fase_batalha.ogg", 0.2),
        3: ("assets/sounds/fase_fogo.ogg", 0.2),
    }

    def __init__(self):
        self.fase_atual: int | None = None
        self.faixa_atual: str | None = None

    def atualizar(self, fase: int):
        # Se continua na mesma fase e a música já está tocando, não faz nada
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