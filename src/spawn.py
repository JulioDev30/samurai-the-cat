from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from scene import Scene

class SpawnPoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente

    def atualizar(self, dt):
        pass  # Por enquanto, o ponto de spawn não faz nada