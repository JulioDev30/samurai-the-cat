# import sys
# import pygame
# from arte_e_animacao.spritesheet import Spritesheet
# from button import Button
# from config import ALTURA_TELA, LARGURA_TELA
# from config import ALTURA_TELA, LARGURA_TELA, CONTROLES, NOMES_ACOES, nome_controle
# from saves import SaveLoadSystem

# BG = pygame.image.load("assets/sprites/botoes/tela inicial 2.png")


# def get_font(size):
#     return pygame.font.SysFont("arial", size, bold=True)


# def _eh_opengl() -> bool:
#     surf = pygame.display.get_surface()
#     return bool(surf and (surf.get_flags() & pygame.OPENGL))


# def _converter_mouse_para_tela(tela_real: pygame.Surface | None) -> tuple[int, int]:
#     mouse_x, mouse_y = pygame.mouse.get_pos()
#     if tela_real and tela_real.get_size() != (LARGURA_TELA, ALTURA_TELA):
#         rx, ry = tela_real.get_size()
#         return (
#             int(mouse_x * LARGURA_TELA / max(1, rx)),
#             int(mouse_y * ALTURA_TELA / max(1, ry)),
#         )
#     return (mouse_x, mouse_y)


# def _apresentar_frame(shader, tela_ui, menu_surf: pygame.Surface):
#     if shader is not None and tela_ui is not None:
#         escalada = pygame.transform.smoothscale(menu_surf, tela_ui.get_size())
#         tela_ui.blit(escalada, (0, 0))
#         shader.renderizar_overlay()
#         pygame.display.flip()
#     elif _eh_opengl():
#         pygame.display.flip()
#     else:
#         pygame.display.update()

# class SliderVolume:
#     def __init__(self, rotulo: str, x: int, y: int, largura: int = 340, valor: float = 1.0):
#         self.rotulo = rotulo
#         self.valor = max(0.0, min(1.0, float(valor)))
#         self.trilho_rect = pygame.Rect(x - largura // 2, y, largura, 12)
#         self.raio_knob = 12
#         self.arrastando = False

#     def _knob_x(self) -> int:
#         return int(self.trilho_rect.x + self.valor * self.trilho_rect.width)

#     def _knob_rect(self) -> pygame.Rect:
#         kx = self._knob_x()
#         cy = self.trilho_rect.centery
#         return pygame.Rect(
#             kx - self.raio_knob,
#             cy - self.raio_knob,
#             self.raio_knob * 2,
#             self.raio_knob * 2,
#         )

#     def _atualizar_valor_pelo_mouse(self, mouse_x: int) -> bool:
#         novo_valor = (mouse_x - self.trilho_rect.x) / max(1, self.trilho_rect.width)
#         novo_valor = max(0.0, min(1.0, novo_valor))
#         if abs(novo_valor - self.valor) > 1e-4:
#             self.valor = novo_valor
#             return True
#         return False

#     def processar_evento(self, evento: pygame.event.Event, mouse_pos: tuple[int, int]) -> bool:
#         alterou = False
#         if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
#             if self._knob_rect().collidepoint(mouse_pos) or self.trilho_rect.inflate(0, 16).collidepoint(mouse_pos):
#                 self.arrastando = True
#                 alterou = self._atualizar_valor_pelo_mouse(mouse_pos[0])
#         elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
#             self.arrastando = False
#         elif evento.type == pygame.MOUSEMOTION and self.arrastando:
#             alterou = self._atualizar_valor_pelo_mouse(mouse_pos[0])
#         return alterou

#     def desenhar(self, superficie: pygame.Surface, mouse_pos: tuple[int, int]):
#         sobre = self._knob_rect().collidepoint(mouse_pos) or self.trilho_rect.inflate(0, 16).collidepoint(mouse_pos)
#         pct = int(round(self.valor * 100))

#         texto = get_font(24).render(f"{self.rotulo}: {pct}%", True, (20, 20, 20))
#         superficie.blit(texto, (self.trilho_rect.x, self.trilho_rect.y - 34))

#         pygame.draw.rect(superficie, (190, 190, 190), self.trilho_rect, border_radius=6)

#         preenchido = pygame.Rect(
#             self.trilho_rect.x,
#             self.trilho_rect.y,
#             max(0, self._knob_x() - self.trilho_rect.x),
#             self.trilho_rect.height,
#         )
#         pygame.draw.rect(superficie, (0, 150, 70), preenchido, border_radius=6)

#         cor_knob = (0, 180, 85) if (sobre or self.arrastando) else (35, 35, 35)
#         pygame.draw.circle(superficie, cor_knob, (self._knob_x(), self.trilho_rect.centery), self.raio_knob)

# def _aplicar_volumes(mestre: float, vol_musica: float, vol_sfx: float, musica=None, sfx=None):
#     if musica is not None:
#         musica.definir_volume(volume_musica=vol_musica, volume_mestre=mestre)
#     if sfx is not None:
#         sfx.definir_volume(volume_sfx=vol_sfx, volume_mestre=mestre)

# def options(shader=None, clock=None, sfx=None, musica=None):
#     if clock is None:
#         clock = pygame.time.Clock()

#     fundo_menu = pygame.transform.smoothscale(BG, (LARGURA_TELA, ALTURA_TELA))
#     menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
#     centro_x = LARGURA_TELA // 2

#     painel_surf, painel_rect = _criar_painel_in_game(560, 0.58, 0.62)
#     painel_h = painel_rect.height

#     while True:
#         clock.tick(60)
#         tela_real = pygame.display.get_surface()
#         mouse_pos = _converter_mouse_para_tela(tela_real)

#         tela_ui = shader.limpar_ui() if shader is not None else None
#         menu_surf.blit(fundo_menu, (0, 0))
#         menu_surf.blit(painel_surf, painel_rect.topleft)

#         titulo = get_font(36).render("OPTIONS", True, (240, 240, 240))
#         menu_surf.blit(
#             titulo,
#             titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_h * 0.16))),
#         )

