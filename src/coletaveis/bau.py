from coletaveis.coletavel import Coletavel
import spritesheet

class Bau(Coletavel):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h, "bau", 0.3)
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/bau_coletavel.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, w, h, 0.6)

    def coletar(self):
        super().coletar()  # Chama o método coletar da classe base para marcar como coletado

        if self.scene and self.scene.sfx:
            self.scene.sfx.tocar_bau()

        if not self.scene or not self.scene.jogador:
            print("Cena ou jogador não definido. Não é possível coletar a moeda.")
            return
        if hasattr(self.scene.jogador, 'moedas_atuais'):
            self.scene.jogador.moedas_atuais += self.valor # type: ignore
            print(f"Moeda coletada! Valor: {self.valor}. Total de moedas: {self.scene.jogador.moedas_atuais}")# type: ignore
