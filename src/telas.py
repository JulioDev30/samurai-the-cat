import sys
import pygame
from arte_e_animacao.spritesheet import Spritesheet
from button import Button
from config import ALTURA_TELA, LARGURA_TELA

BG = pygame.image.load("assets/sprites/cenários/cenario boss.jpg")


def get_font(size):
    return pygame.font.SysFont("arial", size, bold=True)


def _eh_opengl() -> bool:
    surf = pygame.display.get_surface()
    return bool(surf and (surf.get_flags() & pygame.OPENGL))


def _converter_mouse_para_tela(tela_real: pygame.Surface | None) -> tuple[int, int]:
    mouse_x, mouse_y = pygame.mouse.get_pos()
    if tela_real and tela_real.get_size() != (LARGURA_TELA, ALTURA_TELA):
        rx, ry = tela_real.get_size()
        return (
            int(mouse_x * LARGURA_TELA / max(1, rx)),
            int(mouse_y * ALTURA_TELA / max(1, ry)),
        )
    return (mouse_x, mouse_y)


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

class SliderVolume:
    def __init__(self, rotulo: str, x: int, y: int, largura: int = 340, valor: float = 1.0):
        self.rotulo = rotulo
        self.valor = max(0.0, min(1.0, float(valor)))
        self.trilho_rect = pygame.Rect(x - largura // 2, y, largura, 12)
        self.raio_knob = 12
        self.arrastando = False

    def _knob_x(self) -> int:
        return int(self.trilho_rect.x + self.valor * self.trilho_rect.width)

    def _knob_rect(self) -> pygame.Rect:
        kx = self._knob_x()
        cy = self.trilho_rect.centery
        return pygame.Rect(
            kx - self.raio_knob,
            cy - self.raio_knob,
            self.raio_knob * 2,
            self.raio_knob * 2,
        )

    def _atualizar_valor_pelo_mouse(self, mouse_x: int) -> bool:
        novo_valor = (mouse_x - self.trilho_rect.x) / max(1, self.trilho_rect.width)
        novo_valor = max(0.0, min(1.0, novo_valor))
        if abs(novo_valor - self.valor) > 1e-4:
            self.valor = novo_valor
            return True
        return False

    def processar_evento(self, evento: pygame.event.Event, mouse_pos: tuple[int, int]) -> bool:
        alterou = False
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self._knob_rect().collidepoint(mouse_pos) or self.trilho_rect.inflate(0, 16).collidepoint(mouse_pos):
                self.arrastando = True
                alterou = self._atualizar_valor_pelo_mouse(mouse_pos[0])
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.arrastando = False
        elif evento.type == pygame.MOUSEMOTION and self.arrastando:
            alterou = self._atualizar_valor_pelo_mouse(mouse_pos[0])
        return alterou

    def desenhar(self, superficie: pygame.Surface, mouse_pos: tuple[int, int]):
        sobre = self._knob_rect().collidepoint(mouse_pos) or self.trilho_rect.inflate(0, 16).collidepoint(mouse_pos)
        pct = int(round(self.valor * 100))

        texto = get_font(24).render(f"{self.rotulo}: {pct}%", True, (20, 20, 20))
        superficie.blit(texto, (self.trilho_rect.x, self.trilho_rect.y - 34))

        pygame.draw.rect(superficie, (190, 190, 190), self.trilho_rect, border_radius=6)

        preenchido = pygame.Rect(
            self.trilho_rect.x,
            self.trilho_rect.y,
            max(0, self._knob_x() - self.trilho_rect.x),
            self.trilho_rect.height,
        )
        pygame.draw.rect(superficie, (0, 150, 70), preenchido, border_radius=6)

        cor_knob = (0, 180, 85) if (sobre or self.arrastando) else (35, 35, 35)
        pygame.draw.circle(superficie, cor_knob, (self._knob_x(), self.trilho_rect.centery), self.raio_knob)

def _aplicar_volumes(mestre: float, vol_musica: float, vol_sfx: float, musica=None, sfx=None):
    if musica is not None:
        musica.definir_volume(volume_musica=vol_musica, volume_mestre=mestre)
    if sfx is not None:
        sfx.definir_volume(volume_sfx=vol_sfx, volume_mestre=mestre)

def options(shader=None, clock=None, sfx=None, musica=None):
    if clock is None:
        clock = pygame.time.Clock()

    fundo_menu = pygame.transform.smoothscale(BG, (LARGURA_TELA, ALTURA_TELA))
    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    centro_x = LARGURA_TELA // 2

    painel_surf, painel_rect = _criar_painel_in_game(560, 0.58, 0.62)
    painel_h = painel_rect.height

    while True:
        clock.tick(60)
        tela_real = pygame.display.get_surface()
        mouse_pos = _converter_mouse_para_tela(tela_real)

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.blit(fundo_menu, (0, 0))
        menu_surf.blit(painel_surf, painel_rect.topleft)

        titulo = get_font(36).render("OPTIONS", True, (240, 240, 240))
        menu_surf.blit(
            titulo,
            titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_h * 0.16))),
        )

        botao_controles = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_h * 0.40)),
            text_input="Controles",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )

        botao_audio = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_h * 0.58)),
            text_input="Áudio",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )

        botao_voltar = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_h * 0.78)),
            text_input="Voltar",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )

        for botao in (botao_controles, botao_audio, botao_voltar):
            botao.changeColor(mouse_pos)
            botao.update(menu_surf)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                return
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_controles.checkForInput(mouse_pos):
                    tela_controles(shader, clock, sfx, musica)
                if botao_audio.checkForInput(mouse_pos):
                    tela_audio(shader, clock)
                if botao_voltar.checkForInput(mouse_pos):
                    return

        _apresentar_frame(shader, tela_ui, menu_surf)


