from typing import TYPE_CHECKING
from coletaveis.nigiri import Nigiri
from coletaveis.manekiNeko import ManekiNeko
import random

if TYPE_CHECKING:
    from scene import Scene

def gerar_drop(scene: "Scene | None", x, y):
    if not scene or not scene.jogador:
        return
    
    valor = random.randint(1, 100)
    item = None

    #AJEITA OS VALORES DE RNG PELO AMOR DE DEUS
    if valor <= 5:
        item = ManekiNeko(x, y, 91, 93)
    elif valor <= 40:
        item = Nigiri(x, y, 91, 93, 20)
    elif valor > 40:
        n_moedas = random.randint(15, 45)
        scene.jogador.moedas += n_moedas
        print(f"{n_moedas} moedas recebidas")

    #     para quando os anéis forem implementados
    # elif valor >= 90:
    #     tipo_anel = random.random(aneis_restantes)
    #     aneis_coletados.append(tipo_anel)

    if item != None:
        item.scene = scene
        scene.coletaveis.append(item)
