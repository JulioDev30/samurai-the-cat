import pygame
import random


class PopupDano:
    _fonte_normal = None
    _fonte_critica = None
    CAMINHO_FONTE = "assets/sprites/ui/fonte_templo.ttf"

    @classmethod
    def _obter_fontes(cls):
        if cls._fonte_normal is None or cls._fonte_critica is None:
            cls._fonte_normal = pygame.font.Font(cls.CAMINHO_FONTE, 22)
            cls._fonte_critica = pygame.font.Font(cls.CAMINHO_FONTE, 30)
        return cls._fonte_normal, cls._fonte_critica

    def __init__(self, x: float, y: float, valor: int, critico: bool = False):
        self.x = x + random.uniform(-12, 12)
        self.y = y - 10
        self.critico = critico

        self.vel_y = -65.0 if critico else -45.0
        self.vel_x = random.uniform(-15, 15)
        self.duracao = 0.85 if critico else 0.65
        self.tempo = 0.0
        self.vivo = True

        fonte_normal, fonte_critica = self._obter_fontes()
        fonte = fonte_critica if critico else fonte_normal
        cor_texto = (255, 200, 40) if critico else (255, 255, 255)
        texto = f"{int(valor)}!" if critico else str(int(valor))

        self.surface = self._renderizar_com_contorno(fonte, texto, cor_texto, (20, 15, 15))

    def _renderizar_com_contorno(self, fonte, texto, cor_texto, cor_borda):
        base = fonte.render(texto, True, cor_texto)
        borda = fonte.render(texto, True, cor_borda)
        w, h = base.get_size()

        surf = pygame.Surface((w + 4, h + 4), pygame.SRCALPHA)
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)]:
            surf.blit(borda, (2 + dx, 2 + dy))
        surf.blit(base, (2, 2))
        return surf

    def update(self, dt: float):
        self.tempo += dt
        if self.tempo >= self.duracao:
            self.vivo = False
            return

        self.x += self.vel_x * dt
        self.y += self.vel_y * dt
        # Desacelera a subida aos poucos
        self.vel_y *= 0.94

    def draw(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        progresso = self.tempo / self.duracao
        # Começa a sumir nos últimos 40% do tempo
        alpha = 255 if progresso < 0.6 else int(255 * (1 - (progresso - 0.6) / 0.4))
        self.surface.set_alpha(max(0, alpha))

        rect = self.surface.get_rect(center=(int(self.x - cam_x), int(self.y - cam_y)))
        tela.blit(self.surface, rect)

class PopupTexto:
    _cache_fontes: dict[int, pygame.font.Font] = {}
    CAMINHO_FONTE = "assets/sprites/ui/fonte_templo.ttf"

    @classmethod
    def _obter_fonte(cls, tamanho: int) -> pygame.font.Font:
        if tamanho not in cls._cache_fontes:
            cls._cache_fontes[tamanho] = pygame.font.Font(cls.CAMINHO_FONTE, tamanho)
        return cls._cache_fontes[tamanho]

    def __init__(
        self,
        x: float,
        y: float,
        texto: str,
        cor: tuple[int, int, int] = (255, 255, 255),
        cor_borda: tuple[int, int, int] = (20, 15, 15),
        tamanho_fonte: int = 22,
        duracao: float = 0.85,
        vel_y: float = -45.0,
        espalhamento_x: float = 12.0,
    ):
        self.x = x + random.uniform(-espalhamento_x, espalhamento_x)
        self.y = y - 10
        self.texto = str(texto)

        self.vel_y = vel_y
        self.vel_x = random.uniform(-espalhamento_x, espalhamento_x)
        self.duracao = duracao
        self.tempo = 0.0
        self.vivo = True

        fonte = self._obter_fonte(tamanho_fonte)
        self.surface = self._renderizar_com_contorno(fonte, self.texto, cor, cor_borda)

    def _renderizar_com_contorno(
        self,
        fonte: pygame.font.Font,
        texto: str,
        cor_texto: tuple[int, int, int],
        cor_borda: tuple[int, int, int],
    ) -> pygame.Surface:
        base = fonte.render(texto, True, cor_texto)
        borda = fonte.render(texto, True, cor_borda)
        w, h = base.get_size()

        surf = pygame.Surface((w + 4, h + 4), pygame.SRCALPHA)
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)]:
            surf.blit(borda, (2 + dx, 2 + dy))
        surf.blit(base, (2, 2))
        return surf

    def update(self, dt: float):
        self.tempo += dt
        if self.tempo >= self.duracao:
            self.vivo = False
            return

        self.x += self.vel_x * dt
        self.y += self.vel_y * dt
        self.vel_y *= 0.94

    def draw(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        progresso = self.tempo / self.duracao
        alpha = 255 if progresso < 0.6 else int(255 * (1 - (progresso - 0.6) / 0.4))
        self.surface.set_alpha(max(0, alpha))

        rect = self.surface.get_rect(center=(int(self.x - cam_x), int(self.y - cam_y)))
        tela.blit(self.surface, rect)