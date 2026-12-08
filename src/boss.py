from arte_e_animacao import spritesheet
from arte_e_animacao.Animation import Animation
from enemy import Enemy


class Boss(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.width = 64
        self.height = 128
        self.vida = 300  # Vida inicial do boss
        self.speed = 80.0  # Velocidade do boss
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/boss/spritesheet boss 1.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, self.width, self.height, self.scale)
        
        self.animations = {
            "idle": Animation(sprite_sheet.get_animation_frames(0, 0, self.width, self.height, 1, self.scale), frame_duration=0.1),
            "walking_left": Animation(sprite_sheet.get_flipped_animation_frames(64, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            "walking_right": Animation(sprite_sheet.get_animation_frames(64, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            # Adicione outras animações aqui conforme necessário
        }
        
        
    def atualizar(self, dt):
        super().atualizar(dt)
    
    
        
        