def _criar_painel_in_game(largura_max: int, proporcao_w: float, proporcao_h: float):
    centro_x = LARGURA_TELA // 2
    painel_w = min(largura_max, int(LARGURA_TELA * proporcao_w))
    painel_h = int(ALTURA_TELA * proporcao_h)
    painel_rect = pygame.Rect(0, 0, painel_w, painel_h)
    painel_rect.center = (centro_x, int(ALTURA_TELA * 0.50))

    painel_surf = pygame.Surface((painel_w, painel_h), pygame.SRCALPHA)
    painel_surf.fill((45, 45, 48, 195))
    pygame.draw.rect(
        painel_surf,
        (130, 130, 136, 210),
        (0, 0, painel_w, painel_h),
        width=2,
        border_radius=12,
    )
    return painel_surf, painel_rect



def tela_controles(shader=None, clock=None, sfx=None, musica=None):
    if clock is None:
        clock = pygame.time.Clock()

    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    centro_x = LARGURA_TELA // 2
    painel_surf, painel_rect = _criar_painel_in_game(620, 0.65, 0.76)

    lista_controles = [
        ("Mover", "A / D  ou  Setas"),
        ("Pular / Pulo Duplo", "ESPAÇO"),
        ("Subir / Descer Escadas", "W / S"),
        ("Interagir / Entrar na Porta", "E  ou  W"),
        ("Minimapa Completo", "M"),
        ("Pausar / Opções", "ESC"),
    ]

    val_mestre = getattr(sfx, "volume_mestre", getattr(musica, "volume_mestre", 1.0))
    val_musica = getattr(musica, "volume_musica", 0.6)
    val_sfx = getattr(sfx, "volume_sfx", 0.8)

    slider_mestre = SliderVolume("Volume Mestre", centro_x, int(ALTURA_TELA * 0.36), valor=val_mestre)
    slider_musica = SliderVolume("Música", centro_x, int(ALTURA_TELA * 0.48), valor=val_musica)
    slider_sfx = SliderVolume("Efeitos (SFX)", centro_x, int(ALTURA_TELA * 0.60), valor=val_sfx)
    sliders = (slider_mestre, slider_musica, slider_sfx)

    botao_voltar = Button(
        image=None,
        pos=(centro_x, int(ALTURA_TELA * 0.78)),
        text_input="BACK",
        font=get_font(36),
        base_color=(20, 20, 20),
        hovering_color=(0, 150, 70),
    )

    while True:
        clock.tick(60)
        tela_real = pygame.display.get_surface()
        mouse_pos = _converter_mouse_para_tela(tela_real)

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.fill((0, 0, 0, 0))
        menu_surf.blit(painel_surf, painel_rect.topleft)

        titulo = get_font(34).render("CONTROLES", True, (240, 240, 240))
        menu_surf.blit(
            titulo,
            titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_rect.height * 0.12))),
        )

        y_inicio = painel_rect.top + int(painel_rect.height * 0.25)
        espacamento = int(painel_rect.height * 0.095)

        for idx, (acao, tecla) in enumerate(lista_controles):
            y_linha = y_inicio + idx * espacamento
            txt_acao = get_font(22).render(acao, True, (220, 220, 225))
            txt_tecla = get_font(22).render(tecla, True, (255, 209, 102))

            menu_surf.blit(txt_acao, (painel_rect.left + 45, y_linha))
            menu_surf.blit(
                txt_tecla,
                txt_tecla.get_rect(topright=(painel_rect.right - 45, y_linha)),
            )

        botao_voltar = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_rect.height * 0.88)),
            text_input="Voltar",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )
        botao_voltar.changeColor(mouse_pos)
        botao_voltar.update(menu_surf)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                return
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_voltar.checkForInput(mouse_pos):
                    return

        _apresentar_frame(shader, tela_ui, menu_surf)


