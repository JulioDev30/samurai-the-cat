import sys
import pygame
from button import Button
from config import ALTURA_TELA, LARGURA_TELA
from arte_e_animacao.spritesheet import Spritesheet

BG = pygame.image.load("assets/sprites/cenários/cenario boss.jpg")


def get_font(size):
    return pygame.font.SysFont("arial", size, bold=True)


def _eh_opengl() -> bool:
    surf = pygame.display.get_surface()
    return bool(surf and (surf.get_flags() & pygame.OPENGL))


def _apresentar_frame(shader, tela_ui, menu_surf: pygame.Surface):
    if shader is not None and tela_ui is not None:
        escalada = pygame.transform.smoothscale(menu_surf, tela_ui.get_size())
        tela_ui.blit(escalada, (0, 0))
        shader.renderizar_overlay()
        pygame.display.flip()
    elif _eh_opengl():
        pygame.display.flip()
    else:
        pygame.display.update()


def options(shader=None, clock=None):
    if clock is None:
        clock = pygame.time.Clock()

    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    centro_x = LARGURA_TELA // 2

    while True:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()

        # Ajusta o mouse caso a janela esteja com dimensões diferentes de menu_surf
        tela_real = pygame.display.get_surface()
        if tela_real and tela_real.get_size() != (LARGURA_TELA, ALTURA_TELA):
            rx, ry = tela_real.get_size()
            mouse_pos = (
                int(mouse_pos[0] * LARGURA_TELA / max(1, rx)),
                int(mouse_pos[1] * ALTURA_TELA / max(1, ry)),
            )

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.fill((245, 245, 245))

        titulo = get_font(36).render("OPTIONS", True, (20, 20, 20))
        menu_surf.blit(titulo, titulo.get_rect(center=(centro_x, int(ALTURA_TELA * 0.25))))

        botao_voltar = Button(
            image=None,
            pos=(centro_x, int(ALTURA_TELA * 0.72)),
            text_input="BACK",
            font=get_font(36),
            base_color=(20, 20, 20),
            hovering_color=(0, 150, 70),
        )
        botao_voltar.changeColor(mouse_pos)
        botao_voltar.update(menu_surf)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_voltar.checkForInput(mouse_pos):
                    return

        _apresentar_frame(shader, tela_ui, menu_surf)


def main_menu(shader=None, clock=None):
    if clock is None:
        clock = pygame.time.Clock()

    fundo_menu = pygame.transform.smoothscale(BG, (LARGURA_TELA, ALTURA_TELA))
    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)

    centro_x = LARGURA_TELA // 2
    y_titulo = int(ALTURA_TELA * 0.14)
    y_jogar = int(ALTURA_TELA * 0.38)
    y_opcoes = int(ALTURA_TELA * 0.60)
    y_sair = int(ALTURA_TELA * 0.82)

    sheet_jogar = Spritesheet("assets/sprites/botoes/Play Rect.png")
    sheet_opcoes = Spritesheet("assets/sprites/botoes/Options Rect.png")
    sheet_sair = Spritesheet("assets/sprites/botoes/Quit Rect.png")

    img_jogar = pygame.transform.smoothscale(
        sheet_jogar.get_scaled_image(0, 0, 1000, 396, 0.5), (240, 64)
    )
    img_opcoes = pygame.transform.smoothscale(
        sheet_opcoes.get_scaled_image(0, 0, 1000, 396, 0.5), (240, 64)
    )
    img_sair = pygame.transform.smoothscale(
        sheet_sair.get_scaled_image(0, 0, 1000, 396, 0.5), (240, 64)
    )
    botao_jogar = Button(
        image=img_jogar,
        pos=(centro_x, y_jogar),
        text_input="PLAY",
        font=get_font(28),
        base_color="#d7fcd4",
        hovering_color="White",
    )
    botao_opcoes = Button(
        image=img_opcoes,
        pos=(centro_x, y_opcoes),
        text_input="OPTIONS",
        font=get_font(28),
        base_color="#d7fcd4",
        hovering_color="White",
    )
    botao_sair = Button(
        image=img_sair,
        pos=(centro_x, y_sair),
        text_input="QUIT",
        font=get_font(28),
        base_color="#d7fcd4",
        hovering_color="White",
    )

    botoes = [botao_jogar, botao_opcoes, botao_sair]
    titulo = get_font(48).render("MAIN MENU", True, "#b68f40")
    titulo_rect = titulo.get_rect(center=(centro_x, y_titulo))

    while True:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()

        tela_real = pygame.display.get_surface()
        if tela_real and tela_real.get_size() != (LARGURA_TELA, ALTURA_TELA):
            rx, ry = tela_real.get_size()
            mouse_pos = (
                int(mouse_pos[0] * LARGURA_TELA / max(1, rx)),
                int(mouse_pos[1] * ALTURA_TELA / max(1, ry)),
            )

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.blit(fundo_menu, (0, 0))
        menu_surf.blit(titulo, titulo_rect)

        for botao in botoes:
            botao.changeColor(mouse_pos)
            botao.update(menu_surf)

        iniciar_jogo = False
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_jogar.checkForInput(mouse_pos):
                    iniciar_jogo = True
                    break
                if botao_opcoes.checkForInput(mouse_pos):
                    options(shader, clock)
                if botao_sair.checkForInput(mouse_pos):
                    pygame.quit()
                    sys.exit()

        _apresentar_frame(shader, tela_ui, menu_surf)

        if iniciar_jogo:
            return