from coletaveis.coletavel import Coletavel
import arte_e_animacao.spritesheet as spritesheet

class Bau(Coletavel):
    def __init__(self, x, y, w, h):
        self.scale = 0.6  # Define a escala desejada para o sprite do baú
        super().__init__(x, y, w, h, "bau", self.scale)
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/sheet_bau_1.png")
        self.set_sprite_for_Sprite_sheet(sprite_sheet)

    def coletar(self):
        super().coletar()  # Chama o método coletar da classe base para marcar como coletado
        if not self.scene or not self.scene.jogador:
            print("Cena ou jogador não definido. Não é possível coletar a moeda.")
            return
        if hasattr(self.scene.jogador, 'moedas_atuais'):
            self.scene.jogador.moedas_atuais += self.valor # type: ignore
            print(f"Moeda coletada! Valor: {self.valor}. Total de moedas: {self.scene.jogador.moedas_atuais}")# type: ignore