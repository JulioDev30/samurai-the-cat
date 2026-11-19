import pygame

from config import *
from sala import *
from mapa import *
from scene import Scene

def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(GAME_TITLE)
    clock = pygame.time.Clock()
    
    # fonte = pygame.font.Font(None, 20)
    fonte_ui = pygame.font.Font(None, 24)

    # Passa a fase inicial explicitamente para o gerador
    gerador = GeradorMapaDeadCells(fase_alvo=fase)
    salas = gerador.gerar()
    rodando = True
    
    scene = Scene(salas)  # Cria a cena com as salas e o jogador
    
    clock = pygame.time.Clock()

    while rodando:
        dt = min(clock.tick(60) / 1000.0, DT_MAX.get(MAX_FPS, 0.016))  # Limita o delta time para evitar grandes saltos de tempo
        scene.window_moved = False  # Reseta a flag de movimento da janela a cada frame
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.WINDOWMOVED:
                scene.window_moved = True
            elif evento.type == pygame.KEYDOWN:
                scene.keydown = evento.key  # Passa a tecla pressionada para a cena
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                scene.mouseDown = evento.button # Passa o botão do mouse pressionado para a cena


        if scene.final:
            salas = gerador.gerar()
            scene = Scene(salas)

        if scene.morte:
            manekis_salvos = scene.jogador.manekinekos #salva os manekis coletados qnd morrer
            salas = gerador.gerar()
            scene = Scene(salas)
            scene.jogador.manekinekos = manekis_salvos #começa a próxima run na vila já com os manekinekos anteriores
            

        scene.atualizar(dt)

        tela.fill(COR_FUNDO)
        scene.desenhar(tela, dt)

        hud_controles = fonte_ui.render("[A/D] Mover | [ESPAÇO] Pulo | [W/S] Escadas | [R] Novo Mapa", True, COR_TEXTO)
        hud_debug = fonte_ui.render("Debug: [P] All| [T] Tiles | [E] Entities | [C] Coletables", True, COR_TEXTO)
        hud_status = fonte_ui.render(f"Vida: {scene.jogador.vida}", True, COR_VIDA)#type: ignore (provisório, implementar barra de vida depois)
        tela.blit(hud_controles, (20, 20))
        tela.blit(hud_status, (20, 70))
        tela.blit(hud_debug, (20, 48))

        pygame.display.flip()
        #clock.tick(MAX_FPS)

    pygame.quit()

if __name__ == "__main__":
    main()