#         botao_controles = Button(
#             image=None,
#             pos=(centro_x, painel_rect.top + int(painel_h * 0.40)),
#             text_input="Controles",
#             font=get_font(30),
#             base_color=(235, 235, 235),
#             hovering_color=(80, 220, 130),
#         )

#         botao_audio = Button(
#             image=None,
#             pos=(centro_x, painel_rect.top + int(painel_h * 0.58)),
#             text_input="Áudio",
#             font=get_font(30),
#             base_color=(235, 235, 235),
#             hovering_color=(80, 220, 130),
#         )

#         botao_voltar = Button(
#             image=None,
#             pos=(centro_x, painel_rect.top + int(painel_h * 0.78)),
#             text_input="Voltar",
#             font=get_font(30),
#             base_color=(235, 235, 235),
#             hovering_color=(80, 220, 130),
#         )

#         for botao in (botao_controles, botao_audio, botao_voltar):
#             botao.changeColor(mouse_pos)
#             botao.update(menu_surf)

#         for evento in pygame.event.get():
#             if evento.type == pygame.QUIT:
#                 pygame.quit()
#                 sys.exit()
#             if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
#                 return
#             if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
#                 if botao_controles.checkForInput(mouse_pos):
#                     tela_controles(shader, clock)
#                 if botao_audio.checkForInput(mouse_pos):
#                     tela_audio(shader, clock, sfx=sfx, musica=musica)
#                 if botao_voltar.checkForInput(mouse_pos):
#                     return

#         _apresentar_frame(shader, tela_ui, menu_surf)

# _CACHE_PAINEIS: dict[tuple[int, float, float], tuple[pygame.Surface, pygame.Rect]] = {}


# def _criar_painel_in_game(largura_max: int, proporcao_w: float, proporcao_h: float):
#     chave = (largura_max, proporcao_w, proporcao_h)
#     if chave in _CACHE_PAINEIS:
#         painel_surf, painel_rect = _CACHE_PAINEIS[chave]
#         return painel_surf, painel_rect.copy()

#     centro_x = LARGURA_TELA // 2
#     painel_w = min(largura_max, int(LARGURA_TELA * proporcao_w))
#     painel_h = int(ALTURA_TELA * proporcao_h)
#     painel_rect = pygame.Rect(0, 0, painel_w, painel_h)
#     painel_rect.center = (centro_x, int(ALTURA_TELA * 0.50))

#     painel_surf = pygame.Surface((painel_w, painel_h), pygame.SRCALPHA)
#     painel_surf.fill((45, 45, 48, 195))
#     pygame.draw.rect(
#         painel_surf,
#         (130, 130, 136, 210),
#         (0, 0, painel_w, painel_h),
#         width=2,
#         border_radius=12,
#     )

#     _CACHE_PAINEIS[chave] = (painel_surf, painel_rect)
#     return painel_surf, painel_rect.copy()


# def _limpar_paineis_cache():
#     _CACHE_PAINEIS.clear()


# def _registrar_novo_binding(acao_alvo: str, novo_binding: tuple[str, int]):
#     """Salva o novo binding e troca com outra ação caso já esteja em uso."""
#     binding_antigo = CONTROLES[acao_alvo]
#     for outra_chave, binding_atual in CONTROLES.items():
#         if binding_atual == novo_binding and outra_chave != acao_alvo:
#             CONTROLES[outra_chave] = binding_antigo
#             break
#     CONTROLES[acao_alvo] = novo_binding


# def tela_controles(shader=None, clock=None, gerenciador_saves=None):
#     if clock is None:
#         clock = pygame.time.Clock()
#     if gerenciador_saves is None:
#         gerenciador_saves = SaveLoadSystem(file_extension=".pkl", save_folder="saves")

#     menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
#     centro_x = LARGURA_TELA // 2
#     painel_surf, painel_rect = _criar_painel_in_game(680, 0.72, 0.86)

#     acao_aguardando_entrada = None

#     padrao_controles = {
#         "esquerda": ("teclado", pygame.K_a),
#         "direita": ("teclado", pygame.K_d),
#         "pular": ("teclado", pygame.K_SPACE),
#         "subir": ("teclado", pygame.K_w),
#         "descer": ("teclado", pygame.K_s),
#         "ataque": ("mouse", 1),
#         "interagir": ("teclado", pygame.K_e),
#         "curar": ("teclado", pygame.K_q),
#         "mapa": ("teclado", pygame.K_m),
#     }

#     while True:
#         clock.tick(60)
#         tela_real = pygame.display.get_surface()
#         mouse_pos = _converter_mouse_para_tela(tela_real)

#         tela_ui = shader.limpar_ui() if shader is not None else None
#         menu_surf.fill((0, 0, 0, 0))
#         menu_surf.blit(painel_surf, painel_rect.topleft)

#         titulo = get_font(30).render("CONTROLES (Teclado ou Mouse)", True, (240, 240, 240))
#         menu_surf.blit(
#             titulo,
#             titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_rect.height * 0.08))),
#         )

#         y_inicio = painel_rect.top + int(painel_rect.height * 0.17)
#         espacamento = int(painel_rect.height * 0.075)
#         botoes_teclas = []

#         for idx, (chave, rotulo) in enumerate(NOMES_ACOES):
#             y_linha = y_inicio + idx * espacamento

#             txt_acao = get_font(20).render(rotulo, True, (220, 220, 225))
#             menu_surf.blit(txt_acao, (painel_rect.left + 40, y_linha - 10))

#             if acao_aguardando_entrada == chave:
#                 texto_btn = "[ Tecla ou Clique... ]"
#                 cor_base = (255, 110, 110)
#             else:
#                 texto_btn = f"[ {nome_controle(CONTROLES[chave])} ]"
#                 cor_base = (255, 209, 102)

#             btn_tecla = Button(
#                 image=None,
#                 pos=(painel_rect.right - 145, y_linha),
#                 text_input=texto_btn,
#                 font=get_font(19),
#                 base_color=cor_base,
#                 hovering_color=(80, 220, 130),
#             )
#             btn_tecla.changeColor(mouse_pos)
#             btn_tecla.update(menu_surf)
#             botoes_teclas.append((chave, btn_tecla))

