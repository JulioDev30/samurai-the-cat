from coletaveis.coletavel import Coletavel
import arte_e_animacao.spritesheet as spritesheet

class Nigiri(Coletavel):
    def __init__(self, x, y, w, h, percentual_cura):
        super().__init__(x, y, w, h, "Nigiri", 0.4)
        self.percentual_cura = percentual_cura
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/sushi_coletavel.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, w, h, 0.4)

    def coletar(self):
        if self.coletado:
            return

        # if self.scene and self.scene.sfx:
        #     self.scene.sfx.tocar_coletar_nigiri()

        # if not self.scene or not self.scene.jogador:
        #     print("Cena ou jogador não definido. Não é possível coletar o Nigiri.")
        #     return
        # if not hasattr(self.scene.jogador, 'vida') or not hasattr(self.scene.jogador, 'vida_maxima'):
        #     print("O jogador não possui atributos de vida. Não é possível coletar o Nigiri.")
        #     return
        if hasattr(self.scene.jogador, 'nigiris'):
            if self.scene.jogador.nigiris >= 5:
                return
            super().coletar()  # Chama o método coletar da classe base para marcar como coletado
            self.scene.jogador.nigiris += 1# type: ignore
            self.scene.sfx.tocar_coletar_nigiri()
            print(f"nigiri coletado! Total: {self.scene.jogador.nigiris}")
        # cura = int(self.scene.jogador.vida_maxima * self.percentual_cura) // 100 # type: ignore
        # self.scene.jogador.vida += cura# type: ignore
        # if self.scene.jogador.vida > self.scene.jogador.vida_maxima:# type: ignore
        #     self.scene.jogador.vida = self.scene.jogador.vida_maxima# type: ignore