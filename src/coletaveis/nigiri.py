from coletaveis.coletavel import Coletavel
import arte_e_animacao.spritesheet as spritesheet
from popup_dano import PopupTexto


class Nigiri(Coletavel):
    def __init__(self, x, y, w, h, percentual_cura):
        super().__init__(x, y, w, h, "Nigiri", 0.4)
        self.percentual_cura = percentual_cura
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/sushi_coletavel.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, w, h, 0.4)
        self._cooldown_popup_cheio = 0.0

    def atualizar(self, dt):
        if self._cooldown_popup_cheio > 0.0:
            self._cooldown_popup_cheio = max(0.0, self._cooldown_popup_cheio - dt)
        super().atualizar(dt)

    def _exibir_popup_inventario_cheio(self):
        if self._cooldown_popup_cheio > 0.0 or not self.scene:
            return

        self._cooldown_popup_cheio = 1.2
        popup = PopupTexto(
            self.rect.centerx,
            self.rect.top - 8,
            "Inventário cheio!",
            cor=(255, 110, 110),
            tamanho_fonte=20,
            duracao=1.0,
            espalhamento_x=0.0,
        )

        if hasattr(self.scene, "popups_dano"):
            self.scene.popups_dano.append(popup)
        elif hasattr(self.scene, "popups"):
            self.scene.popups.append(popup)

    def coletar(self):
        if self.coletado or not self.scene or not self.scene.jogador:
            return

        if hasattr(self.scene.jogador, "nigiris"):
            if self.scene.jogador.nigiris >= 5:
                self._exibir_popup_inventario_cheio()
                return

            super().coletar()
            self.scene.jogador.nigiris += 1  # type: ignore
            if self.scene.sfx:
                self.scene.sfx.tocar_coletar_nigiri()
            print(f"nigiri coletado! Total: {self.scene.jogador.nigiris}")