#         botao_padrao = Button(
#             image=None,
#             pos=(centro_x - 130, painel_rect.top + int(painel_rect.height * 0.91)),
#             text_input="Restaurar Padrão",
#             font=get_font(23),
#             base_color=(200, 200, 210),
#             hovering_color=(255, 209, 102),
#         )

#         botao_voltar = Button(
#             image=None,
#             pos=(centro_x + 150, painel_rect.top + int(painel_rect.height * 0.91)),
#             text_input="Voltar",
#             font=get_font(25),
#             base_color=(235, 235, 235),
#             hovering_color=(80, 220, 130),
#         )

#         for btn in (botao_padrao, botao_voltar):
#             btn.changeColor(mouse_pos)
#             btn.update(menu_surf)

#         for evento in pygame.event.get():
#             if evento.type == pygame.QUIT:
#                 pygame.quit()
#                 sys.exit()

#             # 1) Captura teclado quando aguardando entrada
#             if evento.type == pygame.KEYDOWN:
#                 if acao_aguardando_entrada is not None:
#                     if evento.key != pygame.K_ESCAPE:
#                         _registrar_novo_binding(acao_aguardando_entrada, ("teclado", evento.key))
#                         gerenciador_saves.salvar_config(CONTROLES)
#                     acao_aguardando_entrada = None
#                 elif evento.key == pygame.K_ESCAPE:
#                     return

#             # 2) Captura clique do mouse (esquerdo, direito, meio ou botões laterais extras)
#             elif evento.type == pygame.MOUSEBUTTONDOWN:
#                 if acao_aguardando_entrada is not None:
#                     _registrar_novo_binding(acao_aguardando_entrada, ("mouse", evento.button))
#                     gerenciador_saves.salvar_config(CONTROLES)
#                     acao_aguardando_entrada = None
#                 elif evento.button == 1:
#                     if botao_voltar.checkForInput(mouse_pos):
#                         return
#                     if botao_padrao.checkForInput(mouse_pos):
#                         CONTROLES.update(padrao_controles)
#                         gerenciador_saves.salvar_config(CONTROLES)
#                         acao_aguardando_entrada = None
#                     else:
#                         for chave, btn_tecla in botoes_teclas:
#                             if btn_tecla.checkForInput(mouse_pos):
#                                 acao_aguardando_entrada = chave
#                                 break

#         _apresentar_frame(shader, tela_ui, menu_surf)


# def tela_audio(shader=None, clock=None, sfx=None, musica=None, gerenciador_saves=None):
#     if clock is None:
#         clock = pygame.time.Clock()
#     if gerenciador_saves is None:
#         gerenciador_saves = SaveLoadSystem(file_extension=".pkl", save_folder="saves")

#     menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
#     centro_x = LARGURA_TELA // 2
#     painel_surf, painel_rect = _criar_painel_in_game(580, 0.60, 0.72)

#     config_atual = gerenciador_saves.carregar_config() or {}
#     audio_salvo = config_atual.get("audio", {}) if isinstance(config_atual, dict) else {}

#     val_mestre = getattr(sfx, "volume_mestre", getattr(musica, "volume_mestre", audio_salvo.get("mestre", 1.0)))
#     val_musica = getattr(musica, "volume_musica", audio_salvo.get("musica", 0.2))
#     val_sfx = getattr(sfx, "volume_sfx", audio_salvo.get("sfx", 0.8))

#     slider_mestre = SliderVolume("Volume Mestre", centro_x, painel_rect.top + int(painel_rect.height * 0.30), valor=val_mestre)
#     slider_musica = SliderVolume("Música", centro_x, painel_rect.top + int(painel_rect.height * 0.48), valor=val_musica)
#     slider_sfx = SliderVolume("Efeitos (SFX)", centro_x, painel_rect.top + int(painel_rect.height * 0.66), valor=val_sfx)
#     sliders = (slider_mestre, slider_musica, slider_sfx)

#     botao_voltar = Button(
#         image=None,
#         pos=(centro_x, painel_rect.top + int(painel_rect.height * 0.87)),
#         text_input="Voltar",
#         font=get_font(30),
#         base_color=(235, 235, 235),
#         hovering_color=(80, 220, 130),
#     )

#     def _salvar_estado_audio():
#         gerenciador_saves.salvar_config(
#             audio={
#                 "mestre": slider_mestre.valor,
#                 "musica": slider_musica.valor,
#                 "sfx": slider_sfx.valor,
#             }
#         )

#     while True:
#         clock.tick(60)
#         tela_real = pygame.display.get_surface()
#         mouse_pos = _converter_mouse_para_tela(tela_real)

#         tela_ui = shader.limpar_ui() if shader is not None else None
#         menu_surf.fill((0, 0, 0, 0))
#         menu_surf.blit(painel_surf, painel_rect.topleft)

#         titulo = get_font(34).render("ÁUDIO", True, (240, 240, 240))
#         menu_surf.blit(
#             titulo,
#             titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_rect.height * 0.13))),
#         )

#         for slider in sliders:
#             slider.desenhar(menu_surf, mouse_pos)

#         botao_voltar.changeColor(mouse_pos)
#         botao_voltar.update(menu_surf)

#         for evento in pygame.event.get():
#             if evento.type == pygame.QUIT:
#                 _salvar_estado_audio()
#                 pygame.quit()
#                 sys.exit()
#             if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
#                 _salvar_estado_audio()
#                 return

#             alterou_volume = False
#             for slider in sliders:
#                 if slider.processar_evento(evento, mouse_pos):
#                     alterou_volume = True

#             if alterou_volume:
#                 _aplicar_volumes(
#                     slider_mestre.valor,
#                     slider_musica.valor,
#                     slider_sfx.valor,
#                     musica=musica,
#                     sfx=sfx,
#                 )
#                 _salvar_estado_audio()

#             if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
#                 if botao_voltar.checkForInput(mouse_pos):
#                     _salvar_estado_audio()
#                     return

#         _apresentar_frame(shader, tela_ui, menu_surf)


# def options_in_game(shader=None, clock=None, sfx=None, musica=None):
#     if clock is None:
#         clock = pygame.time.Clock()

