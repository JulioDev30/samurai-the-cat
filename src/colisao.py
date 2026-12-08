from config import SALA_LARGURA_TILES, SALA_ALTURA_TILES, TILE_SIZE
import pygame

from typing import TYPE_CHECKING

def obter_tiles_proximos(self, salas):
    sala_largura_px = SALA_LARGURA_TILES * TILE_SIZE
    sala_altura_px = SALA_ALTURA_TILES * TILE_SIZE
    
    gx_min = int((self.rect.left - TILE_SIZE) // sala_largura_px)
    gx_max = int((self.rect.right + TILE_SIZE) // sala_largura_px)
    gy_min = int((self.rect.top - TILE_SIZE) // sala_altura_px)
    gy_max = int((self.rect.bottom + TILE_SIZE) // sala_altura_px)

    tiles = []
    for gx in range(gx_min, gx_max + 1):
        for gy in range(gy_min, gy_max + 1):
            if TYPE_CHECKING:
                from sala import Sala #serve somente para o intelisense do python, sem impacto no codigo
            sala: Sala = salas.get((gx, gy))
            if not sala:
                continue
            base_x = gx * sala_largura_px
            base_y = gy * sala_altura_px
            tx_min = max(0, int((self.rect.left - base_x) // TILE_SIZE) - 1)
            tx_max = min(SALA_LARGURA_TILES - 1, int((self.rect.right - base_x) // TILE_SIZE) + 1)
            ty_min = max(0, int((self.rect.top - base_y) // TILE_SIZE) - 1)
            ty_max = min(SALA_ALTURA_TILES - 1, int((self.rect.bottom - base_y) // TILE_SIZE) + 1)

            for ty in range(ty_min, ty_max + 1):
                for tx in range(tx_min, tx_max + 1):
                    tipo = sala.grid[ty][tx]
                    T_especiais = sala.tiles_especiais
                    
                    if tipo not in T_especiais["todos"]:
                        rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                        tiles.append((tipo, rect, sala, tx, ty))
                    elif tipo in T_especiais["escada"]:
                        rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                        tiles.append((tipo, rect, sala, tx, ty))
                    elif tipo in T_especiais["espinho"]:
                        rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE // 3)
                        tiles.append((tipo, rect, sala, tx, ty))
                    elif tipo in T_especiais.get("espinho_invertido", ()):
                        altura_espinho = TILE_SIZE // 3
                        rect = pygame.Rect(
                            base_x + tx * TILE_SIZE,
                            base_y + ty * TILE_SIZE + (TILE_SIZE - altura_espinho),
                            TILE_SIZE,
                            altura_espinho,
                        )
                        tiles.append((tipo, rect, sala, tx, ty))
                    elif tipo in T_especiais.get("lava", ()):
                        rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                        tiles.append((tipo, rect, sala, tx, ty))
                    elif tipo in T_especiais["meio_solidos"]:
                        rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE // 2)
                        tiles.append((tipo, rect, sala, tx, ty))
                    elif tipo in T_especiais["meio_solidos_inverso"]:
                        rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE // 2, TILE_SIZE, TILE_SIZE // 2)
                        tiles.append((tipo, rect, sala, tx, ty))
    return tiles