def tela_audio(shader=None, clock=None):
    if clock is None:
        clock = pygame.time.Clock()

    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    centro_x = LARGURA_TELA // 2
    painel_surf, painel_rect = _criar_painel_in_game(580, 0.60, 0.72)

    # Valores iniciais de volume (0 a 100)
    volumes = {
        "geral": 100,
        "musica": 80,
        "efeitos": 80,
    }

    categorias = [
        ("geral", "Volume Geral", 0.30),
        ("musica", "Música", 0.48),
        ("efeitos", "Efeitos Sonoros (SFX)", 0.66),
    ]

    while True:
        clock.tick(60)
        tela_real = pygame.display.get_surface()
        mouse_pos = _converter_mouse_para_tela(tela_real)

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.fill((0, 0, 0, 0))
        menu_surf.blit(painel_surf, painel_rect.topleft)

        titulo = get_font(34).render("ÁUDIO", True, (240, 240, 240))
        menu_surf.blit(
            titulo,
            titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_rect.height * 0.13))),
        )

        botoes_ajuste = []
        for chave, rotulo, prop_y in categorias:
            y_pos = painel_rect.top + int(painel_rect.height * prop_y)

            txt_label = get_font(22).render(rotulo, True, (225, 225, 230))
            menu_surf.blit(txt_label, (painel_rect.left + 40, y_pos - 12))

            btn_menos = Button(
                image=None,
                pos=(painel_rect.right - 165, y_pos),
                text_input="-",
                font=get_font(32),
                base_color=(235, 235, 235),
                hovering_color=(255, 110, 110),
            )
            btn_mais = Button(
                image=None,
                pos=(painel_rect.right - 55, y_pos),
                text_input="+",
                font=get_font(32),
                base_color=(235, 235, 235),
                hovering_color=(80, 220, 130),
            )

            txt_valor = get_font(22).render(f"{volumes[chave]}%", True, (255, 209, 102))
            menu_surf.blit(
                txt_valor,
                txt_valor.get_rect(center=(painel_rect.right - 110, y_pos)),
            )

            for btn in (btn_menos, btn_mais):
                btn.changeColor(mouse_pos)
                btn.update(menu_surf)

            botoes_ajuste.append((chave, btn_menos, btn_mais))

        botao_voltar = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_rect.height * 0.87)),
            text_input="Voltar",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )
        botao_voltar.changeColor(mouse_pos)
        botao_voltar.update(menu_surf)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                return volumes
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_voltar.checkForInput(mouse_pos):
                    return volumes
                for chave, btn_menos, btn_mais in botoes_ajuste:
                    if btn_menos.checkForInput(mouse_pos):
                        volumes[chave] = max(0, volumes[chave] - 10)
                    elif btn_mais.checkForInput(mouse_pos):
                        volumes[chave] = min(100, volumes[chave] + 10)

        _apresentar_frame(shader, tela_ui, menu_surf)


