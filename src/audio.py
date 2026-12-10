"""
Funções para gerenciar os efeitos sonoros e música de fundo,
carregando os arquivos e controlando volumes independentes.
"""

import os
import sys
import pygame

if getattr(sys, "frozen", False):
    RAIZ_PROJETO = sys._MEIPASS
else:
    RAIZ_PROJETO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class GerenciarSFX:
    ARQUIVOS_SFX = {
        "passo":          {"arquivo": "assets/sounds/sound_effects/footstep_grass.wav", "volume": 0.45},
        "moeda":          {"arquivo": "assets/sounds/sound_effects/coin.wav",           "volume": 0.40},
        "pulo":           {"arquivo": "assets/sounds/sound_effects/jump.wav",           "volume": 0.45},
        "espada":         {"arquivo": "assets/sounds/sound_effects/attack_sword.wav",   "volume": 0.25},
        "nigiri":         {"arquivo": "assets/sounds/sound_effects/nigiri.wav",         "volume": 0.45},
        "coletar_nigiri": {"arquivo": "assets/sounds/sound_effects/coleta_nigiri.wav",  "volume": 0.45},
        "bau":            {"arquivo": "assets/sounds/sound_effects/open_chest.wav",     "volume": 0.35},
        "portal":         {"arquivo": "assets/sounds/sound_effects/portal.wav",         "volume": 0.50},
        "maneki neko":    {"arquivo": "assets/sounds/sound_effects/maneki_neko.wav",    "volume": 0.35},
        "npc_voz":        {"arquivo": "assets/sounds/sound_effects/sans.wav",           "volume": 0.25},
        "receber_dano":   {"arquivo": "assets/sounds/sound_effects/receber_dano.wav",   "volume": 0.50},
        "selecionar":     {"arquivo": "assets/sounds/sound_effects/select_menu.wav",    "volume": 0.50},
        "loja":           {"arquivo": "assets/sounds/sound_effects/buy.wav",            "volume": 0.40},
        "select_save":    {"arquivo": "assets/sounds/sound_effects/efeito_tambor.wav",  "volume": 0.30},
        "dash":           {"arquivo": "assets/sounds/sound_effects/dash_vento.wav",     "volume": 0.10},
        "ondas_praia":    {"arquivo": "assets/sounds/sound_effects/ondas_praia.wav",    "volume": 0.30},
    }

    def __init__(self, volume_sfx: float = 1.0, volume_mestre: float = 1.0, num_canais: int = 16):
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

        pygame.mixer.set_num_channels(max(8, num_canais))

        self.sons: dict[str, pygame.mixer.Sound] = {}
        self.volume_sfx: float = 1.0
        self.volume_mestre: float = 1.0

        self.canal_passo = pygame.mixer.Channel(1)
        self.canal_moeda = pygame.mixer.Channel(2)
        self.canal_ambiente = pygame.mixer.Channel(3)
        pygame.mixer.set_reserved(3)

        self.tempo_parado = 0.0
        self.tolerancia_parada = 0.08

        for chave, dados in self.ARQUIVOS_SFX.items():
            caminho = os.path.normpath(os.path.join(RAIZ_PROJETO, dados["arquivo"]))
            if os.path.exists(caminho):
                self.sons[chave] = pygame.mixer.Sound(caminho)
            else:
                print(f"[ÁUDIO] SFX '{chave}' não encontrado: {caminho}")

        self.som_passo = self.sons.get("passo")
        self.definir_volume(volume_sfx=volume_sfx, volume_mestre=volume_mestre)

    def definir_volume(self, volume_sfx: float | None = None, volume_mestre: float | None = None):
        if volume_sfx is not None:
            self.volume_sfx = max(0.0, min(1.0, volume_sfx))
        if volume_mestre is not None:
            self.volume_mestre = max(0.0, min(1.0, volume_mestre))

        volume_final = self.volume_sfx * self.volume_mestre
        for chave, som in self.sons.items():
            vol_individual = self.ARQUIVOS_SFX[chave]["volume"]
            som.set_volume(max(0.0, min(1.0, volume_final * vol_individual)))

    def tocar_ondas_praia(self):
        som = self.sons.get("ondas_praia")
        if som is not None and not self.canal_ambiente.get_busy():
            self.canal_ambiente.play(som, loops=-1, fade_ms=1000)

    def parar_ondas_praia(self, fade_ms: int = 800):
        if self.canal_ambiente.get_busy():
            self.canal_ambiente.fadeout(fade_ms)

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

    def tocar_voz_npc(self, nome_som: str = "npc_voz"):
        self.tocar(nome_som)

    def tocar_dano(self):
        self.tocar("receber_dano")

    def tocar_selecionar(self):
        self.tocar("selecionar")

    def tocar_compra(self):
        self.tocar("loja")

    def tocar_sele_save(self):
        self.tocar("select_save")

    def tocar_dash(self):
        self.tocar("dash")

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
        self.canal_moeda.stop()
        self.canal_ambiente.stop()
        pygame.mixer.stop()


