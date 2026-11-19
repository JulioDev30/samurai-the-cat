import pytmx
import random
from config import SALA_LARGURA_TILES, SALA_ALTURA_TILES
from mapa import TipoSala, carregar_tmx_individual, CONFIG_FASES, fase as fase_global

class Sala:
    def __init__(self, gx, gy, tipo):
        self.gx = gx
        self.gy = gy
        self.tipo = tipo
        self.conexoes = set()
        self.offsets_conexoes = {}
        self.descoberta = (tipo == TipoSala.INICIO)
        self.tem_portal = False
        self.pos_portal = None 
        self.grid = []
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
                    for layer_idx, layer in enumerate(self.tmx_data.layers):
                        if not isinstance(layer, pytmx.TiledTileLayer):
                            continue
                        nome_camada = layer.name.lower() # type: ignore
                        if "camada de blocos 1" in nome_camada or "fundo" in nome_camada or "background" in nome_camada:
                            continue
                        
                        gid = self.tmx_data.get_tile_gid(x, y, layer_idx)
                        if gid and gid > 0:
                            tile_logico = 1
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
                            'x': obj.x,
                            'y': obj.y,
                            'largura': obj.width,
                            'altura': obj.height,
                            'propriedades': obj.properties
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
                tile_id = 7 if self.tipo == TipoSala.SAIDA else 6
                self.grid[ty][tx] = tile_id
                self.tem_portal = True
                self.pos_portal = (tx, ty)

    def aplicar_conexoes(self):
        """Abre passagens nas paredes da sala utilizando os valores de vãos da fase ativa."""
        from mapa import FASE_ATIVA # Import pontual caso precise de suporte direto
        
        if 'N' in self.conexoes:
            x_inicial, x_final = self.offsets_conexoes.get('N', FASE_ATIVA["vertical_x"])
            for x in range(max(0, x_inicial), min(SALA_LARGURA_TILES, x_final + 1)):
                for y in range(0, 3):
                    if y < len(self.grid) and x < len(self.grid[y]):
                        self.grid[y][x] = 0

        if 'S' in self.conexoes:
            x_inicial, x_final = self.offsets_conexoes.get('S', FASE_ATIVA["vertical_x"])
            for x in range(max(0, x_inicial), min(SALA_LARGURA_TILES, x_final + 1)):
                for y in range(SALA_ALTURA_TILES - 3, SALA_ALTURA_TILES):
                    if y < len(self.grid) and x < len(self.grid[y]):
                        self.grid[y][x] = 0

        if 'O' in self.conexoes:
            y_inicial, y_final = self.offsets_conexoes.get('O', FASE_ATIVA["lateral_y"])
            for y in range(max(0, y_inicial), min(SALA_ALTURA_TILES, y_final + 1)):
                for x in range(0, 3):
                    if y < len(self.grid) and x < len(self.grid[y]):
                        self.grid[y][x] = 0

        if 'L' in self.conexoes:
            y_inicial, y_final = self.offsets_conexoes.get('L', FASE_ATIVA["lateral_y"])
            for y in range(max(0, y_inicial), min(SALA_ALTURA_TILES, y_final + 1)):
                for x in range(SALA_LARGURA_TILES - 3, SALA_LARGURA_TILES):
                    if y < len(self.grid) and x < len(self.grid[y]):
                        self.grid[y][x] = 0
                
                
