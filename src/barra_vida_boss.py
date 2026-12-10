import pygame
from config import LARGURA_TELA
from sala import TipoSala


class BarraVidaBoss:
    def __init__(self, escala=1):
        self.escala = escala
        self.fonte_nome = pygame.font.Font("assets/sprites/ui/fonte_templo.ttf", 18)

        self.moldura = self.carregar_escalar("assets/sprites/barra_de_vida_boss/moldura.png")
        self.barra_vermelha = self.carregar_escalar("assets/sprites/barra_de_vida_boss/barra vermelha.png")
        self.area_barra_vermelha = self.barra_vermelha.get_bounding_rect()
        self.barra_cinza = self.carregar_escalar("assets/sprites/barra_de_vida_boss/barra cinza.png")

    def carregar_escalar(self, caminho):
        img = pygame.image.load(caminho).convert_alpha()
        largura = int(img.get_width() * self.escala)
        altura = int(img.get_height() * self.escala)
        return pygame.transform.scale(img, (largura, altura))

    def _buscar_boss_ativo(self, scene):
        from boss import Boss

        boss_direto = getattr(scene, "boss", None)
        if isinstance(boss_direto, Boss):
            vida = getattr(boss_direto, "vida", getattr(boss_direto, "hp", 0))
            if vida > 0:
                return boss_direto

        for lista_nome in ("entidades", "enemies"):
            for entidade in getattr(scene, lista_nome, []):
                if isinstance(entidade, Boss):
                    vida = getattr(entidade, "vida", getattr(entidade, "hp", 0))
                    if vida > 0:
                        return entidade
        return None

    def _esta_em_sala_combate(self, scene) -> bool:
        jogador = getattr(scene, "jogador", None)
        salas = getattr(scene, "salas", None)
        if jogador is None or not salas:
            return False

        coord = jogador.sala_atual_coord()
        sala = salas.get(coord)
        if sala is None:
            return False

        return sala.tipo == TipoSala.COMBATE

    def desenhar(self, tela, scene):
        if not self._esta_em_sala_combate(scene):
            return

        boss = self._buscar_boss_ativo(scene)
        if not boss:
            return

        vida_atual = getattr(boss, "vida", getattr(boss, "hp", 0))
        vida_max = getattr(boss, "vida_maxima", getattr(boss, "max_hp", 100))

        proporcao = max(0.0, min(1.0, vida_atual / vida_max)) if vida_max > 0 else 0.0

        margem_inferior = 36
        hud_x = (LARGURA_TELA - self.moldura.get_width()) // 2
        hud_y = tela.get_height() - self.moldura.get_height() - margem_inferior
        pos_barra = (hud_x, hud_y)

        # 1. Barra cinza completa no fundo
        tela.blit(self.barra_cinza, pos_barra)

        # 2. Barra vermelha recortada exatamente pela área útil
        area_recorte = self.area_barra_vermelha.copy()
        area_recorte.width = int(area_recorte.width * proporcao)
        if area_recorte.width > 0:
            pos_vermelha = (pos_barra[0] + area_recorte.x, pos_barra[1] + area_recorte.y)
            tela.blit(self.barra_vermelha, pos_vermelha, area_recorte)

        # 3. Moldura por cima
        tela.blit(self.moldura, pos_barra)

        # 4. Nome do Boss centralizado logo abaixo da moldura
        nome_boss = getattr(boss, "nome", "Junior Kun")
        sombra = self.fonte_nome.render(nome_boss, True, (0, 0, 0))
        texto = self.fonte_nome.render(nome_boss, True, (255, 255, 255))
        nome_x = hud_x + (self.moldura.get_width() - texto.get_width()) // 2
        nome_y = hud_y + self.moldura.get_height() + 4
        tela.blit(sombra, (nome_x + 2, nome_y + 2))
        tela.blit(texto, (nome_x, nome_y))