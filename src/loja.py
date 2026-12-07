from typing import TYPE_CHECKING

def aumentar_vida_max(jogador):
    jogador.vida_maxima += 20
    jogador.vida += 20

def cura_total(jogador):
    jogador.vida = jogador.vida_maxima

def aumento_de_dano(jogador):
    jogador.bonus_dano += 10


CATALOGO_LOJA = {
    "vida_max": {
        "nome": "Temaki",
        "preco": 50,
        "sprite": "assets/sprites/Loja/vida_max.png",
        "efeito": aumentar_vida_max
    },
    "cura_total": {
        "nome": "Lata de Sardinha",
        "preco": 30,
        "sprite": "assets/sprites/Loja/cura.png",
        "efeito": cura_total,
    },
    "dmg boost": {
        "nome": "Catnip",
        "preco": 45,
        "sprite": "assets/sprites/Loja/velocidade.png",
        "efeito": aumento_de_dano,
    },
    "pulo triplo": {
        ""
    }
}