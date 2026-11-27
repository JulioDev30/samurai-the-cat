import pygame
import os
from enum import Enum


class Anchor(Enum):
    TOP_LEFT = "topleft"
    TOP_CENTER = "midtop"
    TOP_RIGHT = "topright"
    CENTER_LEFT = "midleft"
    CENTER = "center"
    CENTER_RIGHT = "midright"
    BOTTOM_LEFT = "bottomleft"
    BOTTOM_CENTER = "midbottom"
    BOTTOM_RIGHT = "bottomright"


def set_rect_anchor(rect: pygame.Rect, pos: tuple[int, int], anchor: Anchor) -> pygame.Rect:
    """Posiciona um Rect em 'pos' (x, y) usando o ponto de ancoragem escolhido."""
    # O Pygame permite acessar atributos como rect.midbottom, rect.center, etc. dinamicamente
    setattr(rect, anchor.value, pos)
    return rect


def align_image_to_collision(
    image: pygame.Surface, 
    collision_rect: pygame.Rect, 
    anchor: Anchor = Anchor.BOTTOM_CENTER,
    offset: tuple[int, int] = (0, 0)
) -> pygame.Rect:
    """Cria o Rect da imagem alinhado à mesma âncora do Rect de colisão."""
    image_rect = image.get_rect()
    anchor_point = getattr(collision_rect, anchor.value)
    
    # Aplica o ponto de ancoragem + possível ajuste fino (offset)
    target_pos = (anchor_point[0] + offset[0], anchor_point[1] + offset[1])
    setattr(image_rect, anchor.value, target_pos)
    
    return image_rect


class Spritesheet:
    def __init__(self, image_path: str):
        if not os.path.isfile(image_path):
            raise FileNotFoundError(f"Arquivo de spritesheet não encontrado: {image_path}")
        self.image = pygame.image.load(image_path).convert_alpha()

    def get_image(self, x: int, y: int, width: int, height: int) -> pygame.Surface:
        image = pygame.Surface((width, height), pygame.SRCALPHA)
        image.blit(self.image, (0, 0), (x, y, width, height))
        return image

    def get_image_with_anchor(
        self, x: int, y: int, width: int, height: int, pos: tuple[int, int], anchor: Anchor
    ) -> tuple[pygame.Surface, pygame.Rect]:
        image = self.get_image(x, y, width, height)
        rect = set_rect_anchor(image.get_rect(), pos, anchor)
        return image, rect

    def get_scaled_image(self, x: int, y: int, width: int, height: int, scale: float) -> pygame.Surface:
        image = self.get_image(x, y, width, height)
        scaled_width = int(width * scale)
        scaled_height = int(height * scale)
        return pygame.transform.scale(image, (scaled_width, scaled_height))

    def flip_image(self, image: pygame.Surface, flip_x: bool = False, flip_y: bool = False) -> pygame.Surface:
        return pygame.transform.flip(image, flip_x, flip_y)

    def get_animation_frames(self, x: int, y: int, width: int, height: int, num_frames: int, scale: float = 1.0) -> list[pygame.Surface]:
        return [
            self.get_scaled_image(x + (i * width), y, width, height, scale)
            for i in range(num_frames)
        ]

    def get_flipped_animation_frames(self, x: int, y: int, width: int, height: int, num_frames: int, scale: float = 1.0) -> list[pygame.Surface]:
        frames = self.get_animation_frames(x, y, width, height, num_frames, scale)
        return [self.flip_image(frame, flip_x=True) for frame in frames]