#     menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
#     centro_x = LARGURA_TELA // 2

#     # painel_surf, painel_rect = _criar_painel_in_game(560, 0.58, 0.78)
#     # painel_h = painel_rect.height

#     altura_painel = int(ALTURA_TELA * 0.95)
#     painel_surf = _carregar_botao("assets/sprites/botoes/tela de configurações.png", altura_alvo=altura_painel)
#     painel_rect = painel_surf.get_rect(center=(centro_x + 45, int(ALTURA_TELA * 0.50)))
#     painel_h = painel_rect.height

#     img_voltar = _carregar_botao("assets/sprites/botoes/botao retomar.png")
#     img_sair_jogo = _carregar_botao("assets/sprites/botoes/botao sair do jogo.png")
#     img_voltar_ao_menu = _carregar_botao("assets/sprites/botoes/botao voltar ao menu.png")
#     img_controles = _carregar_botao("assets/sprites/botoes/botao controles.png")
#     img_audio = _carregar_botao("assets/sprites/botoes/botao audio.png")

#     try:
#         while True:
#             clock.tick(60)
#             tela_real = pygame.display.get_surface()
#             mouse_pos = _converter_mouse_para_tela(tela_real)

#             tela_ui = shader.limpar_ui() if shader is not None else None
#             menu_surf.fill((0, 0, 0, 0))
#             menu_surf.blit(painel_surf, painel_rect.topleft)

#             titulo = get_font(36).render("", True, (240, 240, 240))
#             menu_surf.blit(
#                 titulo, titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_h * 0.13)))
#             )

#             botao_voltar = Button(
#                 image=img_voltar,
#                 pos=(centro_x, painel_rect.top + int(painel_h * 0.28)),
#                 text_input="",
#                 font=get_font(30),
#                 base_color=(235, 235, 235),
#                 hovering_color=(80, 220, 130),
#             )

#             botao_controles = Button(
#                 image=img_controles,
#                 pos=(centro_x, painel_rect.top + int(painel_h * 0.43)),
#                 text_input="",
#                 font=get_font(30),
#                 base_color=(235, 235, 235),
#                 hovering_color=(80, 220, 130),
#             )

#             botao_audio = Button(
#                 image=img_audio,
#                 pos=(centro_x, painel_rect.top + int(painel_h * 0.57)),
#                 text_input="",
#                 font=get_font(30),
#                 base_color=(235, 235, 235),
#                 hovering_color=(80, 220, 130),
#             )

#             botao_menu = Button(
#                 image=img_voltar_ao_menu,
#                 pos=(centro_x, painel_rect.top + int(painel_h * 0.72)),
#                 text_input="",
#                 font=get_font(30),
#                 base_color=(235, 235, 235),
#                 hovering_color=(80, 220, 130),
#             )

#             botao_quit = Button(
#                 image=img_sair_jogo,
#                 pos=(centro_x, painel_rect.top + int(painel_h * 0.87)),
#                 text_input="",
#                 font=get_font(30),
#                 base_color=(235, 235, 235),
#                 hovering_color=(255, 110, 110),
#             )

#             for botao in (botao_voltar, botao_controles, botao_audio, botao_menu, botao_quit):
#                 botao.changeColor(mouse_pos)
#                 botao.update(menu_surf)

#             for evento in pygame.event.get():
#                 if evento.type == pygame.QUIT:
#                     pygame.quit()
#                     sys.exit()
#                 if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
#                     return "continuar"
#                 if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
#                     if botao_voltar.checkForInput(mouse_pos):
#                         return "continuar"
#                     if botao_controles.checkForInput(mouse_pos):
#                         tela_controles(shader, clock)
#                     if botao_audio.checkForInput(mouse_pos):
#                         tela_audio(shader, clock, sfx=sfx, musica=musica)
#                     if botao_menu.checkForInput(mouse_pos):
#                         return "menu"
#                     if botao_quit.checkForInput(mouse_pos):
#                         pygame.quit()
#                         sys.exit()

#             _apresentar_frame(shader, tela_ui, menu_surf)
#     finally:
#         _limpar_paineis_cache()

# def _confirmar_apagar_slot(
#     shader, clock, gerenciador_saves, slot_num: int, fundo_menu: pygame.Surface
# ) -> bool:
#     menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
#     escurecer = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
#     escurecer.fill((0, 0, 0, 195))

#     centro_x = LARGURA_TELA // 2
#     texto_pergunta = get_font(30).render(
#         f"Apagar SAVE {slot_num}? Essa ação não pode ser desfeita.", True, "#ffd166"
#     )
#     pergunta_rect = texto_pergunta.get_rect(center=(centro_x, int(ALTURA_TELA * 0.36)))

#     botao_sim = Button(
#         image=None,
#         pos=(centro_x - 120, int(ALTURA_TELA * 0.58)),
#         text_input="SIM",
#         font=get_font(32),
#         base_color="#ff9999",
#         hovering_color="#ff3333",
#     )
#     botao_nao = Button(
#         image=None,
#         pos=(centro_x + 120, int(ALTURA_TELA * 0.58)),
#         text_input="NÃO",
#         font=get_font(32),
#         base_color="#d7fcd4",
#         hovering_color="#55efc4",
#     )

#     while True:
#         clock.tick(60)
#         tela_real = pygame.display.get_surface()
#         mouse_pos = _converter_mouse_para_tela(tela_real)

#         tela_ui = shader.limpar_ui() if shader is not None else None
#         menu_surf.blit(fundo_menu, (0, 0))
#         menu_surf.blit(escurecer, (0, 0))
#         menu_surf.blit(texto_pergunta, pergunta_rect)

#         for btn in (botao_sim, botao_nao):
#             btn.changeColor(mouse_pos)
#             btn.update(menu_surf)

#         for evento in pygame.event.get():
#             if evento.type == pygame.QUIT:
#                 pygame.quit()
#                 sys.exit()
#             if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
#                 return False
#             if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
#                 if botao_sim.checkForInput(mouse_pos):
#                     if gerenciador_saves is not None:
#                         gerenciador_saves.apagar_slot(slot_num)
#                     return True
#                 if botao_nao.checkForInput(mouse_pos):
#                     return False