def options_in_game(shader=None, clock=None):
    if clock is None:
        clock = pygame.time.Clock()

    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    centro_x = LARGURA_TELA // 2

    # Painel ampliado para acomodar 5 botões com espaçamento confortável
    painel_surf, painel_rect = _criar_painel_in_game(560, 0.58, 0.78)
    painel_h = painel_rect.height

    while True:
        clock.tick(60)
        tela_real = pygame.display.get_surface()
        mouse_pos = _converter_mouse_para_tela(tela_real)

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.fill((0, 0, 0, 0))
        menu_surf.blit(painel_surf, painel_rect.topleft)

        titulo = get_font(36).render("OPTIONS", True, (240, 240, 240))
        menu_surf.blit(
            titulo, titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_h * 0.13)))
        )

        botao_voltar = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_h * 0.30)),
            text_input="Continuar",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )

        botao_controles = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_h * 0.44)),
            text_input="Controles",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )

        botao_audio = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_h * 0.58)),
            text_input="Áudio",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )

        botao_menu = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_h * 0.72)),
            text_input="Voltar para o menu",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )

        botao_quit = Button(
            image=None,
            pos=(centro_x, painel_rect.top + int(painel_h * 0.86)),
            text_input="Sair do jogo",
            font=get_font(30),
            base_color=(235, 235, 235),
            hovering_color=(255, 110, 110),
        )

        for botao in (botao_voltar, botao_controles, botao_audio, botao_menu, botao_quit):
            botao.changeColor(mouse_pos)
            botao.update(menu_surf)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                return "continuar"
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_voltar.checkForInput(mouse_pos):
                    return "continuar"
                if botao_controles.checkForInput(mouse_pos):
                    tela_controles(shader, clock)
                if botao_audio.checkForInput(mouse_pos):
                    tela_audio(shader, clock)
                if botao_menu.checkForInput(mouse_pos):
                    return "menu"
                if botao_quit.checkForInput(mouse_pos):
                    pygame.quit()
                    sys.exit()

        _apresentar_frame(shader, tela_ui, menu_surf)

def _confirmar_apagar_slot(
    shader, clock, gerenciador_saves, slot_num: int, fundo_menu: pygame.Surface
) -> bool:
    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    escurecer = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    escurecer.fill((0, 0, 0, 195))

    centro_x = LARGURA_TELA // 2
    texto_pergunta = get_font(30).render(
        f"Apagar SAVE {slot_num}? Essa ação não pode ser desfeita.", True, "#ffd166"
    )
    pergunta_rect = texto_pergunta.get_rect(center=(centro_x, int(ALTURA_TELA * 0.36)))

    botao_sim = Button(
        image=None,
        pos=(centro_x - 120, int(ALTURA_TELA * 0.58)),
        text_input="SIM",
        font=get_font(32),
        base_color="#ff9999",
        hovering_color="#ff3333",
    )
    botao_nao = Button(
        image=None,
        pos=(centro_x + 120, int(ALTURA_TELA * 0.58)),
        text_input="NÃO",
        font=get_font(32),
        base_color="#d7fcd4",
        hovering_color="#55efc4",
    )

    while True:
        clock.tick(60)
        tela_real = pygame.display.get_surface()
        mouse_pos = _converter_mouse_para_tela(tela_real)

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.blit(fundo_menu, (0, 0))
        menu_surf.blit(escurecer, (0, 0))
        menu_surf.blit(texto_pergunta, pergunta_rect)

        for btn in (botao_sim, botao_nao):
            btn.changeColor(mouse_pos)
            btn.update(menu_surf)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                return False
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_sim.checkForInput(mouse_pos):
                    if gerenciador_saves is not None:
                        gerenciador_saves.apagar_slot(slot_num)
                    return True
                if botao_nao.checkForInput(mouse_pos):
                    return False

        _apresentar_frame(shader, tela_ui, menu_surf)


