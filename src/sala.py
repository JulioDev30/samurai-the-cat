import pytmx
import random
from config import SALA_LARGURA_TILES, SALA_ALTURA_TILES,TILE_CONEXAO,TILE_PORTAL, TILE_VAZIO
from mapa import TipoSala, carregar_tmx_individual

class Sala:
    def __init__(self, gx, gy, tipo):
        self.gx = gx
        self.gy = gy
        self.tipo = tipo
        self.conexoes = set()
        self.descoberta = (tipo == TipoSala.INICIO)
        self.tem_portal = False
        self.pos_portal = None 
        self.grid = []
        self.tileId = []
        self.tmx_data = None
        self.carregar_dados_sala()
        self.objetos = []

    def carregar_dados_sala(self):
        self.tmx_data = carregar_tmx_individual(self.tipo)

        if self.tmx_data is not None:
            self.grid = []
            self.objetos = []
            for y in range(SALA_ALTURA_TILES):
                linha = []
                for x in range(SALA_LARGURA_TILES):
                    tile_logico = 0
                    for layer_idx in range(len(self.tmx_data.layers) - 1, -1, -1):
                        layer = self.tmx_data.layers[layer_idx]
                        if not isinstance(layer, pytmx.TiledTileLayer):
                            continue
                        # IGNORA COMPLETAMENTE camadas de fundo ou estéticas pelo nome
                        nome_camada = layer.name.lower() # type: ignore
                        if "camada de blocos 1" in nome_camada or "fundo" in nome_camada or "background" in nome_camada:
                            continue
                        
                        gid = self.tmx_data.get_tile_gid(x, y, layer_idx)
                        # Se houver um tile válido nas outras camadas (paredes, plataformas), gera colisão
                        if gid and gid > 0:
                            gid_original = self.tmx_data.tiledgidmap[gid]  # valor real do arquivo
                            tile_logico = gid_original
                            break
                    linha.append(tile_logico)
                self.grid.append(linha)
            for layer in self.tmx_data.layers:
                if isinstance(layer, pytmx.TiledObjectGroup):
                    for obj in layer:
                        self.objetos.append({
                            'id': obj.id,
                            'nome': obj.name,
                            'type': obj.type,
                            'x': obj.x,             # Posição X em pixels
                            'y': obj.y,             # Posição Y em pixels
                            'largura': obj.width,
                            'altura': obj.height,
                            'propriedades': obj.properties # Dict com custom properties do Tiled
                        })

        else:
            self.grid = [[1 if (y == 0 or y == SALA_ALTURA_TILES-1 or x == 0 or x == SALA_LARGURA_TILES-1) else 0 
                          for x in range(SALA_LARGURA_TILES)] for y in range(SALA_ALTURA_TILES)]

        deve_ter_portal = (
            self.tipo in (TipoSala.INICIO, TipoSala.LOJA, TipoSala.TESOURO, TipoSala.SAIDA)
            or (self.tipo == TipoSala.COMBATE and random.random() < 0.35)
        )

        if deve_ter_portal:
            tx = SALA_LARGURA_TILES // 2 - 1
            ty = SALA_ALTURA_TILES - 2
            if ty < len(self.grid) and tx < len(self.grid[ty]):
                self.grid[ty][tx] = TILE_PORTAL
                self.tem_portal = True
                self.pos_portal = (tx, ty)

    def aplicar_conexoes(self):
        meio_x = SALA_LARGURA_TILES // 2

        if 'N' in self.conexoes:
            for x in range(meio_x - 2, meio_x + 2):
                self.grid[0][x] = 0
            # for y in range(1, SALA_ALTURA_TILES - 1):
            #     self.grid[y][meio_x] = -3 #escada

        if 'S' in self.conexoes:
            for x in range(meio_x - 2, meio_x + 2):
                self.grid[SALA_ALTURA_TILES - 1][x] = 0
            # for y in range(4, SALA_ALTURA_TILES):
            #     self.grid[y][meio_x] = -3 #escada

        if 'O' in self.conexoes:
            for y in range(SALA_ALTURA_TILES - 5, SALA_ALTURA_TILES - 1):
                self.grid[y][0] = 0

        if 'L' in self.conexoes:
            for y in range(SALA_ALTURA_TILES - 5, SALA_ALTURA_TILES - 1):
                self.grid[y][SALA_LARGURA_TILES - 1] = 0
                
                
