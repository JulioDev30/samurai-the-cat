from coletaveis.coletavel import Coletavel
import spritesheet

class Moeda(Coletavel):
    def __init__(self, x, y, w, h, valor):
        super().__init__(x, y, w, h, "Moeda Iene", 0.3)
        self.valor = valor
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/Moeda_coletavel.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, w, h, 0.3)

    def coletar(self):
        if self.coletado:
            return

        super().coletar()  # Chama o método coletar da classe base para marcar como coletado

        if self.scene and self.scene.sfx:
            self.scene.sfx.tocar_moeda()

        if not self.scene or not self.scene.jogador:
            print("Cena ou jogador não definido. Não é possível coletar a moeda.")
            return

        if hasattr(self.scene.jogador, 'moedas_atuais'):
            self.scene.jogador.moedas_atuais += self.valor # type: ignore
            print(f"Moeda coletada! Valor: {self.valor}. Total de moedas: {self.scene.jogador.moedas_atuais}")# type: ignore
