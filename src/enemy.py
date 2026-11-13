import pygame
from config import TILE_SIZE

class Enemy:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, int(TILE_SIZE * 0.7), int(TILE_SIZE * 1.3))