from coletaveis.coletavel import Coletavel

class ManekiNeko(Coletavel):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h, "Maneki Neko")

    def coletar(self):
        super().coletar()  # Chama o método coletar da classe base para marcar como coletado
        if not self.scene or not self.scene.jogador:
            return 
        
        if hasattr(self.scene.jogador, 'maneki_neko'):
            self.scene.jogador.maneki_neko += 1# type: ignore