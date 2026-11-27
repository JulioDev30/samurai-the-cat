import pygame

class HUD:
    def __init__(self, escala=3):
        self.escala = escala
        self.modo_dev = 0  #<------------------------------- HUD USUÁRIO É 0, HUD DEV É 1

        self.fonte_hud = pygame.font.SysFont("arial", 22, bold = True)
        self.fonte_ui = pygame.font.SysFont("arial", 18)  # ou a mesma fonte da main.py
        self.cor_texto = (255, 255, 255)
        self.cor_vida = (255, 100, 100)

        #posicao da barra de vida
        self.hud_x = 0
        self.hud_y = 0

        self.offset_x = 6 * self.escala
        self.offset_y = 6 * self.escala

        self.moldura = self.carregar_escalar("assets/sprites/barra de vida jogador/moldura.png")
        self.barra_vermelha = self.carregar_escalar("assets/sprites/barra de vida jogador/vida restante.png")
        self.barra_cinza = self.carregar_escalar("assets/sprites/barra de vida jogador/vida perdida.png")

        self.icone_manekineko = self.carregar_icone("assets/sprites/Coletaveis/MANEKI NEKO COLETÁVEL.png")
        self.icone_moeda = self.carregar_icone("assets/sprites/Coletaveis/moeda hud.png")
        self.icone_nigiri = self.carregar_icone("assets/sprites/Coletaveis/sushi_hud.png")

    def carregar_escalar(self, caminho): #vai escalar a barra de vida de acordo com a escala pre definida e manter a proporção
        img = pygame.image.load(caminho).convert_alpha()
        largura = int(img.get_width() * self.escala)
        altura = int(img.get_height() * self.escala)
        return pygame.transform.scale(img, (largura, altura))

    def carregar_icone(self, caminho, tamanho=30): #manda o icone do coletável pro código
        img = pygame.image.load(caminho).convert_alpha()
        return pygame.transform.scale(img, (tamanho, tamanho))

    def _desenhar_contador(self, tela, icone, valor, x, y): 
        # manda o icone pra esquerda
        tela.blit(icone, (x, y))

        valor_str = str(valor) # prepara pra printar o valor na tela
        sombra = self.fonte_hud.render(valor_str, True, (0, 0, 0))
        valor = self.fonte_hud.render(valor_str, True, (255, 255, 255))

        # localização do valor
        valor_x = x + icone.get_width() + 8
        valor_y = y + (icone.get_height() - valor.get_height()) // 2

        # sombreia por baixo p fazer o contorno e coloca o valor por cima
        tela.blit(sombra, (valor_x + 2, valor_y + 2))
        tela.blit(valor, (valor_x, valor_y))

    def desenhar_hud_jogador(self, tela, jogador):
        if not jogador:
            return
        vida_atual = getattr(jogador, "vida", 0)
        vida_max = getattr(jogador, "vida_maxima", 100)

        proporcao = max(0.0, min(1.0, vida_atual / vida_max)) if vida_max > 0 else 0.0

        pos_barra = (self.hud_x + self.offset_x, self.hud_y + self.offset_y)
        largura_atual = int(self.barra_vermelha.get_width() * proporcao)
        altura_barra = self.barra_vermelha.get_height()


        tela.blit(self.barra_cinza, pos_barra) #barra cinza

        if largura_atual > 0:
            area_recorte = pygame.Rect(0, 0, largura_atual, altura_barra) #sai recortando a barra conforme a vida
            tela.blit(self.barra_vermelha, pos_barra, area_recorte) #barra vermelha

        # moldura
        tela.blit(self.moldura, (self.hud_x, self.hud_y + 18))

        col_x = self.hud_x + 8
        col_y = self.hud_y + self.moldura.get_height() + 8

        manekis = getattr(jogador, "manekinekos", 0)
        moedas = getattr(jogador, "moedas", 0)
        nigiris = getattr(jogador, "nigiris", 0)

        #aplica o método e desenha
        self._desenhar_contador(tela, self.icone_manekineko, manekis, col_x, col_y)
        self._desenhar_contador(tela, self.icone_moeda, moedas, col_x, col_y + 32)
        self._desenhar_contador(tela, self.icone_nigiri, nigiris, col_x, col_y + 64)



    def alternar_modo_dev(self):
        self.modo_dev = not self.modo_dev

    def desenhar(self, tela, scene):
        if not scene:
            return
        # self._desenhar_hud_jogo(tela, scene.jogador)
        if self.modo_dev:
            self._desenhar_modo_dev(tela, scene)
        else:
            self.desenhar_hud_jogador(tela, scene.jogador)

    def _desenhar_modo_dev(self, tela, scene):
        hud_controles = self.fonte_ui.render("[A/D] Mover | [ESPAÇO] Pulo | [W/S] Escadas | [R] Novo Mapa", True, self.cor_texto)
        tela.blit(hud_controles, (20, 20))
        
        inf_jump_status = "[J] [X] Infinite Jump" if scene.Infinite_jump_debug else "[J] [ ] Infinite Jump"
        deb_all_status = "[P] [X] All" if scene.All_colision_debug else "[P] [ ] All"
        deb_tile_status = "[T] [X] Tiles" if scene.Tile_colision_debug else "[T] [ ] Tiles"
        deb_entities_status = "[E] [X] Entities" if scene.Entities_colision_debug else "[E] [ ] Entities"
        deb_coletables_status = "[C] [X] Coletables" if scene.Coletables_colision_debug else "[C] [ ] Coletables"
        hud_debug = self.fonte_ui.render(f"Debug: {deb_all_status} | {deb_tile_status} | {deb_entities_status} | {deb_coletables_status} | {inf_jump_status} | [F1] Ocultar Mapa", True, self.cor_texto)
        tela.blit(hud_debug, (20, 48))        
        
        
        enq_camera_status = "[F2] [X] Enquadrar Camera na Sala" if scene.Enquadrar_camera_Sala else "[F2] [ ] Enquadrar Camera na Sala"
        imortal_status = "[ I ] [X] Imortal" if scene.Imortal_debug else "[ I ] [ ] Imortal"
        hud_debug2 = self.fonte_ui.render(f"Debug: {enq_camera_status} | {imortal_status}", True, self.cor_texto)
        tela.blit(hud_debug2, (20, 96))
        vida_atual = getattr(scene.jogador, 'vida', 0)
        moedas_atuais = getattr(scene.jogador, 'moedas', 0)
        manekis = getattr(scene.jogador, 'manekinekos', 0)
        hud_status = self.fonte_ui.render(f"Vida: {vida_atual} | Moedas: {moedas_atuais} | Maneki-nekos: {manekis}", True, self.cor_vida)
        tela.blit(hud_status, (20, 70))