#         _apresentar_frame(shader, tela_ui, menu_surf)


# def selecionar_save(shader=None, clock=None, gerenciador_saves=None):
#     if clock is None:
#         clock = pygame.time.Clock()

#     menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
#     fundo_menu = pygame.transform.smoothscale(BG, (LARGURA_TELA, ALTURA_TELA))
#     overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
#     overlay.fill((0, 0, 0, 145))

#     centro_x = LARGURA_TELA // 2
#     x_slot = int(LARGURA_TELA * 0.43)
#     x_apagar = int(LARGURA_TELA * 0.84)

#     titulo = get_font(40).render("ESCOLHA UM SAVE", True, "#b68f40")
#     titulo_rect = titulo.get_rect(center=(centro_x, int(ALTURA_TELA * 0.13)))

#     while True:
#         clock.tick(60)
#         tela_real = pygame.display.get_surface()
#         mouse_pos = _converter_mouse_para_tela(tela_real)

#         tela_ui = shader.limpar_ui() if shader is not None else None
#         menu_surf.blit(fundo_menu, (0, 0))
#         menu_surf.blit(overlay, (0, 0))
#         menu_surf.blit(titulo, titulo_rect)

#         slots_info = (
#             gerenciador_saves.listar_slots(3)
#             if gerenciador_saves is not None
#             else [{"slot": i, "ocupado": False, "dados": None} for i in range(1, 4)]
#         )

#         botoes_slots = []
#         botoes_apagar = []
#         y_inicial = int(ALTURA_TELA * 0.30)
#         espacamento = int(ALTURA_TELA * 0.17)

#         for idx, info in enumerate(slots_info):
#             slot_num = info["slot"]
#             dados = info["dados"]
#             y_pos = y_inicial + idx * espacamento

#             if info["ocupado"] and isinstance(dados, dict):
#                 fase_salva = dados.get("fase", 0)
#                 manekis = dados.get("manekinekos", 0)
#                 data_txt = dados.get("salvo_em", "")
#                 rotulo = f"SAVE {slot_num}  |  Fase {fase_salva}  |  Manekis: {manekis}  ({data_txt})"
#             else:
#                 rotulo = f"SAVE {slot_num}  |  [ VAZIO - NOVO JOGO ]"

#             btn = Button(
#                 image=None,
#                 pos=(x_slot, y_pos),
#                 text_input=rotulo,
#                 font=get_font(20),
#                 base_color="#d7fcd4",
#                 hovering_color="#ffd166",
#             )
#             btn.changeColor(mouse_pos)
#             btn.update(menu_surf)
#             botoes_slots.append((slot_num, info["ocupado"], dados, btn))

#             if info["ocupado"]:
#                 btn_apagar = Button(
#                     image=None,
#                     pos=(x_apagar, y_pos),
#                     text_input="APAGAR",
#                     font=get_font(20),
#                     base_color="#ff9999",
#                     hovering_color="#ff3333",
#                 )
#                 btn_apagar.changeColor(mouse_pos)
#                 btn_apagar.update(menu_surf)
#                 botoes_apagar.append((slot_num, btn_apagar))

#         botao_voltar = Button(
#             image=None,
#             pos=(centro_x, int(ALTURA_TELA * 0.86)),
#             text_input="BACK",
#             font=get_font(26),
#             base_color="#f0f0f0",
#             hovering_color="#ff6b6b",
#         )
#         botao_voltar.changeColor(mouse_pos)
#         botao_voltar.update(menu_surf)

#         slot_atualizado = False
#         for evento in pygame.event.get():
#             if evento.type == pygame.QUIT:
#                 pygame.quit()
#                 sys.exit()
#             if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
#                 if botao_voltar.checkForInput(mouse_pos):
#                     return None

#                 for slot_num, btn_apagar in botoes_apagar:
#                     if btn_apagar.checkForInput(mouse_pos):
#                         _confirmar_apagar_slot(
#                             shader, clock, gerenciador_saves, slot_num, fundo_menu
#                         )
#                         slot_atualizado = True
#                         break

#                 if slot_atualizado:
#                     break

#                 for slot_num, ocupado, dados, btn in botoes_slots:
#                     if btn.checkForInput(mouse_pos):
#                         return {
#                             "slot": slot_num,
#                             "carregar_existente": ocupado,
#                             "dados": dados,
#                         }

#         _apresentar_frame(shader, tela_ui, menu_surf)

# def _carregar_botao(caminho: str, altura_alvo: int = 72) -> pygame.Surface:
#     img = pygame.image.load(caminho).convert_alpha()
#     proporcao = altura_alvo / img.get_height()
#     largura_alvo = int(img.get_width() * proporcao)
#     return pygame.transform.scale(img, (largura_alvo, altura_alvo))

# def main_menu(shader=None, clock=None, gerenciador_saves=None, sfx=None, musica=None):
#     if clock is None:
#         clock = pygame.time.Clock()

#     fundo_menu = pygame.transform.smoothscale(BG, (LARGURA_TELA, ALTURA_TELA))
#     menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)

#     centro_x = LARGURA_TELA // 2
#     y_titulo = int(ALTURA_TELA * 0.14)
#     y_jogar = int(ALTURA_TELA * 0.38)
#     y_opcoes = int(ALTURA_TELA * 0.60)
#     y_sair = int(ALTURA_TELA * 0.82)

#     img_jogar = _carregar_botao("assets/sprites/botoes/botao começar.png")
#     img_opcoes = _carregar_botao("assets/sprites/botoes/botao opções.png")
#     img_sair = _carregar_botao("assets/sprites/botoes/botao sair do jogo.png")

#     botao_jogar = Button(
#         image=img_jogar,
#         pos=(centro_x, y_jogar),
#         text_input="",
#         font=get_font(28),
#         base_color="#d7fcd4",
#         hovering_color="White",
#     )
#     botao_opcoes = Button(
#         image=img_opcoes,
#         pos=(centro_x, y_opcoes),
#         text_input="",
#         font=get_font(28),
#         base_color="#d7fcd4",
#         hovering_color="White",
#     )
#     botao_sair = Button(
#         image=img_sair,
#         pos=(centro_x, y_sair),
#         text_input="",
#         font=get_font(28),
#         base_color="#d7fcd4",
#         hovering_color="White",
#     )

