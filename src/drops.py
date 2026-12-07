from typing import TYPE_CHECKING
from coletaveis.nigiri import Nigiri
from coletaveis.manekiNeko import ManekiNeko
import random

if TYPE_CHECKING:
    from scene import Scene

def gerar_drop(scene: "Scene | None", x, y, valores= []):
    if not scene or not scene.jogador:
        return
    
    valor = random.randint(1, 100)
    item = None

    if len(valores) < 1:
        #porcentagem manekineko, nigiri, anel(100 - porcentagem), e valores de moedas
        valores = [100, 12, 99, 2, 7] #DIMINUI O DO MANEKI NEKO PELO AMOR DE DEUS KKKKKKKKK

    #AJEITA OS VALORES DE RNG PELO AMOR DE DEUS
    if valor <= valores[0]:
        item = ManekiNeko(x, y, 91, 93)
    elif valor <= valores[1]:
        item = Nigiri(x, y, 91, 93, 20)
    n_moedas = random.randint(valores[3], valores[4])
    scene.jogador.moedas += n_moedas
    print(f"{n_moedas} moedas recebidas")

    #     para quando os anéis forem implementados
    # elif valor >= valores[2]:
    #     tipo_anel = random.random(aneis_restantes)
    #     aneis_coletados.append(tipo_anel)

    if item != None:
        item.scene = scene
        scene.coletaveis.append(item)


