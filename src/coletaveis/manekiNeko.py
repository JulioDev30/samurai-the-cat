from coletaveis.coletavel import Coletavel
import pygame #provisório, para criar hitbox e testar uma feature

class ManekiNeko(Coletavel):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h, "Maneki Neko")
        #aqui vai gerar uma hitbox genérica, precisa implementar o sprite dps
        self.sprite = pygame.Surface((int(self.rect.width), int(self.rect.height)))
        self.sprite.fill((255, 215, 0))

    def coletar(self):
        super().coletar()  # Chama o método coletar da classe base para marcar como coletado
        if not self.scene or not self.scene.jogador:
            return 
        
        if hasattr(self.scene.jogador, 'manekinekos'):
            self.scene.jogador.manekinekos += 1# type: ignore
            print(f"Maneki-neko coletado! Total: {self.scene.jogador.manekinekos}")