#     botoes = [botao_jogar, botao_opcoes, botao_sair]
#     titulo = get_font(48).render("", True, "#b68f40")
#     titulo_rect = titulo.get_rect(center=(centro_x, y_titulo))

#     while True:
#         clock.tick(60)
#         tela_real = pygame.display.get_surface()
#         mouse_pos = _converter_mouse_para_tela(tela_real)

#         tela_ui = shader.limpar_ui() if shader is not None else None
#         menu_surf.blit(fundo_menu, (0, 0))
#         menu_surf.blit(titulo, titulo_rect)

#         for botao in botoes:
#             botao.changeColor(mouse_pos)
#             botao.update(menu_surf)

#         escolha_save = None
#         for evento in pygame.event.get():
#             if evento.type == pygame.QUIT:
#                 pygame.quit()
#                 sys.exit()
#             if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
#                 if botao_jogar.checkForInput(mouse_pos):
#                     escolha_save = selecionar_save(shader, clock, gerenciador_saves)
#                     if escolha_save is not None:
#                         break
#                 if botao_opcoes.checkForInput(mouse_pos):
#                     options(shader, clock, sfx=sfx, musica=musica)
#                 if botao_sair.checkForInput(mouse_pos):
#                     pygame.quit()
#                     sys.exit()

#         _apresentar_frame(shader, tela_ui, menu_surf)

#         if escolha_save is not None:
#             return escolha_save


import math
import sys
import pygame
from arte_e_animacao.spritesheet import Spritesheet
from button import Button
from config import ALTURA_TELA, LARGURA_TELA, CONTROLES, NOMES_ACOES, nome_controle
from saves import SaveLoadSystem

BG_TITULO = pygame.image.load("assets/sprites/botoes/tela inicial.png")
BG = pygame.image.load("assets/sprites/botoes/tela inicial 2.png")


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
                    tela_controles(shader, clock)
                if botao_audio.checkForInput(mouse_pos):
                    tela_audio(shader, clock, sfx=sfx, musica=musica)
                if botao_voltar.checkForInput(mouse_pos):
                    return

        _apresentar_frame(shader, tela_ui, menu_surf)


_CACHE_PAINEIS: dict[tuple[int, float, float], tuple[pygame.Surface, pygame.Rect]] = {}


def _criar_painel_in_game(largura_max: int, proporcao_w: float, proporcao_h: float):
    chave = (largura_max, proporcao_w, proporcao_h)
    if chave in _CACHE_PAINEIS:
        painel_surf, painel_rect = _CACHE_PAINEIS[chave]
        return painel_surf, painel_rect.copy()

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

    _CACHE_PAINEIS[chave] = (painel_surf, painel_rect)
    return painel_surf, painel_rect.copy()


def _limpar_paineis_cache():
    _CACHE_PAINEIS.clear()


def _registrar_novo_binding(acao_alvo: str, novo_binding: tuple[str, int]):
    """Salva o novo binding e troca com outra ação caso já esteja em uso."""
    binding_antigo = CONTROLES[acao_alvo]
    for outra_chave, binding_atual in CONTROLES.items():
        if binding_atual == novo_binding and outra_chave != acao_alvo:
            CONTROLES[outra_chave] = binding_antigo
            break
    CONTROLES[acao_alvo] = novo_binding


def tela_controles(shader=None, clock=None, gerenciador_saves=None):
    if clock is None:
        clock = pygame.time.Clock()
    if gerenciador_saves is None:
        gerenciador_saves = SaveLoadSystem(file_extension=".pkl", save_folder="saves")

    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    centro_x = LARGURA_TELA // 2
    painel_surf, painel_rect = _criar_painel_in_game(680, 0.72, 0.86)

    acao_aguardando_entrada = None

    padrao_controles = {
        "esquerda": ("teclado", pygame.K_a),
        "direita": ("teclado", pygame.K_d),
        "pular": ("teclado", pygame.K_SPACE),
        "subir": ("teclado", pygame.K_w),
        "descer": ("teclado", pygame.K_s),
        "ataque": ("mouse", 1),
        "interagir": ("teclado", pygame.K_e),
        "curar": ("teclado", pygame.K_q),
        "mapa": ("teclado", pygame.K_m),
    }

    while True:
        clock.tick(60)
        tela_real = pygame.display.get_surface()
        mouse_pos = _converter_mouse_para_tela(tela_real)

        tela_ui = shader.limpar_ui() if shader is not None else None
        menu_surf.fill((0, 0, 0, 0))
        menu_surf.blit(painel_surf, painel_rect.topleft)

        titulo = get_font(30).render("CONTROLES (Teclado ou Mouse)", True, (240, 240, 240))
        menu_surf.blit(
            titulo,
            titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_rect.height * 0.08))),
        )

        y_inicio = painel_rect.top + int(painel_rect.height * 0.17)
        espacamento = int(painel_rect.height * 0.075)
        botoes_teclas = []

        for idx, (chave, rotulo) in enumerate(NOMES_ACOES):
            y_linha = y_inicio + idx * espacamento

            txt_acao = get_font(20).render(rotulo, True, (220, 220, 225))
            menu_surf.blit(txt_acao, (painel_rect.left + 40, y_linha - 10))

            if acao_aguardando_entrada == chave:
                texto_btn = "[ Tecla ou Clique... ]"
                cor_base = (255, 110, 110)
            else:
                texto_btn = f"[ {nome_controle(CONTROLES[chave])} ]"
                cor_base = (255, 209, 102)

            btn_tecla = Button(
                image=None,
                pos=(painel_rect.right - 145, y_linha),
                text_input=texto_btn,
                font=get_font(19),
                base_color=cor_base,
                hovering_color=(80, 220, 130),
            )
            btn_tecla.changeColor(mouse_pos)
            btn_tecla.update(menu_surf)
            botoes_teclas.append((chave, btn_tecla))

        botao_padrao = Button(
            image=None,
            pos=(centro_x - 130, painel_rect.top + int(painel_rect.height * 0.91)),
            text_input="Restaurar Padrão",
            font=get_font(23),
            base_color=(200, 200, 210),
            hovering_color=(255, 209, 102),
        )

        botao_voltar = Button(
            image=None,
            pos=(centro_x + 150, painel_rect.top + int(painel_rect.height * 0.91)),
            text_input="Voltar",
            font=get_font(25),
            base_color=(235, 235, 235),
            hovering_color=(80, 220, 130),
        )

        for btn in (botao_padrao, botao_voltar):
            btn.changeColor(mouse_pos)
            btn.update(menu_surf)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # 1) Captura teclado quando aguardando entrada
            if evento.type == pygame.KEYDOWN:
                if acao_aguardando_entrada is not None:
                    if evento.key != pygame.K_ESCAPE:
                        _registrar_novo_binding(acao_aguardando_entrada, ("teclado", evento.key))
                        gerenciador_saves.salvar_config(CONTROLES)
                    acao_aguardando_entrada = None
                elif evento.key == pygame.K_ESCAPE:
                    return

            # 2) Captura clique do mouse (esquerdo, direito, meio ou botões laterais extras)
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if acao_aguardando_entrada is not None:
                    _registrar_novo_binding(acao_aguardando_entrada, ("mouse", evento.button))
                    gerenciador_saves.salvar_config(CONTROLES)
                    acao_aguardando_entrada = None
                elif evento.button == 1:
                    if botao_voltar.checkForInput(mouse_pos):
                        return
                    if botao_padrao.checkForInput(mouse_pos):
                        CONTROLES.update(padrao_controles)
                        gerenciador_saves.salvar_config(CONTROLES)
                        acao_aguardando_entrada = None
                    else:
                        for chave, btn_tecla in botoes_teclas:
                            if btn_tecla.checkForInput(mouse_pos):
                                acao_aguardando_entrada = chave
                                break

        _apresentar_frame(shader, tela_ui, menu_surf)


