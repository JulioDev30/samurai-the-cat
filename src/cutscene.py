from __future__ import annotations

from dataclasses import dataclass
import os
from typing import Callable, TYPE_CHECKING
import pygame
from arte_e_animacao.Animation import Animation
from dialogo import Dialogo
from lJson import carregar_json
from player import PlayerStates

if TYPE_CHECKING:
    from player import Player
    from scene import Scene


DIALOGO_FOLDER_LOCATION = "assets/falas_cutscene"


@dataclass
class PassoCutscene:
    tipo: str
    alvo_x: float | None = None
    delta_x: float | None = None
    duracao: float = 0.0
    direcao: int = 1
    animacao: str | None = None
    arquivo_fala: str | None = None
    fala: tuple[str, str] | None = None  # Fallback opcional: (personagem, texto)
    imagem: str | None = None  # Caminho de imagem única
    animacao_imagem: Animation | None = None  # Animação já montada com Animation
    frames_imagem: list[str] | None = None  # Lista de caminhos de frames para montar Animation
    duracao_frame: float = 0.12
    loop_imagem: bool = True
    texto_carregamento: str | None = "Carregando..."
    esperar_condicao: Callable[[Scene], bool] | None = None
    callback: Callable[[], None] | None = None
    velocidade_fator: float = 0.6


