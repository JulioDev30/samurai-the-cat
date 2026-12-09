import math
from coletaveis.coletavel import Coletavel
import arte_e_animacao.spritesheet as spritesheet


class Moeda(Coletavel):
    def __init__(self, x, y, w, h, valor):
        super().__init__(x, y, w, h, "Moeda Iene", 0.3)
        self.valor = 10  # valor de cada moeda do mapa
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/Moeda_coletavel.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, w, h, 0.3)
        self.image_rect = self.sprite.get_rect(center=self.rect.center)
        self._pos_x = float(self.rect.x)
        self._pos_y = float(self.rect.y)

    def atualizar(self, dt):
        super().atualizar(dt)

        if self.coletado or not self.scene or not self.scene.jogador:
            return

        jogador = self.scene.jogador
        raio_ima = getattr(jogador, "raio_ima", 0)
        if raio_ima <= 0:
            self._pos_x = float(self.rect.x)
            self._pos_y = float(self.rect.y)
            return

        dx = jogador.rect.centerx - self.rect.centerx
        dy = jogador.rect.centery - self.rect.centery
        distancia = math.hypot(dx, dy)

        if 0 < distancia <= raio_ima:
            # Acelera conforme chega mais perto do jogador
            velocidade = 340.0 + (1.0 - distancia / raio_ima) * 280.0
            self._pos_x += (dx / distancia) * velocidade * dt
            self._pos_y += (dy / distancia) * velocidade * dt
            self.rect.x = int(round(self._pos_x))
            self.rect.y = int(round(self._pos_y))
            if hasattr(self, "pos_x"):
                self.pos_x = self._pos_x
            if hasattr(self, "pos_y"):
                self.pos_y = self._pos_y
            if hasattr(self, "image_rect"):
                self.image_rect.center = self.rect.center
        else:
            self._pos_x = float(self.rect.x)
            self._pos_y = float(self.rect.y)

    def coletar(self):
        if self.coletado:
            return

        super().coletar()  # Chama o método coletar da classe base para marcar como coletado

        if self.scene and hasattr(self.scene, "particulas") and self.scene.particulas:
            self.scene.particulas.emitir_coleta_moeda(self.rect.centerx, self.rect.centery)

        if self.scene and self.scene.sfx:
            self.scene.sfx.tocar_moeda()

        if not self.scene or not self.scene.jogador:
            print("Cena ou jogador não definido. Não é possível coletar a moeda.")
            return
        if hasattr(self.scene.jogador, 'moedas'):
            self.scene.jogador.moedas += self.valor  # type: ignore
            print(f"Moeda coletada! Valor: {self.valor}. Total de moedas: {self.scene.jogador.moedas}")  # type: ignore
