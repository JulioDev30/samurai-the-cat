import os
import pygame
from config import LARGURA_TELA, ALTURA_TELA, TILE_SIZE
from upgrades import CATALOGO_UPGRADES

SPRITE_ESTATUA_PADRAO = "assets/sprites/sprites_npcs/estatua_sprite.png"
SPRITE_MENU_TEMPLO = "assets/sprites/ui/menu_templo.png"
SPRITE_BARRA_NORMAL = "assets/sprites/ui/barra_item.png"
SPRITE_BARRA_SEL = "assets/sprites/ui/barra_item_sel.png"
SPRITE_CAIXA_DESC = "assets/sprites/ui/caixa_desc.png"
FONTE_TEMPLO_PATH = "assets/sprites/ui/fonte_templo.ttf"


def _resolver_caminho_asset(caminho: str) -> str:
    if os.path.exists(caminho):
        return caminho
    raiz_projeto = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    candidato = os.path.join(raiz_projeto, caminho)
    if os.path.exists(candidato):
        return candidato
    return caminho


def _carregar_fonte_templo(tamanho: int) -> pygame.font.Font:
    caminho_ttf = _resolver_caminho_asset(FONTE_TEMPLO_PATH)
    if os.path.exists(caminho_ttf):
        try:
            return pygame.font.Font(caminho_ttf, tamanho)
        except Exception as e:
            print(f"[AVISO] Falha ao carregar fonte customizada ({caminho_ttf}): {e}")

    fontes_sistema = ["yumincho", "msmincho", "hgminchob", "simsun", "georgia"]
    for nome in fontes_sistema:
        encontrada = pygame.font.match_font(nome)
        if encontrada:
            return pygame.font.Font(encontrada, tamanho)

    return pygame.font.Font(None, tamanho + 4)


def _desenhar_texto_sombra(
    tela: pygame.Surface,
    fonte: pygame.font.Font,
    texto: str,
    cor: tuple[int, int, int],
    pos: tuple[int, int],
    cor_sombra: tuple[int, int, int] = (10, 10, 14),
) -> pygame.Surface:
    sombra = fonte.render(texto, True, cor_sombra)
    principal = fonte.render(texto, True, cor)
    tela.blit(sombra, (pos[0] + 2, pos[1] + 2))
    tela.blit(principal, pos)
    return principal


def _carregar_imagem_segura(caminho: str) -> pygame.Surface:
    caminho_resolvido = _resolver_caminho_asset(caminho)
    img = pygame.image.load(caminho_resolvido)
    if pygame.display.get_surface() is not None:
        img = img.convert_alpha()
    return img


def _carregar_sprite_recortado(caminho: str) -> pygame.Surface:
    img = _carregar_imagem_segura(caminho)
    canto = img.get_at((0, 0))
    if canto.a > 240 and canto.r > 240 and canto.g > 240 and canto.b > 240:
        img_colorkey = img.copy()
        img_colorkey.set_colorkey((255, 255, 255))
        bounds = img_colorkey.get_bounding_rect()
        if bounds.width > 0 and bounds.height > 0:
            recortada = pygame.Surface(bounds.size, pygame.SRCALPHA)
            recortada.blit(img, (0, 0), bounds)
            return recortada

    bounds = img.get_bounding_rect()
    if bounds.width > 0 and bounds.height > 0:
        return img.subsurface(bounds).copy()
    return img


