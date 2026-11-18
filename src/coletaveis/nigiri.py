from coletaveis.coletavel import Coletavel

class Nigiri(Coletavel):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h, "Nigiri")
        self.percentual_cura = self.percentual_cura

    def coletar(self):
        super().coletar()  # Chama o método coletar da classe base para marcar como coletado
        if not self.scene or not self.scene.jogador:
            print("Cena ou jogador não definido. Não é possível coletar o Nigiri.")
            return
        if not hasattr(self.scene.jogador, 'hp') or not hasattr(self.scene.jogador, 'hp_maximo'):
            print("O jogador não possui atributos de vida. Não é possível coletar o Nigiri.")
            return
        cura = int(self.scene.jogador.hp_maximo * self.percentual_cura)# type: ignore
        self.scene.jogador.hp += cura# type: ignore
        if self.scene.jogador.hp > self.scene.jogador.hp_maximo:# type: ignore
            self.scene.jogador.hp = self.scene.jogador.hp_maximo# type: ignore