class GeradorMapaDeadCells:
    def __init__(self, num_salas_principais=30, qtd_ramificacoes=18):
        self.num_salas_principais = num_salas_principais
        self.qtd_ramificacoes = qtd_ramificacoes
        self.salas = {}

    def gerar(self):
        while True:
            self.salas.clear()
            if self._tentar_gerar_layout() and self._validar_caminho_ate_saida():
                for sala in self.salas.values():
                    sala.aplicar_conexoes()
                return self.salas

    def _pode_posicionar(self, nx, ny, origem_x, origem_y):
        if (nx, ny) in self.salas:
            return False
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            viz = (nx + dx, ny + dy)
            if viz in self.salas and viz != (origem_x, origem_y):
                return False
        return True

    def _tentar_gerar_layout(self):
        direcoes = {'L': (1, 0, 'O'), 'O': (-1, 0, 'L'), 'S': (0, 1, 'N'), 'N': (0, -1, 'S')}
        self.salas[(0, 0)] = Sala(0, 0, TipoSala.INICIO)
        pilha_caminho = [(0, 0)]
        direcao_atual = 'L'
        passos_na_direcao = 0

        while len(pilha_caminho) < self.num_salas_principais:
            cx, cy = pilha_caminho[-1]
            if direcao_atual in ('N', 'S') and passos_na_direcao >= 2:
                direcao_atual = random.choice(['L', 'L', 'O'])
                passos_na_direcao = 0
            elif direcao_atual in ('L', 'O') and passos_na_direcao >= random.randint(3, 6):
                direcao_atual = random.choice(['S', 'S', 'N'])
                passos_na_direcao = 0

            ordem_tentativa = [direcao_atual] + [d for d in ['L', 'O', 'S', 'N'] if d != direcao_atual]
            avancou = False

            for d in ordem_tentativa:
                dx, dy, oposta = direcoes[d]
                nx, ny = cx + dx, cy + dy
                if self._pode_posicionar(nx, ny, cx, cy):
                    eh_ultima = (len(pilha_caminho) == self.num_salas_principais - 1)
                    tipo = TipoSala.SAIDA if eh_ultima else TipoSala.COMBATE
                    nova_sala = Sala(nx, ny, tipo)
                    self.salas[(cx, cy)].conexoes.add(d)
                    nova_sala.conexoes.add(oposta)
                    self.salas[(nx, ny)] = nova_sala
                    pilha_caminho.append((nx, ny))
                    if d == direcao_atual:
                        passos_na_direcao += 1
                    else:
                        direcao_atual = d
                        passos_na_direcao = 1
                    avancou = True
                    break

            if not avancou:
                if len(pilha_caminho) > 1:
                    pilha_caminho.pop()
                    passos_na_direcao = 0
                else:
                    return False

        for i in range(self.qtd_ramificacoes):
            recompensa_final = TipoSala.TESOURO if i % 3 != 0 else TipoSala.LOJA
            tamanho_ala = random.choices([1, 2, 3, 4], weights=[2, 4, 3, 2])[0]
            candidatos = [pos for pos, s in self.salas.items() if s.tipo in (TipoSala.COMBATE, TipoSala.INICIO) and len(s.conexoes) <= 2]
            if not candidatos:
                continue
            random.shuffle(candidatos)

            for cx, cy in candidatos:
                dirs_iniciais = ['L', 'O', 'S', 'N']
                random.shuffle(dirs_iniciais)
                dir_galho = None
                for d in dirs_iniciais:
                    dx, dy, _ = direcoes[d]
                    if self._pode_posicionar(cx + dx, cy + dy, cx, cy):
                        dir_galho = d
                        break
                if not dir_galho:
                    continue

                atual_x, atual_y = cx, cy
                criou_alguma = False
                for passo in range(tamanho_ala):
                    if passo == 1 and dir_galho in ('N', 'S'):
                        dir_galho = random.choice(['L', 'O'])
                    dx, dy, oposta = direcoes[dir_galho]
                    nx, ny = atual_x + dx, atual_y + dy
                    if self._pode_posicionar(nx, ny, atual_x, atual_y):
                        eh_ponta = (passo == tamanho_ala - 1)
                        tipo_nova = recompensa_final if eh_ponta else TipoSala.COMBATE
                        nova_sala = Sala(nx, ny, tipo_nova)
                        self.salas[(atual_x, atual_y)].conexoes.add(dir_galho)
                        nova_sala.conexoes.add(oposta)
                        self.salas[(nx, ny)] = nova_sala
                        atual_x, atual_y = nx, ny
                        criou_alguma = True
                    else:
                        if criou_alguma and (atual_x, atual_y) != (cx, cy):
                            self.salas[(atual_x, atual_y)].tipo = recompensa_final
                            self.salas[(atual_x, atual_y)].carregar_dados_sala()
                        break
                if criou_alguma:
                    break
        return True

    def _validar_caminho_ate_saida(self):
        direcoes_delta = {'L': (1, 0), 'O': (-1, 0), 'S': (0, 1), 'N': (0, -1)}
        visitados = {(0, 0)}
        fila = [(0, 0)]
        while fila:
            cx, cy = fila.pop(0)
            sala_atual = self.salas[(cx, cy)]
            if sala_atual.tipo == TipoSala.SAIDA:
                return True
            for d in sala_atual.conexoes:
                dx, dy = direcoes_delta[d]
                vizinho = (cx + dx, cy + dy)
                if vizinho in self.salas and vizinho not in visitados:
                    visitados.add(vizinho)
                    fila.append(vizinho)
        return False