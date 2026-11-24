import os
import pygame
import mapa
from config import LARGURA_TELA, ALTURA_TELA


class ParallaxBackground:
    def __init__(self, fase_inicial=None):
        self.fase_carregada = None
        self.imagem_escalada: pygame.Surface | None = None
        self.fator_x = 0.15
        self.fator_y = 0.08
        self._cache_imagens: dict[str, pygame.Surface | None] = {}
        self.carregar_fase(fase_inicial if fase_inicial is not None else mapa.fase)

    def _criar_fallback(self, cor_fallback):
        surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA))
        surf.fill(cor_fallback)
        r, g, b = cor_fallback
        cor_horizonte = (min(255, r + 14), min(255, g + 14), min(255, b + 18))
        pygame.draw.rect(surf, cor_horizonte, (0, int(ALTURA_TELA * 0.65), LARGURA_TELA, int(ALTURA_TELA * 0.35)))
        return surf

    def _carregar_imagem_bruta(self, caminho):
        if not caminho:
            return None
        if caminho in self._cache_imagens:
            return self._cache_imagens[caminho]

        if os.path.exists(caminho):
            try:
                img = pygame.image.load(caminho).convert()
                self._cache_imagens[caminho] = img
                return img
            except Exception as erro:
                print(f"[AVISO] Falha ao carregar fundo parallax '{caminho}': {erro}")

        self._cache_imagens[caminho] = None
        return None

    def _preparar_imagem(self, img_bruta, cor_fallback):
        if img_bruta is None:
            return self._criar_fallback(cor_fallback)

        w, h = img_bruta.get_size()
        if w <= 0 or h <= 0:
            return self._criar_fallback(cor_fallback)

        if h != ALTURA_TELA:
            escala = ALTURA_TELA / h
            nova_largura = max(1, int(w * escala))
            return pygame.transform.scale(img_bruta, (nova_largura, ALTURA_TELA))

        return img_bruta

    def carregar_fase(self, fase_alvo):
        if fase_alvo == self.fase_carregada and self.imagem_escalada is not None:
            return

        self.fase_carregada = fase_alvo
        cfg = mapa.obter_fundo_parallax(fase_alvo)

        self.fator_x = cfg.get("fator_x", 0.15)
        self.fator_y = cfg.get("fator_y", 0.08)
        cor_fallback = cfg.get("cor_fallback", (20, 20, 32))

        img_bruta = self._carregar_imagem_bruta(cfg.get("imagem"))
        self.imagem_escalada = self._preparar_imagem(img_bruta, cor_fallback)

    def desenhar(self, tela, cam_x, cam_y, fase_atual=None):
        fase_usar = fase_atual if fase_atual is not None else mapa.fase
        if fase_usar != self.fase_carregada or self.imagem_escalada is None:
            self.carregar_fase(fase_usar)

        img = self.imagem_escalada
        if img is None:
            return

        w = img.get_width()
        if w <= 0:
            return

        # Movimento lento em relação à câmera por estar ao fundo
        desloc_x = -(cam_x * self.fator_x) % w
        desloc_y = int(-(cam_y * self.fator_y) * 0.2)

        x_atual = desloc_x - w
        while x_atual < LARGURA_TELA:
            tela.blit(img, (int(x_atual), desloc_y))
            x_atual += w