from coletaveis.coletavel import Coletavel
import arte_e_animacao.spritesheet as spritesheet

class ManekiNeko(Coletavel):
    def __init__(self, x, y, w=0, h=0):
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/MANEKI NEKO COLETÁVEL.png")
        largura_real, altura_real = sprite_sheet.image.get_size()
        scale = 0.18

        super().__init__(x, y, largura_real, altura_real, "Maneki Neko", scale)
        self.sprite = sprite_sheet.get_scaled_image(0, 0, largura_real, altura_real, scale)

    def coletar(self):
        super().coletar()  # Chama o método coletar da classe base para marcar como coletado
        if not self.scene or not self.scene.jogador:
            return

        if hasattr(self.scene.jogador, 'manekinekos'):
            self.scene.jogador.manekinekos += 1# type: ignore
            if self.scene is not None and self.scene.sfx is not None:
                self.scene.sfx.tocar_maneki_neko()
            print(f"Maneki-neko coletado! Total: {self.scene.jogador.manekinekos}")
