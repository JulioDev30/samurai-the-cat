"""
    Funções para gerenciar os efeitos sonoros e música de fundo,
    carregando os arquivos e controlando volumes independetes.
"""
import os
import pygame

RAIZ_PROJETO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

class GerenciarSFX:
    ARQUIVOS_SFX = {
        "passo": ("assets/sounds/sound_effects/footstep_grass.wav"),
        "moeda": ("assets/sounds/sound_effects/coin.wav"),
        "pulo": ("assets/sounds/sound_effects/jump.wav"),
        "espada": ("assets/sounds/sound_effects/attack_sword.wav"),
        "nigiri": ("assets/sounds/sound_effects/nigiri.wav"),
        "coletar_nigiri": ("assets/sounds/sound_effects/coleta_nigiri.wav"), 
        "bau": ("assets/sounds/sound_effects/open_chest.wav"),
        "portal": ("assets/sounds/sound_effects/portal.wav"),
        "maneki neko": ("assets/sounds/sound_effects/maneki_neko.wav")
    }

    def __init__(self, volume_sfx: float = 1.0, volume_mestre: float = 1.0, num_canais: int = 16):
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

        # num_canais serve como um limite de quantos efeitos podem tocar ao mesmo tempo
        pygame.mixer.set_num_channels(max(8, num_canais))

        self.sons: dict[str, pygame.mixer.Sound] = {}
        self.volume_sfx: float = 1.0
        self.volume_mestre: float = 1.0

        self.canal_passo = pygame.mixer.Channel(1)
        self.canal_moeda = pygame.mixer.Channel(2)
        pygame.mixer.set_reserved(3)

        self.tempo_parado = 0.0
        self.tolerancia_parada = 0.08  # ignora micro-oscilações de 1 frame no chão

        for chave, rel_path in self.ARQUIVOS_SFX.items():
            caminho = os.path.normpath(os.path.join(RAIZ_PROJETO, rel_path))
            if os.path.exists(caminho):
                self.sons[chave] = pygame.mixer.Sound(caminho)
            else:
                print(f"[ÁUDIO] SFX '{chave}' não encontrado: {caminho}") # Erro ao não encontrar o arquivo

        self.som_passo = self.sons.get("passo")
        self.definir_volume(volume_sfx=volume_sfx, volume_mestre=volume_mestre)

    def definir_volume(self, volume_sfx: float | None = None, volume_mestre: float | None = None):
        # O valume vai ficar no intervalo 0.0 -> 1.0
        if volume_sfx is not None:
            self.volume_sfx = max(0.0, min(1.0, volume_sfx))
        if volume_mestre is not None:
            self.volume_mestre = max(0.0, min(1.0, volume_mestre))

        volume_final = self.volume_sfx * self.volume_mestre
        for som in self.sons.values():
            som.set_volume(volume_final)

    def tocar(self, nome: str):
        som = self.sons.get(nome)
        if som is not None:
            som.play()
            print(f"[ÁUDIO] Tocando SFX: {nome}")
        else:
            print(f"[ÁUDIO] SFX '{nome}' não encontrado.")

    def tocar_moeda(self):
        som = self.sons.get("moeda")
        if som is not None:
            self.canal_moeda.play(som)

    def tocar_espada(self):
        self.tocar("espada")

    def tocar_pulo(self):
        self.tocar("pulo")

    def tocar_nigiri(self):
        self.tocar("nigiri")

    def tocar_bau(self):
        self.tocar("bau")

    def tocar_coletar_nigiri(self):
        self.tocar("coletar_nigiri")

    def tocar_maneki_neko(self):
        self.tocar("maneki neko")
        
    def tocar_portal(self):
        self.tocar("portal")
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

    def parar_todos(self):
        self.canal_passo.stop()
        pygame.mixer.stop()

class GerenciadorMusica:
    TRILHAS_POR_FASE = {
        0: ("assets/sounds/background/fase_vila.ogg"),
        1: ("assets/sounds/background/fase_floresta.ogg"),
        2: ("assets/sounds/background/fase_batalha.ogg"),
        3: ("assets/sounds/background/fase_fogo.ogg"),
    }

    def __init__(self, volume_musica: float = 1.0, volume_mestre: float = 1.0):
        self.fase_atual: int | None = None
        self.faixa_atual: str | None = None
        self.volume_musica: float = 1.0
        self.volume_mestre: float = 1.0
        self.definir_volume(volume_musica=volume_musica, volume_mestre=volume_mestre)

    def definir_volume(self, volume_musica: float | None = None, volume_mestre: float | None = None):
        if volume_musica is not None:
            self.volume_musica = max(0.0, min(1.0, volume_musica))
        if volume_mestre is not None:
            self.volume_mestre = max(0.0, min(1.0, volume_mestre))

        pygame.mixer.music.set_volume(self.volume_musica * self.volume_mestre)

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
        pygame.mixer.music.set_volume(self.volume_musica * self.volume_mestre)
        pygame.mixer.music.play(loops=-1, fade_ms=600)
        self.faixa_atual = caminho
        print(f"[ÁUDIO] Trocou para Fase {fase}: {caminho}")
