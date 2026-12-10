from __future__ import annotations

import os
import random
import re
import pygame
import mapa
from arte_e_animacao.Animation import Animation
import arte_e_animacao.spritesheet as spritesheet
from subtitle import criar_subtitulo, distancia_ate_jogador
from typing import TYPE_CHECKING
from dialogo import Dialogo
from lJson import carregar_json

if TYPE_CHECKING:
    from scene import Scene
    from arte_e_animacao.spritesheet import Spritesheet


NPC_FOLDER_LOCATION = "assets/falas_npc"
NPC_TALK_DISTANCE = 150

# Guarda as falas que ja ocorreram para interações especificas
ESTADO_FALAS_LOJISTA: dict = {
    "falou_primeira_vez": set(),
    "falas_ocorridas": {},
    "perdeu_boss": False,
    "venceu_run": False,
    "runs_jogadas": 0,
    "runs_vencidas": 0,
}


def registrar_derrota_boss():
    ESTADO_FALAS_LOJISTA["perdeu_boss"] = True


def registrar_vitoria_run():
    ESTADO_FALAS_LOJISTA["venceu_run"] = True


def registrar_resultado_run_vila(venceu: bool):
    ESTADO_FALAS_LOJISTA["runs_jogadas"] = int(ESTADO_FALAS_LOJISTA.get("runs_jogadas", 0)) + 1
    if venceu:
        ESTADO_FALAS_LOJISTA["runs_vencidas"] = int(ESTADO_FALAS_LOJISTA.get("runs_vencidas", 0)) + 1


def exportar_estado_lojista() -> dict:
    return {
        "falou_primeira_vez": list(ESTADO_FALAS_LOJISTA["falou_primeira_vez"]),
        "falas_ocorridas": {
            int(fase): list(nums)
            for fase, nums in ESTADO_FALAS_LOJISTA["falas_ocorridas"].items()
        },
        "perdeu_boss": bool(ESTADO_FALAS_LOJISTA.get("perdeu_boss", False)),
        "venceu_run": bool(ESTADO_FALAS_LOJISTA.get("venceu_run", False)),
        "runs_jogadas": int(ESTADO_FALAS_LOJISTA.get("runs_jogadas", 0)),
        "runs_vencidas": int(ESTADO_FALAS_LOJISTA.get("runs_vencidas", 0)),
    }


def carregar_estado_lojista(dados: dict | None):
    ESTADO_FALAS_LOJISTA["falou_primeira_vez"] = set()
    ESTADO_FALAS_LOJISTA["falas_ocorridas"] = {}
    ESTADO_FALAS_LOJISTA["perdeu_boss"] = False
    ESTADO_FALAS_LOJISTA["venceu_run"] = False
    ESTADO_FALAS_LOJISTA["runs_jogadas"] = 0
    ESTADO_FALAS_LOJISTA["runs_vencidas"] = 0

    if not isinstance(dados, dict):
        return

    ESTADO_FALAS_LOJISTA["falou_primeira_vez"] = {
        int(f) for f in dados.get("falou_primeira_vez", [])
    }
    for fase, nums in dados.get("falas_ocorridas", {}).items():
        ESTADO_FALAS_LOJISTA["falas_ocorridas"][int(fase)] = {int(n) for n in nums}

    ESTADO_FALAS_LOJISTA["perdeu_boss"] = bool(dados.get("perdeu_boss", False))
    ESTADO_FALAS_LOJISTA["venceu_run"] = bool(dados.get("venceu_run", False))
    ESTADO_FALAS_LOJISTA["runs_jogadas"] = int(dados.get("runs_jogadas", 0))
    ESTADO_FALAS_LOJISTA["runs_vencidas"] = int(dados.get("runs_vencidas", 0))


def _buscar_arquivo_vila_por_numero(numero: int, fallback: str) -> str:
    """Procura arquivos da vila numerados (ex.: tutorial_vila_2.json, vila_2.json, fala_vila_2.json)."""
    if os.path.isdir(NPC_FOLDER_LOCATION):
        for prefixo in ("tutorial_vila", "vila", "fala_vila"):
            candidato = f"{prefixo}_{numero}.json"
            if os.path.isfile(os.path.join(NPC_FOLDER_LOCATION, candidato)):
                return candidato
    return fallback


