class Coletaveis:
    def __init__(self, tipo):
        self.tipo = tipo

    def coletar(self, player): #método genérico
        pass

class Moeda(Coletaveis):
    def __init__(self, valor):
        super().__init__("Moeda Iene")
        self.valor = valor

    def coletar(self, player):
        player.moedas_atuais += self.valor

class Nigiri(Coletaveis):
    def __init__(self):
        super().__init__("Nigiri")
        self.percentual_cura = self.percentual_cura

    def coletar(self, player):
        cura = int(player.hp_maximo)
        player.hp += cura
        if player.hp > player.hp_maximo:
            player.hp = player.hp_maximo

class ManekiNeko(Coletaveis):
    def __init__(self):
        super().__init__("Maneki Neko")

    def coletar(self, player):
        player.maneki_neko += 1