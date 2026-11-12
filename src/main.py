import pygame as pg
import config

#SÓ VOCÊS PARA ME FAZEREM PERDER MEU TEMPO COMENTANDO O OBVIO NESSA MERDA DE CÓDIGO

pg.init()

screen = pg.display.set_mode(config.DISPLAY_SIZE)
pg.display.set_caption(config.GAME_TITLE)

clock = pg.time.Clock()

running = True
while running:
    
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False
    """
    Delta time em segundos, vocês vagabundos usem para multiplica pela velocidade e outras coisas, para impedir a influencia do FPS 
    """
    dt = clock.tick(config.FRAME_RATE) / 1000.0#
    keys = pg.key.get_pressed()#pega o estado das teclas pressionadas, pressionada == True, nao pressionada == False
    running = not keys[pg.K_ESCAPE]#tecnica para fechar o jogo com a tecla ESC em uma linha

    screen.fill((0, 0, 0))  # Preenche a tela com preto
    #desenhar aqui bando de vagabundos
    pg.display.flip()  # Atualiza a tela
    clock.tick(config.MAX_FPS)  # Limita a 60 FPS

pg.quit()
