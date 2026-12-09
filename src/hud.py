import pygame
from barra_vida_boss import BarraVidaBoss

class HUD:
    def __init__(self, escala=3):
        self.modo_dev = 0  # <------------------------------- HUD USUÁRIO É 0, HUD DEV É 1
        self.escala = escala

        self.fonte_hud = pygame.font.SysFont("arial", 22, bold=True)
        self.fonte_ui = pygame.font.SysFont("arial", 18)
        self.fonte_cooldown = pygame.font.SysFont("arial", 16, bold=True)
        self.cor_texto = (255, 255, 255)
        self.cor_vida = (255, 100, 100)

        # Posição da barra de vida
        self.hud_x = 0
        self.hud_y = 0

        self.offset_x = 6 * self.escala
        self.offset_y = 6 * self.escala

        self.moldura = self.carregar_escalar("assets/sprites/barra de vida jogador/moldura.png")
        self.barra_vermelha = self.carregar_escalar("assets/sprites/barra de vida jogador/vida restante.png")
        self.area_barra_vermelha = self.barra_vermelha.get_bounding_rect()
        self.barra_cinza = self.carregar_escalar("assets/sprites/barra de vida jogador/vida perdida.png")

        self.icone_manekineko = self.carregar_icone("assets/sprites/Coletaveis/MANEKI NEKO hud.png")
        self.icone_moeda = self.carregar_icone("assets/sprites/Coletaveis/moeda_hud.png")
        self.icone_nigiri = self.carregar_icone("assets/sprites/Coletaveis/onigiri_hud.png")

        # Spritesheet de 6 frames do brasão do ataque relâmpago
        self.frames_relampago = self.carregar_frames_icone(
            "assets/sprites/ui/hub_relampago_sprite.png",
            num_frames=6,
            tamanho=46,
        )

        self.barra_boss = BarraVidaBoss()

    def carregar_escalar(self, caminho):
        img = pygame.image.load(caminho).convert_alpha()
        largura = int(img.get_width() * self.escala)
        altura = int(img.get_height() * self.escala)
        return pygame.transform.scale(img, (largura, altura))

    def carregar_icone(self, caminho, tamanho=33):
        img = pygame.image.load(caminho).convert_alpha()
        return pygame.transform.scale(img, (tamanho, tamanho))

    def carregar_frames_icone(self, caminho, num_frames=6, tamanho=46):
        sheet = pygame.image.load(caminho).convert_alpha()
        frame_w = sheet.get_width() // num_frames
        frame_h = sheet.get_height()
        frames = []
        for i in range(num_frames):
            quadro = sheet.subsurface(pygame.Rect(i * frame_w, 0, frame_w, frame_h))
            frames.append(pygame.transform.smoothscale(quadro, (tamanho, tamanho)))
        return frames

    def _desenhar_contador(self, tela, icone, valor, x, y):
        tela.blit(icone, (x, y))

        valor_str = str(valor)
        sombra = self.fonte_hud.render(valor_str, True, (0, 0, 0))
        texto = self.fonte_hud.render(valor_str, True, (255, 255, 255))

        valor_x = x + icone.get_width() + 8
        valor_y = y + (icone.get_height() - texto.get_height()) // 2

        tela.blit(sombra, (valor_x + 2, valor_y + 2))
        tela.blit(texto, (valor_x, valor_y))

    def _desenhar_icone_relampago(self, tela, jogador, x, y):
        # Só aparece depois que o jogador comprar o ataque relâmpago no templo
        if getattr(jogador, "ataque_relampago_nivel", 0) <= 0:
            return

        raio_max = max(0.001, getattr(jogador, "cooldown_relampago_max", 2.6))
        raio_atual = max(0.0, getattr(jogador, "cooldown_relampago", 0.0))
        progresso = 1.0 - min(1.0, raio_atual / raio_max)

        if progresso < 1.0:
            # Frames 0 a 4 representam o enchimento gradual do raio
            indice = min(4, int(progresso * 5))
            frame = self.frames_relampago[indice]
            tela.blit(frame, (x, y))

            # Contador regressivo discreto ao lado enquanto recarrega
            txt_tempo = f"{raio_atual:.1f}s"
            sombra = self.fonte_cooldown.render(txt_tempo, True, (0, 0, 0))
            texto = self.fonte_cooldown.render(txt_tempo, True, (165, 215, 240))
            tx = x + frame.get_width() + 6
            ty = y + (frame.get_height() - texto.get_height()) // 2
            tela.blit(sombra, (tx + 1, ty + 1))
            tela.blit(texto, (tx, ty))
        else:
            # Quando carregado (100%), alterna entre os frames 4 e 5 para pulsar energia
            pulso = (pygame.time.get_ticks() // 160) % 2
            frame = self.frames_relampago[4 + pulso]
            tela.blit(frame, (x, y))

    def desenhar_hud_jogador(self, tela, jogador):
        if not jogador:
            return
        vida_atual = getattr(jogador, "vida", 0)
        vida_max = getattr(jogador, "vida_maxima", 100)

        proporcao = max(0.0, min(1.0, vida_atual / vida_max)) if vida_max > 0 else 0.0

        pos_barra = (self.hud_x + self.offset_x, self.hud_y + self.offset_y)
        tela.blit(self.barra_cinza, pos_barra)

        area_recorte = self.area_barra_vermelha.copy()
        area_recorte.width = int(area_recorte.width * proporcao)
        if area_recorte.width > 0:
            pos_vermelha = (pos_barra[0] + area_recorte.x, pos_barra[1] + area_recorte.y)
            tela.blit(self.barra_vermelha, pos_vermelha, area_recorte)

        # Moldura da vida
        tela.blit(self.moldura, (self.hud_x + 3, self.hud_y + 18))

        col_x = self.hud_x + 8
        col_y = self.hud_y + self.moldura.get_height() + 8

        manekis = getattr(jogador, "manekinekos", 0)
        moedas = getattr(jogador, "moedas", 0)
        nigiris = getattr(jogador, "nigiris", 0)

        self._desenhar_contador(tela, self.icone_manekineko, manekis, col_x, col_y)
        self._desenhar_contador(tela, self.icone_moeda, moedas, col_x, col_y + 32)
        self._desenhar_contador(tela, self.icone_nigiri, nigiris, col_x, col_y + 64)

        # Brasão animado do ataque relâmpago logo abaixo do nigiri
        self._desenhar_icone_relampago(tela, jogador, col_x - 4, col_y + 100)

    def alternar_modo_dev(self):
        self.modo_dev = not self.modo_dev

    def desenhar(self, tela, scene):
        if not scene:
            return
        if self.modo_dev:
            self._desenhar_modo_dev(tela, scene)
        else:
            self.desenhar_hud_jogador(tela, scene.jogador)
            if scene.Imortal_debug:
                aviso = self.fonte_hud.render("Imortal ativo (Shift + I)", True, self.cor_texto)
                tela.blit(aviso, aviso.get_rect(midtop=(tela.get_width() // 2, 18)))

        self.barra_boss.desenhar(tela, scene)

    def _desenhar_modo_dev(self, tela, scene):
        hud_controles = self.fonte_ui.render(
            "[A/D] Mover | [ESPAÇO] Pulo | [W/S] Escadas | [R] Novo Mapa", True, self.cor_texto
        )
        tela.blit(hud_controles, (20, 20))

        inf_jump_status = "[J] [X] Infinite Jump" if scene.Infinite_jump_debug else "[J] [ ] Infinite Jump"
        deb_all_status = "[P] [X] All" if scene.All_colision_debug else "[P] [ ] All"
        deb_tile_status = "[T] [X] Tiles" if scene.Tile_colision_debug else "[T] [ ] Tiles"
        deb_entities_status = "[E] [X] Entities" if scene.Entities_colision_debug else "[E] [ ] Entities"
        deb_coletables_status = "[C] [X] Coletables" if scene.Coletables_colision_debug else "[C] [ ] Coletables"
        hud_debug = self.fonte_ui.render(
            f"Debug: {deb_all_status} | {deb_tile_status} | {deb_entities_status} | {deb_coletables_status} | {inf_jump_status} | [F1] Ocultar Mapa",
            True,
            self.cor_texto,
        )
        tela.blit(hud_debug, (20, 48))

        enq_camera_status = (
            "[F2] [X] Enquadrar Camera na Sala" if scene.Enquadrar_camera_Sala else "[F2] [ ] Enquadrar Camera na Sala"
        )
        imortal_status = "[Shift + I] [X] Imortal" if scene.Imortal_debug else "[Shift + I] [ ] Imortal"
        hud_debug2 = self.fonte_ui.render(f"Debug: {enq_camera_status} | {imortal_status}", True, self.cor_texto)
        tela.blit(hud_debug2, (20, 96))
        vida_atual = getattr(scene.jogador, "vida", 0)
        moedas_atuais = getattr(scene.jogador, "moedas", 0)
        manekis = getattr(scene.jogador, "manekinekos", 0)
        hud_status = self.fonte_ui.render(
            f"Vida: {vida_atual} | Moedas: {moedas_atuais} | Maneki-nekos: {manekis}", True, self.cor_vida
        )
        tela.blit(hud_status, (20, 70))
