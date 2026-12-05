from coletaveis.coletavel import Coletavel
import spritesheet

class Nigiri(Coletavel):
    def __init__(self, x, y, w, h, percentual_cura):
        super().__init__(x, y, w, h, "Nigiri")
        self.percentual_cura = percentual_cura
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/sushi_coletavel.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, w, h, 0.4)

    def coletar(self):
        if self.coletado:
            return
        super().coletar()  # Chama o método coletar da classe base para marcar como coletado

        if self.scene and self.scene.sfx:
            self.scene.sfx.tocar_nigiri()

        if not self.scene or not self.scene.jogador:
            print("Cena ou jogador não definido. Não é possível coletar o Nigiri.")
            return
        if not hasattr(self.scene.jogador, 'vida') or not hasattr(self.scene.jogador, 'vida_maxima'):
            print("O jogador não possui atributos de vida. Não é possível coletar o Nigiri.")
            return
        cura = int(self.scene.jogador.vida_maxima * self.percentual_cura) // 100 # type: ignore
        self.scene.jogador.vida += cura# type: ignore
        if self.scene.jogador.vida > self.scene.jogador.vida_maxima:# type: ignore
            self.scene.jogador.vida = self.scene.jogador.vida_maxima# type: ignore
