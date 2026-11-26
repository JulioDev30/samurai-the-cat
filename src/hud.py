import pygame

class HUD:
    def __init__(self, escala=3):

        self.modo_dev = 1  #<------------------------------- SE QUISER DESATIVAR OU ATIVAR OS ATALHOS, É ISSO AQ 

        self.fonte_ui = pygame.font.SysFont("arial", 18)  # ou a mesma fonte da main.py
        self.cor_texto = (255, 255, 255)
        self.cor_vida = (255, 100, 100)

    def alternar_modo_dev(self):
        self.modo_dev = not self.modo_dev

    def desenhar(self, tela, scene):
        if not scene:
            return
        # self._desenhar_hud_jogo(tela, scene.jogador)
        if self.modo_dev:
            self._desenhar_modo_dev(tela, scene)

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