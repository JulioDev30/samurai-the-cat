from typing import TYPE_CHECKING
import os
import random
import pygame
from arte_e_animacao.spritesheet import Spritesheet
from coletaveis.coletavel import Coletavel
from coletaveis.aneis import CATALOGO_ANEIS
from subtitle import distancia_ate_jogador
from config import CONTROLES, controle_pressionado, nome_controle

if TYPE_CHECKING:
    from scene import Scene


def _criar_efeito_anel(nome_anel: str):
    def _aplicar(jogador):
        jogador.equipar_anel(nome_anel)
    return _aplicar


def aumentar_vida_max(jogador):
    jogador.vida_maxima += 20
    jogador.vida += 20


def cura_total(jogador):
    jogador.vida = jogador.vida_maxima


def aumento_de_dano(jogador):
    jogador.bonus_dano += 10


def pulo_triplo(jogador):
    jogador.pulos_restantes += 1
    jogador.pulos_restantes_max += 1


def dash_duplo(jogador):  # É SÓ UM MOCK, CONSERTAR DEPOIS DO MERGE
    jogador.dashs_restantes += 1
    jogador.dashs_restantes_max += 1


def restaurar_vida_extra(jogador):
    jogador.totens_imortalidade += 1


def aumentar_velocidade(jogador):
    jogador.velocidade *= 1.25


def maneki_neko(jogador):
    jogador.manekinekos += 1


ITENS_LOJA = {
    "vida_max": {
        "nome": "Temaki",
        "preco": 50,
        "sprite": "assets/sprites/loja/temaki.png",
        "efeito": aumentar_vida_max,
    },
    "cura_total": {
        "nome": "Lata de Sardinha",
        "preco": 30,
        "sprite": "assets/sprites/loja/sardinha.png",
        "efeito": cura_total,
    },
    "dmg_boost": {
        "nome": "Catnip",
        "preco": 45,
        "sprite": "assets/sprites/loja/catnip.png",
        "efeito": aumento_de_dano,
    },
    "vida_bonus": {
        "nome": "Amuleto da Sorte",
        "preco": 300,
        "sprite": "assets/sprites/loja/omamori.png",
        "efeito": restaurar_vida_extra,
    },
    "velocidade_bonus": {
        "nome": "Chá Matcha",
        "preco": 100,
        "sprite": "assets/sprites/loja/matcha.png",
        "efeito": aumentar_velocidade,
    },
    "maneki_neko": {
        "nome": "Maneki Neko",
        "preco": 250,
        "sprite": "assets/sprites/Coletaveis/MANEKI NEKO COLETÁVEL.png",
        "scale": 0.1,
        "efeito": maneki_neko,
    },
}

for nome_anel, dados in CATALOGO_ANEIS.items():
    chave_anel = f"anel_{nome_anel.lower().replace(' ', '_')}"
    ITENS_LOJA[chave_anel] = {
        "nome": nome_anel,
        "descricao": dados.get("descricao", ""),
        "sprite": dados["sprite"],
        "preco": dados.get("preco", 120),
        "scale": dados.get("scale", 1.0),
        "efeito": _criar_efeito_anel(nome_anel),
        "eh_anel": True,
    }


