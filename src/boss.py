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
        
        self.sword.damage["Player"] = 30  # Dano que o boss causa ao jogador
        
        sprite_sheet_2 = spritesheet.Spritesheet("assets/sprites/boss/Spritesheet boss 2.png")

        self.animations = {
            "idle": Animation(sprite_sheet.get_animation_frames(0, 0, self.width, self.height, 1, self.scale), frame_duration=0.1),
            "walking_left": Animation(sprite_sheet.get_flipped_animation_frames(64, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            "walking_right": Animation(sprite_sheet.get_animation_frames(64, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            "attacking_left": Animation(sprite_sheet.get_flipped_animation_frames(128, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            "attacking_right": Animation(sprite_sheet.get_animation_frames(128, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            "healing_left": Animation(
                sprite_sheet_2.get_flipped_animation_frames(0, 0, 74, 96, 3, self.scale),
                frame_duration=0.1,
                loop=False,
            ),
            "healing_right": Animation(
                sprite_sheet_2.get_animation_frames(0, 0, 74, 96, 3, self.scale),
                frame_duration=0.1,
                loop=False,
            ),
            # Adicione outras animações aqui conforme necessário
        }
        
        #gambiarra para a o ultimo frame da animação de ataque pois ela é maior que o sprite do boss
        self.animations["attacking_left"].frames[-1] = sprite_sheet.flip_image(sprite_sheet.get_scaled_image(64*2, 128, self.width+9, self.height, self.scale),True)
        self.animations["attacking_right"].frames[-1] = sprite_sheet.get_scaled_image(64*2, 128, self.width+9, self.height, self.scale)
        
    def atualizar(self, dt):
        super().atualizar(dt)
    
    
        
        