def selecionar_fala_vila(arquivo_padrao: str | None = None) -> str:
    """
    Regras da Vila (fase 0):
    - Primeiro arquivo (antes de jogar/terminar uma run): tutorial_vila.json
    - Se perdeu a primeira run (runs_jogadas >= 1 e runs_vencidas == 0): arquivo 2
    - Se ganhou (runs_vencidas >= 1): arquivo 3
    """
    primeiro = arquivo_padrao or "tutorial_vila.json"
    runs_jogadas = int(ESTADO_FALAS_LOJISTA.get("runs_jogadas", 0))
    runs_vencidas = int(ESTADO_FALAS_LOJISTA.get("runs_vencidas", 0))

    if runs_vencidas >= 1:
        return _buscar_arquivo_vila_por_numero(3, "tutorial_vila_3.json")

    if runs_jogadas >= 1:
        return _buscar_arquivo_vila_por_numero(2, "tutorial_vila_2.json")

    return primeiro


def _listar_arquivos_loja_disponiveis(fase: int) -> dict[int, str]:
    """Retorna {numero: nome_arquivo} para todos os loja_fase{fase}_{n}.json existentes."""
    disponiveis: dict[int, str] = {}
    if not os.path.isdir(NPC_FOLDER_LOCATION):
        return disponiveis

    padrao = re.compile(rf"^loja_fase{fase}_(\d+)\.json$", re.IGNORECASE)
    for nome_arquivo in os.listdir(NPC_FOLDER_LOCATION):
        match = padrao.match(nome_arquivo)
        if match:
            caminho_completo = os.path.join(NPC_FOLDER_LOCATION, nome_arquivo)
            if os.path.isfile(caminho_completo):
                disponiveis[int(match.group(1))] = nome_arquivo

    return disponiveis


def selecionar_fala_lojista(fase: int) -> str:
    disponiveis = _listar_arquivos_loja_disponiveis(fase)
    if not disponiveis:
        return f"loja_fase{fase}_1.json"

    falou_primeira = fase in ESTADO_FALAS_LOJISTA["falou_primeira_vez"]
    ocorridas: set[int] = ESTADO_FALAS_LOJISTA["falas_ocorridas"].setdefault(fase, set())

    # Regra específica da Fase 4:
    # - Se venceu a run -> arquivo 3
    # - Senão, na primeira vez -> arquivo 1
    # - Depois, se perdeu contra o boss -> arquivo 2 (senão mantém o 1)
    if fase == 4:
        ESTADO_FALAS_LOJISTA["falou_primeira_vez"].add(4)

        if ESTADO_FALAS_LOJISTA.get("venceu_run", False) and 3 in disponiveis:
            ocorridas.add(3)
            return disponiveis[3]

        if not falou_primeira:
            if 1 in disponiveis:
                ocorridas.add(1)
                return disponiveis[1]

        if ESTADO_FALAS_LOJISTA.get("perdeu_boss", False) and 2 in disponiveis:
            ocorridas.add(2)
            return disponiveis[2]

        if 1 in disponiveis:
            ocorridas.add(1)
            return disponiveis[1]

    # 1. Primeira vez falando com o lojista nesta fase -> toca sempre o arquivo 1 (se existir)
    if not falou_primeira:
        ESTADO_FALAS_LOJISTA["falou_primeira_vez"].add(fase)
        if 1 in disponiveis:
            ocorridas.add(1)
            return disponiveis[1]

    # 2. Filtra apenas números que realmente possuem arquivo
    candidatos = list(disponiveis.keys())

    # 3. Na Fase 1, o arquivo 5 só pode ocorrer se o 4 já tiver ocorrido
    if fase == 1 and 5 in candidatos and 4 not in ocorridas:
        candidatos.remove(5)

    if not candidatos:
        candidatos = list(disponiveis.keys())

    escolhido = random.choice(candidatos)
    ocorridas.add(escolhido)
    return disponiveis[escolhido]