class EstatuaTemplo:
    def __init__(self, x: float, y: float, sprite_path: str | None = None):
        largura = TILE_SIZE * 2
        altura = TILE_SIZE * 3
        self.rect = pygame.Rect(int(x), int(y), largura, altura)
        self.sprite: pygame.Surface | None = None

        caminho = sprite_path or SPRITE_ESTATUA_PADRAO
        if caminho:
            try:
                img = _carregar_imagem_segura(caminho)
                self.sprite = pygame.transform.scale(img, (largura, altura))
            except Exception as e:
                print(f"[AVISO] Não foi possível carregar sprite da estátua ({caminho}): {e}")

    def desenhar(self, tela: pygame.Surface, cam_x: float, cam_y: float, jogador_perto: bool, fonte: pygame.font.Font):
        px = int(self.rect.x - cam_x)
        py = int(self.rect.y - cam_y)

        if self.sprite is not None:
            tela.blit(self.sprite, (px, py))
        else:
            base = pygame.Rect(px + 6, py + self.rect.height - 18, self.rect.width - 12, 18)
            corpo = pygame.Rect(px + 14, py + 16, self.rect.width - 28, self.rect.height - 32)
            cabeca = pygame.Rect(px + 18, py + 4, self.rect.width - 36, 16)
            pygame.draw.rect(tela, (95, 102, 118), base, border_radius=3)
            pygame.draw.rect(tela, (125, 134, 152), corpo, border_radius=5)
            pygame.draw.rect(tela, (145, 154, 172), cabeca, border_radius=4)
            pygame.draw.circle(tela, (110, 225, 255), (px + self.rect.width // 2 - 5, py + 11), 2)
            pygame.draw.circle(tela, (110, 225, 255), (px + self.rect.width // 2 + 5, py + 11), 2)

        if jogador_perto:
            aviso = fonte.render("[E] Estátua do Templo", True, (255, 230, 130))
            aviso_x = px + self.rect.width // 2 - aviso.get_width() // 2
            aviso_y = py - 24
            fundo = pygame.Rect(aviso_x - 6, aviso_y - 3, aviso.get_width() + 12, aviso.get_height() + 6)
            pygame.draw.rect(tela, (15, 18, 26, 220), fundo, border_radius=4)
            pygame.draw.rect(tela, (210, 180, 90), fundo, width=1, border_radius=4)
            tela.blit(aviso, (aviso_x, aviso_y))


class MenuTemplo:
    def __init__(self):
        self.ativo = False
        self.chaves = list(CATALOGO_UPGRADES.keys())
        self.indice_selecionado = 0
        self.mensagem_feedback = ""
        self.cor_feedback = (255, 230, 120)
        self.timer_feedback = 0.0
        self.rects_itens: list[pygame.Rect] = []
        self.on_compra_sucesso = None

        self.fonte_titulo = _carregar_fonte_templo(24)
        self.fonte_item = _carregar_fonte_templo(17)
        self.fonte_desc = _carregar_fonte_templo(16)
        self.fonte_info = _carregar_fonte_templo(14)

        self.sprite_fundo: pygame.Surface | None = None
        self.sprite_barra: pygame.Surface | None = None
        self.sprite_barra_sel: pygame.Surface | None = None
        self.sprite_desc: pygame.Surface | None = None

        for attr, caminho in (
            ("sprite_fundo", SPRITE_MENU_TEMPLO),
            ("sprite_barra", SPRITE_BARRA_NORMAL),
            ("sprite_barra_sel", SPRITE_BARRA_SEL),
            ("sprite_desc", SPRITE_CAIXA_DESC),
        ):
            try:
                setattr(self, attr, _carregar_sprite_recortado(caminho))
            except Exception as e:
                print(f"[AVISO] Sprite UI não carregado ({caminho}): {e}")

    def abrir(self):
        self.ativo = True
        self.indice_selecionado = 0
        self.mensagem_feedback = ""
        self.timer_feedback = 0.0

    def fechar(self):
        self.ativo = False

    def atualizar(self, dt: float, keydown: int | None, mouse_down: int, jogador, sfx=None):
        if not self.ativo or jogador is None:
            return

        if self.timer_feedback > 0:
            self.timer_feedback = max(0.0, self.timer_feedback - dt)
            if self.timer_feedback == 0:
                self.mensagem_feedback = ""

        # Navegação por teclado
        if keydown in (pygame.K_e, pygame.K_z, pygame.K_ESCAPE):
            self.fechar()
            return
        elif keydown in (pygame.K_UP, pygame.K_w):
            self.indice_selecionado = (self.indice_selecionado - 1) % len(self.chaves)
        elif keydown in (pygame.K_DOWN, pygame.K_s):
            self.indice_selecionado = (self.indice_selecionado + 1) % len(self.chaves)
        elif keydown in (pygame.K_RETURN, pygame.K_SPACE):
            self._tentar_comprar(jogador, sfx)

        # Navegação / compra com mouse
        pos_mouse = pygame.mouse.get_pos()
        for idx, rect_item in enumerate(self.rects_itens):
            if rect_item.collidepoint(pos_mouse):
                self.indice_selecionado = idx
                if mouse_down == 1:
                    self._tentar_comprar(jogador, sfx)
                break

    def _tentar_comprar(self, jogador, sfx=None):
        if not hasattr(jogador, "upgrades"):
            self.mensagem_feedback = "Sistema de upgrades não iniciado no jogador."
            self.cor_feedback = (255, 100, 100)
            self.timer_feedback = 2.5
            return

        chave = self.chaves[self.indice_selecionado]
        sucesso, msg = jogador.upgrades.comprar(chave, jogador)
        self.mensagem_feedback = msg.replace("moedas", "Maneki Neko").replace("moeda", "Maneki Neko")
        self.cor_feedback = (120, 245, 140) if sucesso else (255, 110, 110)
        self.timer_feedback = 2.2

        if sucesso:
            if sfx is not None and hasattr(sfx, "tocar_moeda"):
                sfx.tocar_moeda()
            if callable(self.on_compra_sucesso):
                self.on_compra_sucesso()

    def desenhar(self, tela: pygame.Surface, jogador):
        if not self.ativo or jogador is None:
            return

        # Fundo escurecido
        overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
        overlay.fill((8, 10, 16, 195))
        tela.blit(overlay, (0, 0))

        # Área interna útil
        largura_painel = min(640, LARGURA_TELA - 140)
        altura_painel = min(450, ALTURA_TELA - 120)
        px = (LARGURA_TELA - largura_painel) // 2
        py = (ALTURA_TELA - altura_painel) // 2 + 34

        painel = pygame.Rect(px, py, largura_painel, altura_painel)

        if self.sprite_fundo is not None:
            margem_x = 95
            altura_telhado = 120
            margem_base = 34
            fundo_esc = pygame.transform.scale(
                self.sprite_fundo,
                (largura_painel + margem_x * 2, altura_painel + altura_telhado + margem_base),
            )
            tela.blit(fundo_esc, (px - margem_x, py - altura_telhado))
        else:
            pygame.draw.rect(tela, (20, 24, 34), painel, border_radius=10)
            pygame.draw.rect(tela, (212, 175, 85), painel, width=2, border_radius=10)

        # Cabeçalho + Saldo de Maneki Neko
        _desenhar_texto_sombra(
            tela,
            self.fonte_titulo,
            "SANTUÁRIO DAS MELHORIAS",
            (255, 225, 120),
            (px + 20, py + 14),
        )

        maneki_nekos_atuais = getattr(jogador, "manekinekos", 0)
        txt_maneki_nekos_str = f"Maneki Neko: {maneki_nekos_atuais}"
        largura_moedas = self.fonte_item.size(txt_maneki_nekos_str)[0]
        _desenhar_texto_sombra(
            tela,
            self.fonte_item,
            txt_maneki_nekos_str,
            (255, 215, 70),
            (px + largura_painel - largura_moedas - 20, py + 18),
        )

        pygame.draw.line(tela, (65, 72, 92), (px + 18, py + 52), (px + largura_painel - 18, py + 52), 1)

        # Lista de Upgrades (barras com comprimento reduzido)
        self.rects_itens.clear()
        y_lista = py + 64
        altura_linha = 44
        recuo_barra = 72
        recuo_desc = 36

        upgrades = getattr(jogador, "upgrades", None)

        for idx, chave in enumerate(self.chaves):
            info = CATALOGO_UPGRADES[chave]
            selecionado = idx == self.indice_selecionado
            rect_linha = pygame.Rect(
                px + recuo_barra,
                y_lista,
                largura_painel - recuo_barra * 2,
                altura_linha - 4,
            )
            self.rects_itens.append(rect_linha)

            barra_atual = self.sprite_barra_sel if selecionado else self.sprite_barra
            if barra_atual is not None:
                barra_esc = pygame.transform.scale(barra_atual, (rect_linha.width, rect_linha.height))
                tela.blit(barra_esc, rect_linha.topleft)
            else:
                cor_fundo = (44, 52, 74) if selecionado else (28, 33, 46)
                cor_borda = (245, 205, 95) if selecionado else (52, 58, 76)
                pygame.draw.rect(tela, cor_fundo, rect_linha, border_radius=6)
                pygame.draw.rect(tela, cor_borda, rect_linha, width=2 if selecionado else 1, border_radius=6)

            nivel = upgrades.niveis.get(chave, 0) if upgrades else 0
            nivel_max = info["nivel_max"]
            maximizado = nivel >= nivel_max

            nome_fmt = f"{info['nome']}  [Nv. {nivel}/{nivel_max}]"
            cor_nome = (255, 255, 255) if selecionado else (210, 215, 225)
            altura_txt = self.fonte_item.get_height()
            y_txt = rect_linha.y + (rect_linha.height - altura_txt) // 2

            _desenhar_texto_sombra(
                tela,
                self.fonte_item,
                nome_fmt,
                cor_nome,
                (rect_linha.x + 14, y_txt),
            )

            if maximizado:
                txt_preco = "MÁXIMO"
                cor_preco = (130, 220, 150)
            else:
                preco = upgrades.obter_preco(chave) if upgrades else info["preco_base"]
                txt_preco = f"{preco} Maneki Neko"
                cor_preco = (255, 215, 80) if maneki_nekos_atuais >= preco else (235, 105, 105)

            largura_preco = self.fonte_item.size(txt_preco)[0]
            _desenhar_texto_sombra(
                tela,
                self.fonte_item,
                txt_preco,
                cor_preco,
                (rect_linha.right - largura_preco - 14, y_txt),
            )

            y_lista += altura_linha

        # Caixa de Descrição do Item Selecionado
        chave_sel = self.chaves[self.indice_selecionado]
        info_sel = CATALOGO_UPGRADES[chave_sel]
        caixa_desc = pygame.Rect(
            px + recuo_desc,
            y_lista + 8,
            largura_painel - recuo_desc * 2,
            66,
        )

        if self.sprite_desc is not None:
            desc_esc = pygame.transform.scale(self.sprite_desc, (caixa_desc.width, caixa_desc.height))
            tela.blit(desc_esc, caixa_desc.topleft)
        else:
            pygame.draw.rect(tela, (15, 18, 26), caixa_desc, border_radius=6)
            pygame.draw.rect(tela, (65, 72, 92), caixa_desc, width=1, border_radius=6)

        _desenhar_texto_sombra(
            tela,
            self.fonte_info,
            "DESCRIÇÃO:",
            (150, 175, 215),
            (caixa_desc.x + 14, caixa_desc.y + 9),
        )
        _desenhar_texto_sombra(
            tela,
            self.fonte_desc,
            info_sel["descricao"],
            (235, 238, 245),
            (caixa_desc.x + 14, caixa_desc.y + 32),
        )

        # Mensagem de feedback (compra ou erro)
        if self.mensagem_feedback:
            _desenhar_texto_sombra(
                tela,
                self.fonte_desc,
                self.mensagem_feedback,
                self.cor_feedback,
                (px + recuo_desc, painel.bottom - 52),
            )

        # Rodapé de controles
        rodape_txt = "[W/S ou Setas] Navegar   |   [ENTER] Comprar   |   [E / Z] Fechar"
        largura_rodape = self.fonte_info.size(rodape_txt)[0]
        _desenhar_texto_sombra(
            tela,
            self.fonte_info,
            rodape_txt,
            (165, 172, 190),
            (px + largura_painel // 2 - largura_rodape // 2, painel.bottom - 24),
        )
