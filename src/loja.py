from typing import TYPE_CHECKING
import random

def aumentar_vida_max(jogador):
    jogador.vida_maxima += 20
    jogador.vida += 20

def cura_total(jogador):
    jogador.vida = jogador.vida_maxima

def aumento_de_dano(jogador):
    jogador.bonus_dano += 10

def pulo_triplo(jogador):
    jogador.pulos_restantes += 1
    jogador.pulos_restantes_max += 1

def dash_duplo(jogador): # É SÓ UM MOCK, CONSERTAR DEPOIS DO MERGE
    jogador.dashs_restantes += 1
    jogador.dashs_restantes_max += 1 

def restaurar_vida_extra(jogador): #TAMBÉM É MOCK
    jogador.vidas_restantes += 1

def aumentar_velocidade(jogador):
    jogador.velocidade *= 1.25

def maneki_neko(jogador):
    jogador.manekinekos += 1

ITENS_LOJA = {
    "vida_max": {
        "nome": "Temaki",
        "preco": 50,
        "sprite": "assets/sprites/loja/temaki.png",
        "efeito": aumentar_vida_max
    },
    "cura_total": {
        "nome": "Lata de Sardinha",
        "preco": 30,
        "sprite": "assets/sprites/loja/sardinha.png",
        "efeito": cura_total,
    },
    "dmg_boost": {
        "nome": "Catnip",
        "preco": 45,
        "sprite": "assets/sprites/loja/catnip.png",
        "efeito": aumento_de_dano,
    },
    "pulo_triplo": {
        "nome": "Anel do Vácuo",
        "preco": 300,
        "sprite": "assets/sprites/Aneis/Anel_vacuo.png",
        "efeito": pulo_triplo,
},
    "dash_duplo": {
        "nome": "Anel do Vento",
        "preco": 300,
        "sprite": "assets/sprites/Aneis/Anel_vento.png",
        "efeito": dash_duplo,
},
    "vida_bonus": {
        "nome": "Amuleto da Sorte",
        "preco": 300,
        "sprite": "assets/sprites/loja/________________.png", #fazer sprite
        "efeito": restaurar_vida_extra
},
    "velocidade_bonus": {
        "nome": "Chá Matcha",
        "preco": 100,
        "sprite": "assets/sprites/loja/________________.png", #fazer sprite,
        "efeito": aumentar_velocidade
}, 
    "maneki_neko": {
        "nome": "Maneki Neko",
        "preco": 250,
        "sprite": "assets/sprites/Coletaveis/MANEKI NEKO COLETÁVEL.png",
        "efeito": maneki_neko
},
    }

# def gerar_loja(scene: "Scene | None", x, y, valores= []):
#     if not scene or not scene.jogador:
#         return
    
#     valor = random.randint(1, 100)
#     item = None