def selecionar_save(shader=None, clock=None, gerenciador_saves=None):
    if clock is None:
        clock = pygame.time.Clock()

    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    fundo_menu = pygame.transform.smoothscale(BG, (LARGURA_TELA, ALTURA_TELA))
    overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 145))

    centro_x = LARGURA_TELA // 2
    x_slot = int(LARGURA_TELA * 0.43)
    x_apagar = int(LARGURA_TELA * 0.84)

    titulo = get_font(40).render("ESCOLHA UM SAVE", True, "#b68f40")
    titulo_rect = titulo.get_rect(center=(centro_x, int(ALTURA_TELA * 0.13)))

    while True:
        clock.tick(60)
        tela_real = pygame.display.get_surface()
        mouse_pos = _converter_mouse_para_tela(tela_real)

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.blit(fundo_menu, (0, 0))
        menu_surf.blit(overlay, (0, 0))
        menu_surf.blit(titulo, titulo_rect)

        slots_info = (
            gerenciador_saves.listar_slots(3)
            if gerenciador_saves is not None
            else [{"slot": i, "ocupado": False, "dados": None} for i in range(1, 4)]
        )

        botoes_slots = []
        botoes_apagar = []
        y_inicial = int(ALTURA_TELA * 0.30)
        espacamento = int(ALTURA_TELA * 0.17)

        for idx, info in enumerate(slots_info):
            slot_num = info["slot"]
            dados = info["dados"]
            y_pos = y_inicial + idx * espacamento

            if info["ocupado"] and isinstance(dados, dict):
                fase_salva = dados.get("fase", 0)
                manekis = dados.get("manekinekos", 0)
                data_txt = dados.get("salvo_em", "")
                rotulo = f"SAVE {slot_num}  |  Fase {fase_salva}  |  Manekis: {manekis}  ({data_txt})"
            else:
                rotulo = f"SAVE {slot_num}  |  [ VAZIO - NOVO JOGO ]"

            btn = Button(
                image=None,
                pos=(x_slot, y_pos),
                text_input=rotulo,
                font=get_font(20),
                base_color="#d7fcd4",
                hovering_color="#ffd166",
            )
            btn.changeColor(mouse_pos)
            btn.update(menu_surf)
            botoes_slots.append((slot_num, info["ocupado"], dados, btn))

            if info["ocupado"]:
                btn_apagar = Button(
                    image=None,
                    pos=(x_apagar, y_pos),
                    text_input="APAGAR",
                    font=get_font(20),
                    base_color="#ff9999",
                    hovering_color="#ff3333",
                )
                btn_apagar.changeColor(mouse_pos)
                btn_apagar.update(menu_surf)
                botoes_apagar.append((slot_num, btn_apagar))

        botao_voltar = Button(
            image=None,
            pos=(centro_x, int(ALTURA_TELA * 0.86)),
            text_input="BACK",
            font=get_font(26),
            base_color="#f0f0f0",
            hovering_color="#ff6b6b",
        )
        botao_voltar.changeColor(mouse_pos)
        botao_voltar.update(menu_surf)

        slot_atualizado = False
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_voltar.checkForInput(mouse_pos):
                    return None

                for slot_num, btn_apagar in botoes_apagar:
                    if btn_apagar.checkForInput(mouse_pos):
                        _confirmar_apagar_slot(
                            shader, clock, gerenciador_saves, slot_num, fundo_menu
                        )
                        slot_atualizado = True
                        break

                if slot_atualizado:
                    break

                for slot_num, ocupado, dados, btn in botoes_slots:
                    if btn.checkForInput(mouse_pos):
                        return {
                            "slot": slot_num,
                            "carregar_existente": ocupado,
                            "dados": dados,
                        }

        _apresentar_frame(shader, tela_ui, menu_surf)


def main_menu(shader=None, clock=None, gerenciador_saves=None, sfx=None, musica=None):
    if clock is None:
        clock = pygame.time.Clock()

    fundo_menu = pygame.transform.smoothscale(BG, (LARGURA_TELA, ALTURA_TELA))
    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)

    centro_x = LARGURA_TELA // 2
    y_titulo = int(ALTURA_TELA * 0.14)
    y_jogar = int(ALTURA_TELA * 0.38)
    y_opcoes = int(ALTURA_TELA * 0.60)
    y_sair = int(ALTURA_TELA * 0.82)

    sheet_jogar = Spritesheet("assets/sprites/botoes/botao retomar.png")
    sheet_opcoes = Spritesheet("assets/sprites/botoes/botao opções.png")
    sheet_sair = Spritesheet("assets/sprites/botoes/botao sair do jogo.png")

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
        tela_real = pygame.display.get_surface()
        mouse_pos = _converter_mouse_para_tela(tela_real)

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.blit(fundo_menu, (0, 0))
        menu_surf.blit(titulo, titulo_rect)

        for botao in botoes:
            botao.changeColor(mouse_pos)
            botao.update(menu_surf)

        escolha_save = None
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_jogar.checkForInput(mouse_pos):
                    escolha_save = selecionar_save(shader, clock, gerenciador_saves)
                    if escolha_save is not None:
                        break
                if botao_opcoes.checkForInput(mouse_pos):
                    options(shader, clock, sfx=sfx, musica=musica)
                if botao_sair.checkForInput(mouse_pos):
                    pygame.quit()
                    sys.exit()

        _apresentar_frame(shader, tela_ui, menu_surf)

        if escolha_save is not None:
            return escolha_save