class GerenciadorMusica:
    TRILHAS_POR_FASE = {
        -1: "assets/sounds/background/fase_vila.ogg",
        0: "assets/sounds/background/fase_vila.ogg",
        1: "assets/sounds/background/fase_floresta.ogg",
        2: "assets/sounds/background/fase_caverna.ogg",
        3: "assets/sounds/background/fase_fogo.ogg",
        4: "assets/sounds/background/fase_praia.ogg",
    }
    TRILHA_BOSS = "assets/sounds/background/Djavan-Nem-Um-Dia-_-VERSÃO-8-BIT-_.ogg"

    def __init__(self, volume_musica: float = 1.0, volume_mestre: float = 1.0):
        self.fase_atual: int | None = None
        self.faixa_atual: str | None = None
        self.em_boss_fight: bool = False
        self.volume_musica: float = 1.0
        self.volume_mestre: float = 1.0
        self.definir_volume(volume_musica=volume_musica, volume_mestre=volume_mestre)

    def definir_volume(self, volume_musica: float | None = None, volume_mestre: float | None = None):
        if volume_musica is not None:
            self.volume_musica = max(0.0, min(1.0, volume_musica))
        if volume_mestre is not None:
            self.volume_mestre = max(0.0, min(1.0, volume_mestre))

        pygame.mixer.music.set_volume(self.volume_musica * self.volume_mestre)

    def _tocar_arquivo(self, arquivo: str, fade_ms: int = 600) -> bool:
        caminho = os.path.normpath(os.path.join(RAIZ_PROJETO, arquivo))

        if caminho == self.faixa_atual and pygame.mixer.music.get_busy():
            return True

        if not os.path.exists(caminho):
            print(f"[ÁUDIO] ERRO: Arquivo não encontrado em: {caminho}")
            return False

        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

        pygame.mixer.music.load(caminho)
        pygame.mixer.music.set_volume(self.volume_musica * self.volume_mestre)
        pygame.mixer.music.play(loops=-1, fade_ms=fade_ms)
        self.faixa_atual = caminho
        return True

    def iniciar_boss_fight(self, fade_ms: int = 400):
        if self.em_boss_fight and pygame.mixer.music.get_busy():
            return
        if self._tocar_arquivo(self.TRILHA_BOSS, fade_ms=fade_ms):
            self.em_boss_fight = True
            print(f"[ÁUDIO] Trocou para música de Boss Fight: {self.TRILHA_BOSS}")

    def encerrar_boss_fight(self, retomar_fase: bool = True, fade_ms: int = 800):
        if not self.em_boss_fight:
            return
        self.em_boss_fight = False
        self.faixa_atual = None

        if retomar_fase and self.fase_atual is not None:
            fase = self.fase_atual
            self.fase_atual = None
            self.atualizar(fase)
        else:
            pygame.mixer.music.fadeout(fade_ms)

    def atualizar(self, fase: int):
        if self.em_boss_fight:
            self.fase_atual = fase
            return

        if fase == self.fase_atual and pygame.mixer.music.get_busy():
            return

        arquivo = self.TRILHAS_POR_FASE.get(fase)
        if arquivo is None:
            print(f"[ÁUDIO] Nenhuma trilha configurada para a fase {fase}")
            return

        if self._tocar_arquivo(arquivo, fade_ms=600):
            self.fase_atual = fase
            print(f"[ÁUDIO] Trocou para Fase {fase}: {self.faixa_atual}")
