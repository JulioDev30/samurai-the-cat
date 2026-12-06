from arte_e_animacao.spritesheet import Spritesheet


class Dialogo:
    def __init__(self, dados):
        self.sprites = dados["sprite"] if "sprite" in dados else {}
        self.retratos = self.carregar_retratos()
        self.falas = []
        self.indice = 0
        if "dialogo" in dados:
            for personagem, falas in dados["dialogo"].items():
                for ordem, texto in falas.items():
                    self.falas.append((int(ordem), personagem, texto))
        else:
            print("Aviso: Nenhum diálogo encontrado nos dados fornecidos.")

        self.falas.sort(key=lambda fala: fala[0])

    def carregar_retratos(self):
        retratos = {}

        for personagem, config in self.sprites.items():
            folha = Spritesheet(config["sprite_sheet"])
            x, y = config["sprite_pos"]
            largura, altura = config["sprite_size"]

            retratos[personagem] = folha.get_scaled_image(
                x, y, largura, altura, config["sprite_scale"]
            )

        return retratos

    def reiniciar(self):
        self.indice = 0

    def proxima_fala(self):
        if self.indice >= len(self.falas):
            return None

        _, personagem, texto = self.falas[self.indice]
        self.indice += 1
        return personagem, texto