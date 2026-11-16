from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from scene import Scene
import enemy

class SpawnPoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente
        self.spawn_count = 0

    def atualizar(self, dt):
        if self.spawn_count < 5:  # Limita a quantidade de inimigos spawnados
            self.spawn_count += 1
            if self.scene:
                self.scene.entidades.append(enemy.Enemy(self.x, self.y))  # Adiciona um inimigo à cena no ponto de spawn