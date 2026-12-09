from __future__ import annotations

import os
import pygame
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
    ):
        self.x = float(x)
        self.y = float(y)
        self.largura = int(largura)
        self.altura = int(altura)
        self.scale = float(scale)
        self.cor = cor
        self.npc_file = npc_file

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
        
        self.current_animation: Animation  = self.animacoes["idle_left"]  # Animação atual do NPC

        # O JSON define as falas e o retrato de cada personagem.
        caminho_dialogo = os.path.join(NPC_FOLDER_LOCATION, self.npc_file)
        dados_dialogo = carregar_json(caminho_dialogo)
        self.dialogo = Dialogo(dados_dialogo)

        self.fala_atual: tuple[str, str] | None = None
        self.dialogo_ativo = False
        self._tecla_e_anterior = False
        self._fonte_padrao: pygame.font.Font | None = None

        # Controle do efeito de digitação
        self.letras_visiveis: int = 0
        self.timer_letra: float = 0.0
        self.velocidade_texto: float = 0.040 # Velocidade da fala
        
        self.anchor = spritesheet.Anchor.BOTTOM_CENTER
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)
        
        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)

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
            if self. letras_visiveis < len(texto_atual):
                self.letras_visiveis = len(texto_atual)
                return

        if not self.dialogo_ativo:
            self.dialogo.reiniciar()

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
        if not self.dialogo_ativo or self.fala_atual is None:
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



# class NPC:
#     def __init__(
#         self,
#         x,
#         y,
#         npc_file,
#         largura=40,
#         altura=60,
#         cor=(100, 200, 255),
#         sprite_path=None,
#         scale=1.0,
#     ):
#         self.x = float(x)
#         self.y = float(y)
#         self.largura = int(largura)
#         self.altura = int(altura)
#         self.scale = float(scale)
#         self.cor = cor
#         self.rect = pygame.Rect(
#             int(self.x),
#             int(self.y),
#             max(1, int(self.largura * self.scale)),
#             max(1, int(self.altura * self.scale)),
#         )

#         self.npc_file = npc_file
#         self.scene: Scene | None = None
#         self.sprite_sheet: spritesheet.Spritesheet | None = None
#         self.sprite: pygame.Surface | None = self._carregar_sprite(sprite_path)

#         self.falas: list[str] = self._carregar_falas(npc_file)
#         self.indice_fala: int = 0
#         self.dialogo_ativo: bool = False
#         self._tecla_e_anterior: bool = False

#     def _carregar_sprite(self, sprite_path: str | None) -> pygame.Surface | None:
#         if not sprite_path or not os.path.exists(sprite_path):
#             return None
#         try:
#             self.sprite_sheet = spritesheet.Spritesheet(sprite_path)
#             imagem = self.sprite_sheet.get_scaled_image(
#                 0, 0, self.largura, self.altura, self.scale
#             )
#             if imagem is not None:
#                 self.rect = imagem.get_rect(topleft=(int(self.x), int(self.y)))
#             return imagem
#         except Exception as erro:
#             print(f"[AVISO] Falha ao carregar sprite do NPC '{sprite_path}': {erro}")
#             return None

#     def _resolver_caminho_fala(self, npc_file: str) -> str:
#         if os.path.isabs(npc_file) or npc_file.startswith(NPC_FOLDER_LOCATION):
#             return npc_file
#         return os.path.join(NPC_FOLDER_LOCATION, npc_file)

#     def _carregar_falas(self, npc_file: str) -> list[str]:
#         caminho = self._resolver_caminho_fala(npc_file)
#         if not os.path.exists(caminho):
#             print(f"[AVISO] Arquivo de fala não encontrado: '{caminho}'")
#             return ["..."]
#         try:
#             with open(caminho, "r", encoding="utf-8") as arquivo:
#                 linhas = [linha.strip() for linha in arquivo.read().splitlines() if linha.strip()]
#             return linhas if linhas else ["..."]
#         except Exception as erro:
#             print(f"[ERRO] Falha ao ler falas de '{caminho}': {erro}")
#             return ["..."]


#     def interagir(self, jogador):
#         if jogador is None:
#             return

#         distancia = Subtitle.distancia_ate_jogador(self, jogador)
#         if distancia > NPC_TALK_DISTANCE:
#             self.dialogo_ativo = False
#             if hasattr(jogador, "show_message"):
#                 jogador.show_message("Preciso chegar mais perto")
#             return

#         if not self.dialogo_ativo:
#             self.dialogo_ativo = True
#             self.indice_fala = 0
#         else:
#             self.indice_fala += 1
#             if self.indice_fala >= len(self.falas):
#                 self.indice_fala = 0
#                 self.dialogo_ativo = False

#     def atualizar(self, dt: float):
#         if self.scene is None or self.scene.jogador is None:
#             return

#         jogador = self.scene.jogador
#         distancia = Subtitle.distancia_ate_jogador(self, jogador)

#         if self.dialogo_ativo and distancia > NPC_TALK_DISTANCE * 1.2:
#             self.dialogo_ativo = False

#         teclas = pygame.key.get_pressed()
#         pressionou_e = teclas[pygame.K_e] and not self._tecla_e_anterior
#         self._tecla_e_anterior = bool(teclas[pygame.K_e])

#         if pressionou_e and distancia <= NPC_TALK_DISTANCE:
#             self.interagir(jogador)

#     def desenhar(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
#         rect_tela = pygame.Rect(
#             self.rect.x - cam_x,
#             self.rect.y - cam_y,
#             self.rect.width,
#             self.rect.height,
#         )

#         if self.sprite is not None:
#             tela.blit(self.sprite, rect_tela)
#         else:
#             pygame.draw.rect(tela, self.cor, rect_tela, border_radius=4)

#         if self.scene and (self.scene.All_colision_debug or self.scene.Entities_colision_debug):
#             pygame.draw.rect(tela, (255, 255, 0), rect_tela, 1)

#         fonte = getattr(self.scene, "fonte_ui", None) or pygame.font.Font(None, 24)

#         # Indicador "[E] Falar" quando o jogador está perto e o diálogo não está aberto
#         if not self.dialogo_ativo and self.scene and self.scene.jogador is not None:
#             Subtitle.criar_subtitulo(self.scene.jogador, self, NPC_TALK_DISTANCE, fonte, rect_tela, tela, "E", "Falar")

#         # Caixa de fala ativa
#         if self.dialogo_ativo and self.falas:
#             texto_atual = self.falas[self.indice_fala]
#             superficie_texto = fonte.render(texto_atual, True, (255, 255, 255))

#             pad_x, pad_y = 12, 8
#             caixa_w = superficie_texto.get_width() + pad_x * 2
#             caixa_h = superficie_texto.get_height() + pad_y * 2
#             caixa_x = rect_tela.centerx - caixa_w // 2
#             caixa_y = rect_tela.top - caixa_h - 10

#             caixa_rect = pygame.Rect(caixa_x, caixa_y, caixa_w, caixa_h)
#             pygame.draw.rect(tela, (15, 18, 28), caixa_rect, border_radius=6)
#             pygame.draw.rect(tela, (220, 225, 240), caixa_rect, width=1, border_radius=6)
#             tela.blit(superficie_texto, (caixa_x + pad_x, caixa_y + pad_y))