class GeradorMapaDeadCells:
    def __init__(self, fase_alvo=None):
        # Recebe a fase alvo ou assume a fase global atual
        self.fase_atual = fase_alvo if fase_alvo is not None else fase_global
        
        # Puxa a configuração exata correspondente à fase
        self.config_fase = CONFIG_FASES.get(self.fase_atual, CONFIG_FASES[1])
        
        config_salas = self.config_fase.get("salas_principais", 15)
        if isinstance(config_salas, tuple):
            self.num_salas_principais = random.randint(config_salas[0], config_salas[1])
        else:
            self.num_salas_principais = config_salas

        self.qtd_ramificacoes = self.config_fase.get("ramificacoes", 10)
        self.layout_estilo = self.config_fase.get("layout_estilo", "comum")
        self.salas = {}

    def _gerar_layout_fase_zero(self):
        self.salas.clear()

        sala_inicio = Sala(0, 0, TipoSala.INICIO)
        sala_saida = Sala(1, 0, TipoSala.SAIDA)

        sala_inicio.conexoes.add('L')
        sala_saida.conexoes.add('O')

        sala_inicio.offsets_conexoes['L'] = self.config_fase["lateral_y"]
        sala_saida.offsets_conexoes['O'] = self.config_fase["lateral_y"]

        self.salas[(0, 0)] = sala_inicio
        self.salas[(1, 0)] = sala_saida

        for sala in self.salas.values():
            sala.aplicar_conexoes()

        return self.salas

    def gerar(self):
        if self.layout_estilo == "inicio_saida":
            return self._gerar_layout_fase_zero()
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
        
        if self.layout_estilo == "escalonado":
            direcao_atual = 'L'
            passos_na_horizontal = 0
            meta_passos_horizontais = random.randint(8, 10) # Anda mais para a lateral antes de descer
        else:
            direcao_atual = 'L'
            passos_na_direcao = 0

        tentativas_totais = 0
        max_tentativas = 3000

        while len(pilha_caminho) < self.num_salas_principais and tentativas_totais < max_tentativas:
            tentativas_totais += 1
            cx, cy = pilha_caminho[-1]
            
            if self.layout_estilo == "escalonado":
                # Estrutura em cascata: avança horizontalmente, depois desce um poço vertical ('S')
                if direcao_atual == 'L' and passos_na_horizontal >= meta_passos_horizontais:
                    direcao_atual = 'S' # Força a descida do "andar"
                    passos_na_horizontal = 0
                    meta_passos_horizontais = random.randint(2, 4)
                elif direcao_atual == 'S':
                    # Após descer o poço, volta a correr para a direita (Leste)
                    direcao_atual = 'L'
                
                ordem_tentativa = [direcao_atual] + [d for d in ['L', 'S', 'O', 'N'] if d != direcao_atual]
            else:
                # Layout comum (Fases 2 e 3) com ramificações orgânicas livres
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
                    
                    if d in ('L', 'O'):
                        self.salas[(cx, cy)].offsets_conexoes[d] = self.config_fase["lateral_y"]
                        nova_sala.offsets_conexoes[oposta] = self.config_fase["lateral_y"]
                    else:
                        self.salas[(cx, cy)].offsets_conexoes[d] = self.config_fase["vertical_x"]
                        nova_sala.offsets_conexoes[oposta] = self.config_fase["vertical_x"]

                    self.salas[(nx, ny)] = nova_sala
                    pilha_caminho.append((nx, ny))

                    if self.layout_estilo == "escalonado":
                        if d == 'L':
                            passos_na_horizontal += 1
                    else:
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
                    if self.layout_estilo == "escalonado":
                        passos_na_horizontal = max(0, passos_na_horizontal - 1)
                else:
                    return False

        # Gera ramificações secundárias (apenas nas fases 2 e 3 que possuem 'qtd_ramificacoes' alta)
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
                        
                        if dir_galho in ('L', 'O'):
                            self.salas[(atual_x, atual_y)].offsets_conexoes[dir_galho] = self.config_fase["lateral_y"]
                            nova_sala.offsets_conexoes[oposta] = self.config_fase["lateral_y"]
                        else:
                            self.salas[(atual_x, atual_y)].offsets_conexoes[dir_galho] = self.config_fase["vertical_x"]
                            nova_sala.offsets_conexoes[oposta] = self.config_fase["vertical_x"]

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
        if self.layout_estilo == "escalonado":
            min_aceitavel = self.config_fase["salas_principais"][0] if isinstance(self.config_fase["salas_principais"], tuple) else self.num_salas_principais
            return len(pilha_caminho) >= min_aceitavel
        
        return len(pilha_caminho) >= self.num_salas_principais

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