class NPC:
    def __init__(
        self,
        x,
        y,
        npc_file,
        largura=64,
        altura=80,
        cor=(100, 200, 255),
        scale=1.0,
        eh_lojista=False,
        eh_npc_vila=False,
        on_dialogo_lojista=None,
    ):
        self.x = float(x)
        self.y = float(y)
        self.largura = int(largura)
        self.altura = int(altura)
        self.scale = float(scale)
        self.cor = cor
        self.npc_file = npc_file
        self.eh_lojista = bool(eh_lojista)
        self.eh_npc_vila = bool(eh_npc_vila)
        self.on_dialogo_lojista = on_dialogo_lojista
        self._fala_lojista_sorteada = False
        self._fala_vila_definida = False

        self.scene: Scene | None = None

        self.rect = pygame.Rect(
            int(self.x),
            int(self.y),
            max(1, int(self.largura * self.scale)),
            max(1, int(self.altura * self.scale)),
        )

        # Sprite do NPC no mapa.
        self.sprite_sheet: Spritesheet | None = spritesheet.Spritesheet("assets/sprites/sprites_npcs/sprites vendedor.png")
        self.sprite = self.sprite_sheet.get_scaled_image(0, 0, self.largura, self.altura, self.scale)

        self.animacoes = {
            "idle_left": Animation(self.sprite_sheet.get_flipped_animation_frames(0, 0, self.largura, self.altura, 1, self.scale), frame_duration=0.1),
            "idle_right": Animation(self.sprite_sheet.get_animation_frames(0, 0, self.largura, self.altura, 1, self.scale), frame_duration=0.1),
            "laughter": Animation(self.sprite_sheet.get_animation_frames(0, 80, self.largura, self.altura, 3, self.scale), frame_duration=0.1),
            "talking_left": Animation(self.sprite_sheet.get_flipped_animation_frames(0, 80*2, self.largura+13, self.altura, 3, self.scale), frame_duration=0.3),
            "talking_right": Animation(self.sprite_sheet.get_animation_frames(0, 80*2, self.largura+13, self.altura, 3, self.scale), frame_duration=0.3),
        }

        self.current_animation: Animation = self.animacoes["idle_left"]

        self.dialogo: Dialogo | None = None
        if not self.eh_lojista and not self.eh_npc_vila and self.npc_file:
            self._carregar_arquivo_dialogo(self.npc_file)

        self.fala_atual: tuple[str, str] | None = None
        self.dialogo_ativo = False
        self._tecla_e_anterior = False
        self._fonte_padrao: pygame.font.Font | None = None

        # Controle do efeito de digitação
        self.letras_visiveis: int = 0
        self.timer_letra: float = 0.0
        self.velocidade_texto: float = 0.040

        self.anchor = spritesheet.Anchor.BOTTOM_CENTER
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)

        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)

    def _carregar_arquivo_dialogo(self, arquivo_json: str):
        self.npc_file = arquivo_json
        caminho_dialogo = os.path.join(NPC_FOLDER_LOCATION, arquivo_json)
        dados_dialogo = carregar_json(caminho_dialogo)
        self.dialogo = Dialogo(dados_dialogo)

    def interagir(self, jogador):
        if jogador is None:
            return

        distancia = distancia_ate_jogador(self, jogador)

        if distancia > NPC_TALK_DISTANCE:
            self.dialogo_ativo = False
            self.fala_atual = None

            if hasattr(jogador, "show_message"):
                jogador.show_message("Preciso chegar mais perto")
            return

        if self.dialogo_ativo and self.fala_atual is not None:
            _, texto_atual = self.fala_atual
            if self.letras_visiveis < len(texto_atual):
                self.letras_visiveis = len(texto_atual)
                return

        if not self.dialogo_ativo:
            # Na primeira vez em que o jogador inicia conversa com este lojista, escolhe a fala conforme as regras
            if self.eh_lojista and not self._fala_lojista_sorteada:
                arquivo_escolhido = selecionar_fala_lojista(mapa.fase)
                self._carregar_arquivo_dialogo(arquivo_escolhido)
                self._fala_lojista_sorteada = True
                if callable(self.on_dialogo_lojista):
                    self.on_dialogo_lojista()

            # Na vila (fase 0), seleciona a fala conforme o histórico de runs do jogador
            if self.eh_npc_vila and not self._fala_vila_definida:
                arquivo_escolhido = selecionar_fala_vila(self.npc_file)
                self._carregar_arquivo_dialogo(arquivo_escolhido)
                self._fala_vila_definida = True
                if callable(self.on_dialogo_lojista):
                    self.on_dialogo_lojista()

            if self.dialogo is not None:
                self.dialogo.reiniciar()

        if self.dialogo is None:
            return

        self.fala_atual = self.dialogo.proxima_fala()
        self.dialogo_ativo = self.fala_atual is not None
        self.letras_visiveis = 0
        self.timer_letra = 0.0

    def atualizar(self, dt: float):
        if self.scene is None or self.scene.jogador is None:
            return

        jogador = self.scene.jogador
        distancia = distancia_ate_jogador(self, jogador)

        if self.dialogo_ativo and distancia > NPC_TALK_DISTANCE * 1.2:
            self.dialogo_ativo = False
            self.fala_atual = None

        tecla_e = bool(pygame.key.get_pressed()[pygame.K_e])
        pressionou_e = tecla_e and not self._tecla_e_anterior
        self._tecla_e_anterior = tecla_e

        if pressionou_e and distancia <= NPC_TALK_DISTANCE:
            self.interagir(jogador)

        if self.dialogo_ativo and self.fala_atual is not None:
            _, texto = self.fala_atual
            if self.letras_visiveis < len(texto):
                self.timer_letra += dt
                while self.timer_letra >= self.velocidade_texto and self.letras_visiveis < len(texto):
                    self.timer_letra -= self.velocidade_texto
                    caractere = texto[self.letras_visiveis]
                    self.letras_visiveis += 1

                    if caractere.isalnum():
                        if self.scene and self.scene.sfx:
                            self.scene.sfx.tocar_voz_npc()
            self.current_animation = self.animacoes["talking_left"] if jogador.rect.centerx < self.rect.centerx else self.animacoes["talking_right"]
        else:
            self.current_animation = self.animacoes["idle_left"] if jogador.rect.centerx < self.rect.centerx else self.animacoes["idle_right"]

        self.current_animation.update(dt)
        self.sprite = self.current_animation.get_current_frame()

        self.image_rect = spritesheet.align_image_to_collision(
            self.sprite,
            self.rect,
            self.anchor
        )

    def desenhar_dialogo_ui(self, tela: pygame.Surface):
        if not self.dialogo_ativo or self.fala_atual is None or self.dialogo is None:
            return

        fonte = getattr(self.scene, "fonte_ui", None) if self.scene else None
        if fonte is None:
            if self._fonte_padrao is None:
                self._fonte_padrao = pygame.font.Font(None, 24)
            fonte = self._fonte_padrao

        personagem, texto = self.fala_atual
        self._desenhar_dialogo(tela, fonte, personagem, texto)

    def desenhar(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        rect_img_tela = pygame.Rect(
            self.image_rect.x - cam_x,
            self.image_rect.y - cam_y,
            self.image_rect.width,
            self.image_rect.height,
        )

        if self.sprite is not None:
            tela.blit(self.sprite, rect_img_tela)
        else:
            pygame.draw.rect(tela, self.cor, rect_img_tela, border_radius=4)

        if self.scene is None:
            return

        if self.scene.All_colision_debug or self.scene.Entities_colision_debug:
            pygame.draw.rect(tela, (255, 255, 0), rect_img_tela, width=1)

        fonte = getattr(self.scene, "fonte_ui", None)
        if fonte is None:
            if self._fonte_padrao is None:
                self._fonte_padrao = pygame.font.Font(None, 24)
            fonte = self._fonte_padrao

        if not self.dialogo_ativo and self.scene.jogador is not None:
            criar_subtitulo(
                self.scene.jogador,
                self,
                NPC_TALK_DISTANCE,
                fonte,
                rect_img_tela,
                tela,
                "E",
                "Falar",
            )

    def _quebrar_linhas(self, texto: str, fonte: pygame.font.Font, largura_texto: int) -> list[str]:
        linhas = []
        linha = ""

        for palavra in texto.split():
            candidata = f"{linha} {palavra}" if linha else palavra
            if linha and fonte.size(candidata)[0] > largura_texto:
                linhas.append(linha)
                linha = palavra
            else:
                linha = candidata

        if linha:
            linhas.append(linha)
        return linhas

    def _desenhar_dialogo(self, tela, fonte, personagem, texto_completo):
        retrato = self.dialogo.retratos.get(personagem)

        margem = 10
        padding = 12
        caixa_w = min(720, tela.get_width() - 2 * margem)

        espaco_retrato = 0
        altura_retrato = 0

        if retrato is not None:
            espaco_retrato = retrato.get_width() + padding
            altura_retrato = retrato.get_height()

        largura_texto = caixa_w - 2 * padding - espaco_retrato

        linhas_completas = self._quebrar_linhas(texto_completo, fonte, largura_texto)
        altura_linha = fonte.get_linesize()
        altura_texto = len(linhas_completas) * altura_linha
        caixa_h = 2 * padding + max(altura_retrato, altura_texto)

        caixa = pygame.Rect(0, 0, caixa_w, caixa_h)
        caixa.midbottom = (tela.get_width() // 2, tela.get_height() - margem)

        pygame.draw.rect(tela, (15, 18, 28), caixa, border_radius=6)
        pygame.draw.rect(tela, (220, 225, 240), caixa, width=1, border_radius=6)

        if retrato is not None:
            rect_retrato = retrato.get_rect(
                midleft=(caixa.left + padding, caixa.centery)
            )
            tela.blit(retrato, rect_retrato)

        texto_parcial = texto_completo[:self.letras_visiveis]
        linhas_visiveis = self._quebrar_linhas(texto_parcial, fonte, largura_texto)

        texto_x = caixa.left + padding + espaco_retrato
        texto_y = caixa.centery - altura_texto // 2

        for linha in linhas_visiveis:
            superficie = fonte.render(linha, True, (255, 255, 255))
            tela.blit(superficie, (texto_x, texto_y))
            texto_y += altura_linha