def tela_audio(shader=None, clock=None, sfx=None, musica=None, gerenciador_saves=None):
    if clock is None:
        clock = pygame.time.Clock()
    if gerenciador_saves is None:
        gerenciador_saves = SaveLoadSystem(file_extension=".pkl", save_folder="saves")

    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    centro_x = LARGURA_TELA // 2
    painel_surf, painel_rect = _criar_painel_in_game(580, 0.60, 0.72)

    config_atual = gerenciador_saves.carregar_config() or {}
    audio_salvo = config_atual.get("audio", {}) if isinstance(config_atual, dict) else {}

    val_mestre = getattr(sfx, "volume_mestre", getattr(musica, "volume_mestre", audio_salvo.get("mestre", 1.0)))
    val_musica = getattr(musica, "volume_musica", audio_salvo.get("musica", 0.2))
    val_sfx = getattr(sfx, "volume_sfx", audio_salvo.get("sfx", 0.8))

    slider_mestre = SliderVolume("Volume Mestre", centro_x, painel_rect.top + int(painel_rect.height * 0.30), valor=val_mestre)
    slider_musica = SliderVolume("Música", centro_x, painel_rect.top + int(painel_rect.height * 0.48), valor=val_musica)
    slider_sfx = SliderVolume("Efeitos (SFX)", centro_x, painel_rect.top + int(painel_rect.height * 0.66), valor=val_sfx)
    sliders = (slider_mestre, slider_musica, slider_sfx)

    botao_voltar = Button(
        image=None,
        pos=(centro_x, painel_rect.top + int(painel_rect.height * 0.87)),
        text_input="Voltar",
        font=get_font(30),
        base_color=(235, 235, 235),
        hovering_color=(80, 220, 130),
    )

    def _salvar_estado_audio():
        gerenciador_saves.salvar_config(
            audio={
                "mestre": slider_mestre.valor,
                "musica": slider_musica.valor,
                "sfx": slider_sfx.valor,
            }
        )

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

        for slider in sliders:
            slider.desenhar(menu_surf, mouse_pos)

        botao_voltar.changeColor(mouse_pos)
        botao_voltar.update(menu_surf)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                _salvar_estado_audio()
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                _salvar_estado_audio()
                return

            alterou_volume = False
            for slider in sliders:
                if slider.processar_evento(evento, mouse_pos):
                    alterou_volume = True

            if alterou_volume:
                _aplicar_volumes(
                    slider_mestre.valor,
                    slider_musica.valor,
                    slider_sfx.valor,
                    musica=musica,
                    sfx=sfx,
                )
                _salvar_estado_audio()

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if botao_voltar.checkForInput(mouse_pos):
                    _salvar_estado_audio()
                    return

        _apresentar_frame(shader, tela_ui, menu_surf)