class Cutscene:
    def __init__(self, nome: str, passos: list[PassoCutscene], bloquear_hud: bool = False):
        self.nome = nome
        self.passos = list(passos)
        self.bloquear_hud = bloquear_hud

        self.indice_atual = 0
        self.tempo_passo = 0.0
        self.ativa = False
        self.concluida = False
        self._velocidade_original = 300.0
        self._tecla_e_anterior = False
        self._ultimo_x: float | None = None
        self._tempo_parado = 0.0

        self._dialogo_atual: Dialogo | None = None
        self._fala_atual: tuple[str, str] | None = None
        self._passo_dialogo_idx: int | None = None

        self._anim_imagem_atual: Animation | None = None
        self._frame_fonte_cache: pygame.Surface | None = None
        self._frame_escalado_cache: pygame.Surface | None = None
        self._tamanho_escalado: tuple[int, int] | None = None
        self._passo_imagem_idx: int | None = None

    def _resolver_caminho_fala(self, arquivo_fala: str) -> str:
        if os.path.isabs(arquivo_fala) or arquivo_fala.startswith(DIALOGO_FOLDER_LOCATION):
            return arquivo_fala
        return os.path.join(DIALOGO_FOLDER_LOCATION, arquivo_fala)

    def _montar_animacao_imagem(self, passo: PassoCutscene) -> Animation | None:
        if passo.animacao_imagem is not None:
            passo.animacao_imagem.reset()
            return passo.animacao_imagem

        if passo.frames_imagem:
            frames: list[pygame.Surface] = []
            for caminho in passo.frames_imagem:
                if not os.path.exists(caminho):
                    print(f"[AVISO] Frame de cutscene não encontrado: '{caminho}'")
                    continue
                try:
                    frames.append(pygame.image.load(caminho).convert_alpha())
                except Exception as erro:
                    print(f"[AVISO] Falha ao carregar frame '{caminho}': {erro}")
            if frames:
                return Animation(
                    frames=frames,
                    frame_duration=passo.duracao_frame,
                    loop=passo.loop_imagem,
                )

        if passo.imagem:
            if not os.path.exists(passo.imagem):
                print(f"[AVISO] Imagem de cutscene não encontrada: '{passo.imagem}'")
                return None
            try:
                img = pygame.image.load(passo.imagem).convert_alpha()
                return Animation(frames=[img], frame_duration=1.0, loop=True)
            except Exception as erro:
                print(f"[AVISO] Falha ao carregar imagem de cutscene '{passo.imagem}': {erro}")
                return None

        return None

    def _obter_frame_tela(self, largura: int, altura: int) -> pygame.Surface | None:
        if self._anim_imagem_atual is None or not self._anim_imagem_atual.frames:
            return None

        frame_atual = self._anim_imagem_atual.get_current_frame()
        if (
            self._frame_escalado_cache is None
            or self._frame_fonte_cache is not frame_atual
            or self._tamanho_escalado != (largura, altura)
        ):
            self._frame_escalado_cache = pygame.transform.smoothscale(
                frame_atual, (largura, altura)
            )
            self._frame_fonte_cache = frame_atual
            self._tamanho_escalado = (largura, altura)

        return self._frame_escalado_cache

    def _preparar_passo(self, passo: PassoCutscene):
        self._dialogo_atual = None
        self._fala_atual = None
        self._passo_dialogo_idx = self.indice_atual

        if passo.tipo == "fala":
            if passo.arquivo_fala:
                caminho = self._resolver_caminho_fala(passo.arquivo_fala)
                dados = carregar_json(caminho)
                self._dialogo_atual = Dialogo(dados)
                self._dialogo_atual.reiniciar()
                self._fala_atual = self._dialogo_atual.proxima_fala()
            elif passo.fala is not None:
                self._fala_atual = passo.fala

        elif passo.tipo in ("imagem", "carregamento"):
            self._passo_imagem_idx = self.indice_atual
            self._frame_fonte_cache = None
            self._frame_escalado_cache = None
            self._tamanho_escalado = None
            self._anim_imagem_atual = self._montar_animacao_imagem(passo)

    @staticmethod
    def _definir_cutscene_entidades(scene: Scene | None, ativa: bool):
        if scene is None:
            return
        for ent in getattr(scene, "entidades", []):
            if ent is not None and hasattr(ent, "em_cutscene"):
                ent.em_cutscene = ativa
                if ativa and hasattr(ent, "vel_x"):
                    ent.vel_x = 0.0

    def iniciar(self, jogador: Player):
        if not self.passos:
            self.concluida = True
            return

        for passo in self.passos:
            if passo.tipo == "mover_ate_x" and passo.delta_x is not None:
                passo.alvo_x = jogador.rect.centerx + passo.delta_x

        self.indice_atual = 0
        self.tempo_passo = 0.0
        self.ativa = True
        self.concluida = False
        self._velocidade_original = jogador.velocidade
        self._ultimo_x = float(jogador.rect.centerx)
        self._tempo_parado = 0.0

        # Limpa estados transitórios para o jogador pousar suavemente se estiver no ar
        jogador.em_cutscene = True
        jogador.dir_cutscene = 0
        jogador.vel_x = 0.0
        jogador.dando_dash = False
        jogador.dash_timer = 0.0
        jogador.na_escada = False
        jogador.knockback_vel_x = 0.0
        jogador.knockback_timer = 0.0

        if jogador.no_chao:
            jogador.estado = PlayerStates.IDLE
            jogador.current_animation = jogador.animations["idle"]
        else:
            jogador.estado = PlayerStates.FALLING
            jogador.current_animation = jogador.animations["jumping"]

        self._definir_cutscene_entidades(jogador.scene, True)
        self._preparar_passo(self.passos[0])

    def finalizar(self, jogador: Player):
        self.ativa = False
        self.concluida = True
        self._dialogo_atual = None
        self._fala_atual = None
        self._passo_dialogo_idx = None
        self._anim_imagem_atual = None
        self._frame_fonte_cache = None
        self._frame_escalado_cache = None
        self._tamanho_escalado = None
        self._passo_imagem_idx = None

        self._definir_cutscene_entidades(jogador.scene, False)

        jogador.em_cutscene = False
        jogador.dir_cutscene = 0
        jogador.velocidade = self._velocidade_original
        if jogador.vivo:
            jogador.estado = PlayerStates.IDLE if jogador.no_chao else PlayerStates.FALLING

    def atualizar(self, dt: float, jogador: Player, scene: Scene):
        if not self.ativa or self.concluida:
            return

        self._definir_cutscene_entidades(scene, True)

        if self.indice_atual >= len(self.passos):
            self.finalizar(jogador)
            return

        passo = self.passos[self.indice_atual]
        if self._passo_dialogo_idx != self.indice_atual and passo.tipo == "fala":
            self._preparar_passo(passo)
        elif self._passo_imagem_idx != self.indice_atual and passo.tipo in ("imagem", "carregamento"):
            self._preparar_passo(passo)

        self.tempo_passo += dt

        tecla_e = bool(pygame.key.get_pressed()[pygame.K_e])
        pressionou_e = tecla_e and not self._tecla_e_anterior
        self._tecla_e_anterior = tecla_e

        concluiu_passo = False

        if passo.tipo == "mover_ate_x" and passo.alvo_x is not None:
            jogador.velocidade = self._velocidade_original * passo.velocidade_fator
            diff = passo.alvo_x - jogador.rect.centerx

            if self._ultimo_x is not None and abs(jogador.rect.centerx - self._ultimo_x) < 1.5:
                self._tempo_parado += dt
            else:
                self._tempo_parado = 0.0
                self._ultimo_x = float(jogador.rect.centerx)

            estourou_tempo = passo.duracao > 0 and self.tempo_passo >= passo.duracao
            travou = self._tempo_parado >= 0.35

            if abs(diff) <= 6 or travou or estourou_tempo:
                jogador.dir_cutscene = 0
                jogador.vel_x = 0
                if jogador.no_chao:
                    jogador.estado = PlayerStates.IDLE
                self._tempo_parado = 0.0
                self._ultimo_x = None
                concluiu_passo = True
            else:
                jogador.dir_cutscene = 1 if diff > 0 else -1

        elif passo.tipo == "esperar":
            jogador.dir_cutscene = 0
            if jogador.no_chao and passo.animacao and passo.animacao in jogador.animations:
                jogador.current_animation = jogador.animations[passo.animacao]
            if self.tempo_passo >= passo.duracao:
                concluiu_passo = True

        elif passo.tipo == "virar":
            jogador.dir_cutscene = 0
            jogador.last_dir_x = 1 if passo.direcao >= 0 else -1
            if jogador.no_chao:
                jogador.current_animation = jogador.animations["idle"]
            concluiu_passo = True

        elif passo.tipo == "atacar":
            jogador.dir_cutscene = 0
            if self.tempo_passo <= dt * 1.5 and jogador.sword:
                jogador.sword.Atk()
                jogador.estado = PlayerStates.ATTACKING
            if not jogador.sword.ativo and self.tempo_passo >= max(passo.duracao, 0.25):
                concluiu_passo = True

        elif passo.tipo == "fala":
            jogador.dir_cutscene = 0
            if jogador.no_chao:
                jogador.current_animation = jogador.animations["idle"]

            avancou_por_tempo = passo.duracao > 0 and self.tempo_passo >= passo.duracao
            avancou_por_tecla = pressionou_e and self.tempo_passo > 0.15

            if avancou_por_tecla or avancou_por_tempo:
                if self._dialogo_atual is not None:
                    proxima = self._dialogo_atual.proxima_fala()
                    if proxima is not None:
                        self._fala_atual = proxima
                        self.tempo_passo = 0.0
                    else:
                        concluiu_passo = True
                else:
                    concluiu_passo = True

        elif passo.tipo in ("imagem", "carregamento"):
            jogador.dir_cutscene = 0
            jogador.vel_x = 0
            if jogador.no_chao:
                jogador.estado = PlayerStates.IDLE

            if self._anim_imagem_atual is not None:
                self._anim_imagem_atual.update(dt)

            condicao_ok = (
                passo.esperar_condicao(scene)
                if passo.esperar_condicao is not None
                else True
            )
            tempo_ok = (
                self.tempo_passo >= passo.duracao
                if passo.duracao > 0
                else (pressionou_e and self.tempo_passo > 0.15)
            )

            if condicao_ok and tempo_ok:
                concluiu_passo = True

        elif passo.tipo == "acao":
            jogador.dir_cutscene = 0
            if passo.callback:
                passo.callback()
            concluiu_passo = True

        if concluiu_passo:
            self.indice_atual += 1
            self.tempo_passo = 0.0
            self._ultimo_x = float(jogador.rect.centerx)
            self._tempo_parado = 0.0
            jogador.velocidade = self._velocidade_original

            if self.indice_atual >= len(self.passos):
                self.finalizar(jogador)
            else:
                self._preparar_passo(self.passos[self.indice_atual])

    def desenhar_ui(self, tela: pygame.Surface, fonte: pygame.font.Font):
        if not self.ativa or self.indice_atual >= len(self.passos):
            return

        largura, altura = tela.get_size()
        passo = self.passos[self.indice_atual]

        if passo.tipo in ("imagem", "carregamento"):
            tela.fill((8, 10, 16))
            img = self._obter_frame_tela(largura, altura)
            if img is not None:
                tela.blit(img, (0, 0))

            if passo.texto_carregamento:
                pontos = "." * (int(self.tempo_passo * 3) % 4)
                texto_surf = fonte.render(
                    f"{passo.texto_carregamento}{pontos}", True, (240, 245, 255)
                )
                sombra_surf = fonte.render(
                    f"{passo.texto_carregamento}{pontos}", True, (8, 10, 16)
                )
                pos_x = largura - texto_surf.get_width() - 28
                pos_y = altura - texto_surf.get_height() - 24
                tela.blit(sombra_surf, (pos_x + 2, pos_y + 2))
                tela.blit(texto_surf, (pos_x, pos_y))
            return

        barra_h = 36
        pygame.draw.rect(tela, (8, 10, 16), (0, 0, largura, barra_h))
        pygame.draw.rect(tela, (8, 10, 16), (0, altura - barra_h, largura, barra_h))

        if passo.tipo == "fala" and self._fala_atual is not None:
            personagem, texto = self._fala_atual
            retrato = (
                self._dialogo_atual.retratos.get(personagem)
                if self._dialogo_atual is not None
                else None
            )

            margem = 12
            padding = 12
            caixa_w = min(720, largura - 2 * margem)

            espaco_retrato = 0
            altura_retrato = 0
            if retrato is not None:
                espaco_retrato = retrato.get_width() + padding
                altura_retrato = retrato.get_height()

            largura_texto = caixa_w - 2 * padding - espaco_retrato
            linhas: list[str] = []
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

            altura_linha = fonte.get_linesize()
            altura_nome = altura_linha + 4
            altura_texto = len(linhas) * altura_linha
            caixa_h = max(92, 2 * padding + max(altura_retrato, altura_nome + altura_texto + 14))

            caixa = pygame.Rect(0, 0, caixa_w, caixa_h)
            caixa.midbottom = (largura // 2, altura - barra_h - 10)

            pygame.draw.rect(tela, (15, 18, 28), caixa, border_radius=6)
            pygame.draw.rect(tela, (220, 225, 240), caixa, width=1, border_radius=6)

            if retrato is not None:
                rect_retrato = retrato.get_rect(midleft=(caixa.left + padding, caixa.centery))
                tela.blit(retrato, rect_retrato)

            texto_x = caixa.left + padding + espaco_retrato
            texto_y = caixa.top + padding

            nome_surf = fonte.render(personagem, True, (255, 215, 110))
            tela.blit(nome_surf, (texto_x, texto_y))
            texto_y += altura_nome

            for linha_texto in linhas:
                superficie = fonte.render(linha_texto, True, (255, 255, 255))
                tela.blit(superficie, (texto_x, texto_y))
                texto_y += altura_linha

            dica = fonte.render("[E] Continuar", True, (170, 180, 200))
            tela.blit(dica, (caixa.right - dica.get_width() - 14, caixa.bottom - dica.get_height() - 8))