class ItemLoja(Coletavel):
    def __init__(self, x: float, y: float, chave_item: str, dados_item: dict, scale: float = 0.35):
        self.chave_item = chave_item
        self.nome = dados_item["nome"]
        self.preco = int(dados_item["preco"])
        self.efeito = dados_item["efeito"]

        escala_item = float(dados_item.get("scale", scale))
        largura_frame = dados_item.get("largura")
        altura_frame = dados_item.get("altura")

        sprite_surf = self._carregar_sprite(
            dados_item.get("sprite", ""),
            escala_item,
            largura_frame,
            altura_frame,
        )
        w, h = sprite_surf.get_size()

        super().__init__(
            x=x,
            y=y,
            w=w,
            h=h,
            tipo=f"loja_{chave_item}",
            scale=1.0,
            requer_interacao=True,
            distancia_interacao=110,
        )
        self.sprite = sprite_surf
        self._fonte_ui = pygame.font.SysFont("arial", 16, bold=True)

    @staticmethod
    def _carregar_sprite(
        caminho: str,
        scale: float,
        largura: int | None = None,
        altura: int | None = None,
    ) -> pygame.Surface:
        if caminho and os.path.isfile(caminho):
            sheet = Spritesheet(caminho)
            w = largura if largura is not None else sheet.image.get_width()
            h = altura if altura is not None else sheet.image.get_height()
            return sheet.get_scaled_image(0, 0, w, h, scale)

        placeholder = pygame.Surface((36, 36), pygame.SRCALPHA)
        pygame.draw.rect(placeholder, (255, 209, 102), (0, 0, 36, 36), border_radius=6)
        pygame.draw.rect(placeholder, (40, 40, 45), (0, 0, 36, 36), width=2, border_radius=6)
        return placeholder

    def _eh_item_mais_proximo(self) -> bool:
        """Retorna True apenas se este for o ItemLoja não coletado mais próximo do jogador."""
        if self.coletado or not self.scene or not self.scene.jogador:
            return False

        jogador = self.scene.jogador
        minha_dist = distancia_ate_jogador(self, jogador)
        if minha_dist > self.distancia_interacao:
            return False

        for outro in self.scene.coletaveis:
            if outro is None or outro is self or outro.coletado:
                continue
            if not isinstance(outro, ItemLoja):
                continue

            dist_outro = distancia_ate_jogador(outro, jogador)
            if dist_outro < minha_dist:
                return False
            if dist_outro == minha_dist and outro.rect.centerx < self.rect.centerx:
                return False

        return True

    def atualizar(self, dt):
        if self.coletado:
            return

        if self.rotacao_3d:
            self._tempo_3d += dt
            self._angulo_3d = (self._angulo_3d + self.velocidade_giro * dt) % 6.283185307179586

        if not self.scene or not self.scene.jogador:
            return

        binding_comprar = CONTROLES.get("comprar", ("teclado", pygame.K_c))
        if (
            controle_pressionado(binding_comprar, self.scene.keydown, self.scene.mouseDown)
            and self._eh_item_mais_proximo()
        ):
            self.coletar()

    def coletar(self):
        if self.coletado or not self.scene or not self.scene.jogador:
            return

        jogador = self.scene.jogador
        if jogador.moedas < self.preco:
            print(f"Moedas insuficientes para {self.nome}! ({jogador.moedas}/{self.preco})")
            return

        jogador.moedas -= self.preco
        self.efeito(jogador)
        self.coletado = True

        jogador.particulas.emitir_compra(self.rect.centerx, self.rect.centery)
        if self.scene.sfx and hasattr(self.scene.sfx, "tocar_compra"):
            self.scene.sfx.tocar_compra()
        print(f"Comprou {self.nome} por {self.preco} moedas!")

    def draw(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        if self.coletado or not self.sprite:
            return

        rect_tela = pygame.Rect(
            self.rect.x - cam_x,
            self.rect.y - cam_y,
            self.rect.width,
            self.rect.height,
        )
        tela.blit(self.sprite, rect_tela)

        if self._eh_item_mais_proximo():
            pode_pagar = self.scene.jogador.moedas >= self.preco  # type: ignore
            cor_preco = (120, 255, 140) if pode_pagar else (255, 100, 100)
            binding_comprar = CONTROLES.get("comprar", ("teclado", pygame.K_c))
            tecla_txt = nome_controle(binding_comprar)

            txt_nome = self._fonte_ui.render(f"{self.nome} [{tecla_txt}]", True, (245, 245, 245))
            txt_preco = self._fonte_ui.render(f"{self.preco} moedas", True, cor_preco)

            cx = rect_tela.centerx
            tela.blit(txt_nome, txt_nome.get_rect(center=(cx, rect_tela.top - 28)))
            tela.blit(txt_preco, txt_preco.get_rect(center=(cx, rect_tela.top - 10)))


def gerar_loja(
    scene: "Scene | None",
    spawns_loja: list[tuple[float, float]],
    itens_permitidos: list[str] | None = None,
) -> list[ItemLoja]:
    """Sorteia itens únicos de ITENS_LOJA para cada ponto de spawn definido no TMX da sala."""
    if not scene or not spawns_loja:
        return []

    aneis_jogador = set(getattr(scene.jogador, "aneis", [])) if scene.jogador else set()

    chaves_disponiveis = [
        k for k in (itens_permitidos or list(ITENS_LOJA.keys()))
        if k in ITENS_LOJA
        and not (ITENS_LOJA[k].get("eh_anel") and ITENS_LOJA[k]["nome"] in aneis_jogador)
    ]
    if not chaves_disponiveis:
        return []

    qtd = min(len(spawns_loja), len(chaves_disponiveis))
    chaves_sorteadas = random.sample(chaves_disponiveis, qtd)

    criados: list[ItemLoja] = []
    for (x_mundo, y_mundo), chave in zip(spawns_loja, chaves_sorteadas):
        item = ItemLoja(x_mundo, y_mundo, chave, ITENS_LOJA[chave])
        item.scene = scene
        scene.coletaveis.append(item)
        criados.append(item)

    return criados