def options_in_game(shader=None, clock=None, sfx=None, musica=None):
    if clock is None:
        clock = pygame.time.Clock()

    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    centro_x = LARGURA_TELA // 2

    altura_painel = int(ALTURA_TELA * 0.95)
    painel_surf = _carregar_botao("assets/sprites/botoes/tela de configurações.png", altura_alvo=altura_painel)
    painel_rect = painel_surf.get_rect(center=(centro_x + 45, int(ALTURA_TELA * 0.50)))
    painel_h = painel_rect.height

    img_voltar = _carregar_botao("assets/sprites/botoes/botao retomar.png")
    img_sair_jogo = _carregar_botao("assets/sprites/botoes/botao sair do jogo.png")
    img_voltar_ao_menu = _carregar_botao("assets/sprites/botoes/botao voltar ao menu.png")
    img_controles = _carregar_botao("assets/sprites/botoes/botao controles.png")
    img_audio = _carregar_botao("assets/sprites/botoes/botao audio.png")

    try:
        while True:
            clock.tick(60)
            tela_real = pygame.display.get_surface()
            mouse_pos = _converter_mouse_para_tela(tela_real)

            tela_ui = shader.limpar_ui() if shader is not None else None
            menu_surf.fill((0, 0, 0, 0))
            menu_surf.blit(painel_surf, painel_rect.topleft)

            titulo = get_font(36).render("", True, (240, 240, 240))
            menu_surf.blit(
                titulo, titulo.get_rect(center=(centro_x, painel_rect.top + int(painel_h * 0.13)))
            )

            botao_voltar = Button(
                image=img_voltar,
                pos=(centro_x, painel_rect.top + int(painel_h * 0.28)),
                text_input="",
                font=get_font(30),
                base_color=(235, 235, 235),
                hovering_color=(80, 220, 130),
            )

            botao_controles = Button(
                image=img_controles,
                pos=(centro_x, painel_rect.top + int(painel_h * 0.43)),
                text_input="",
                font=get_font(30),
                base_color=(235, 235, 235),
                hovering_color=(80, 220, 130),
            )

            botao_audio = Button(
                image=img_audio,
                pos=(centro_x, painel_rect.top + int(painel_h * 0.57)),
                text_input="",
                font=get_font(30),
                base_color=(235, 235, 235),
                hovering_color=(80, 220, 130),
            )

            botao_menu = Button(
                image=img_voltar_ao_menu,
                pos=(centro_x, painel_rect.top + int(painel_h * 0.72)),
                text_input="",
                font=get_font(30),
                base_color=(235, 235, 235),
                hovering_color=(80, 220, 130),
            )

            botao_quit = Button(
                image=img_sair_jogo,
                pos=(centro_x, painel_rect.top + int(painel_h * 0.87)),
                text_input="",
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
                        tela_audio(shader, clock, sfx=sfx, musica=musica)
                    if botao_menu.checkForInput(mouse_pos):
                        return "menu"
                    if botao_quit.checkForInput(mouse_pos):
                        pygame.quit()
                        sys.exit()

            _apresentar_frame(shader, tela_ui, menu_surf)
    finally:
        _limpar_paineis_cache()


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


def _carregar_botao(caminho: str, altura_alvo: int = 72) -> pygame.Surface:
    img = pygame.image.load(caminho).convert_alpha()
    proporcao = altura_alvo / img.get_height()
    largura_alvo = int(img.get_width() * proporcao)
    return pygame.transform.scale(img, (largura_alvo, altura_alvo))


def tela_titulo(shader=None, clock=None):
    if clock is None:
        clock = pygame.time.Clock()

    fundo_titulo = pygame.transform.smoothscale(BG_TITULO, (LARGURA_TELA, ALTURA_TELA))
    fundo_menu = pygame.transform.smoothscale(BG, (LARGURA_TELA, ALTURA_TELA))
    camada_titulo = fundo_titulo.copy()
    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)

    # Troque para "" se 'tela inicial.png' já tiver o aviso escrito na imagem
    texto_prompt = "Pressione ENTER ou qualquer tecla"
    fonte_prompt = get_font(22)
    centro_x = LARGURA_TELA // 2
    y_prompt = int(ALTURA_TELA * 0.90)

    pygame.event.clear()
    tempo = 0.0
    saindo = False
    alpha_transicao = 255

    while True:
        dt = clock.tick(60) / 1000.0
        tempo += dt

        tela_ui = shader.limpar_ui() if shader is not None else None

        if not saindo:
            menu_surf.blit(fundo_titulo, (0, 0))

            if texto_prompt:
                alpha_txt = int(135 + 120 * math.sin(tempo * 3.0))
                sombra = fonte_prompt.render(texto_prompt, True, (0, 0, 0))
                sombra.set_alpha(alpha_txt)
                txt = fonte_prompt.render(texto_prompt, True, (240, 235, 220))
                txt.set_alpha(alpha_txt)

                txt_rect = txt.get_rect(center=(centro_x, y_prompt))
                menu_surf.blit(sombra, (txt_rect.x + 2, txt_rect.y + 2))
                menu_surf.blit(txt, txt_rect)

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if evento.type == pygame.KEYDOWN:
                    saindo = True
                    break
                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    saindo = True
                    break
        else:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            alpha_transicao = max(0, alpha_transicao - int(900 * dt))
            menu_surf.blit(fundo_menu, (0, 0))
            camada_titulo.set_alpha(alpha_transicao)
            menu_surf.blit(camada_titulo, (0, 0))

            if alpha_transicao <= 0:
                pygame.event.clear()
                return

        _apresentar_frame(shader, tela_ui, menu_surf)


def main_menu(
    shader=None,
    clock=None,
    gerenciador_saves=None,
    sfx=None,
    musica=None,
    mostrar_tela_titulo: bool = True,
):
    if clock is None:
        clock = pygame.time.Clock()

    if mostrar_tela_titulo:
        tela_titulo(shader=shader, clock=clock)

    fundo_menu = pygame.transform.smoothscale(BG, (LARGURA_TELA, ALTURA_TELA))
    menu_surf = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)

    centro_x = LARGURA_TELA // 2
    y_titulo = int(ALTURA_TELA * 0.14)
    y_jogar = int(ALTURA_TELA * 0.38)
    y_opcoes = int(ALTURA_TELA * 0.60)
    y_sair = int(ALTURA_TELA * 0.82)

    img_jogar = _carregar_botao("assets/sprites/botoes/botao começar.png")
    img_opcoes = _carregar_botao("assets/sprites/botoes/botao opções.png")
    img_sair = _carregar_botao("assets/sprites/botoes/botao sair do jogo.png")

    botao_jogar = Button(
        image=img_jogar,
        pos=(centro_x, y_jogar),
        text_input="",
        font=get_font(28),
        base_color="#d7fcd4",
        hovering_color="White",
    )
    botao_opcoes = Button(
        image=img_opcoes,
        pos=(centro_x, y_opcoes),
        text_input="",
        font=get_font(28),
        base_color="#d7fcd4",
        hovering_color="White",
    )
    botao_sair = Button(
        image=img_sair,
        pos=(centro_x, y_sair),
        text_input="",
        font=get_font(28),
        base_color="#d7fcd4",
        hovering_color="White",
    )

    botoes = [botao_jogar, botao_opcoes, botao_sair]
    titulo = get_font(48).render("", True, "#b68f40")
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