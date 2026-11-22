from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from scene import Scene
import enemy

class SpawnPoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.scene: Scene | None = None
        self.spawn_count = 0
        print(f"SpawnPoint criado na posição ({self.x}, {self.y})")
    
    def atualizar(self, dt):
        if self.scene is None:
            return
        if self.spawn_count < 1:  # Limita a quantidade de inimigos spawnados
            if self.scene.jogador is not None:
                if abs(self.scene.jogador.rect.x - self.x) < 1000:  # Verifica se o jogador está a uma distância segura
                    print(f"Spawnando inimigo na posição ({self.x}, {self.y})")
                    self.scene.entidades.append(enemy.Enemy(self.x, self.y))  # Adiciona um inimigo à cena no ponto de spawn
                    self.spawn_count += 1
                    
    def draw(self, screen,camera_x, camera_y):
        pass
                    
    