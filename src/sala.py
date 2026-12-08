import pytmx
import random
from collections import deque
import mapa
from config import (
    SALA_LARGURA_TILES,
    SALA_ALTURA_TILES,
    TILE_PORTAL,
    TILE_SAIDA,
    obter_tiles_especiais
)
from mapa import (
    TipoSala,
    carregar_tmx_individual,
    carregar_tmx_individual_com_caminho,
    encontrar_tmx_correspondente,
    CONFIG_FASES,
)


# ==========================================================
# SALA
# ==========================================================

class Sala:
    DIRECOES_VALIDAS = {'N', 'S', 'O', 'L'}

    def __init__(self, gx, gy, tipo, fase_alvo=None, tmx_data=None, carregar_tmx=True):
        self.gx = gx
        self.gy = gy
        self.tipo = tipo
        self.fase_alvo = fase_alvo if fase_alvo is not None else mapa.fase

        self.conexoes = set()
        self.offsets_conexoes = {}
        self.descoberta = (tipo == TipoSala.INICIO)

        self.tem_portal = False
        self.pos_portal = None

        self.grid = []
        self.tmx_data = tmx_data
        self.objetos = []

        self.arquivo_tmx = None
        self.tiles_especiais = obter_tiles_especiais(None)

        self.direcoes_in = set()
        self.direcoes_out = set()

        if carregar_tmx or tmx_data is not None:
            self.carregar_dados_sala(tmx_data_fornecido=tmx_data)
        else:
            self._gerar_grid_padrao()

    @classmethod
    def interpretar_direcoes_estatico(cls, valor):
        if valor is None:
            return set()

        if isinstance(valor, str):
            direcoes = valor.replace(',', ' ').split()
        else:
            direcoes = valor

        resultado = {
            str(d).strip().upper()
            for d in direcoes
            if str(d).strip()
        }

        invalidas = resultado - cls.DIRECOES_VALIDAS
        if invalidas:
            raise ValueError(f"Direções inválidas: {invalidas}")

        return resultado

    @classmethod
    def extrair_in_out_tmx(cls, tmx_data):
        if tmx_data is None:
            return cls.DIRECOES_VALIDAS.copy(), cls.DIRECOES_VALIDAS.copy()

        propriedades = tmx_data.properties or {}
        direcoes_in = (
            cls.interpretar_direcoes_estatico(propriedades.get('in'))
            if 'in' in propriedades
            else cls.DIRECOES_VALIDAS.copy()
        )
        direcoes_out = (
            cls.interpretar_direcoes_estatico(propriedades.get('out'))
            if propriedades.get('out')
            else set()
        )
        return direcoes_in, direcoes_out

    def _interpretar_direcoes(self, valor):
        return self.interpretar_direcoes_estatico(valor)

    def _gerar_grid_padrao(self):
        self.grid = [
            [
                1 if (
                    y == 0
                    or y == SALA_ALTURA_TILES - 1
                    or x == 0
                    or x == SALA_LARGURA_TILES - 1
                )
                else 0
                for x in range(SALA_LARGURA_TILES)
            ]
            for y in range(SALA_ALTURA_TILES)
        ]

    def _configurar_portal_se_necessario(self):
        deve_ter_portal = (
            self.tipo in (
                TipoSala.INICIO,
                TipoSala.LOJA,
                TipoSala.TESOURO,
                TipoSala.SAIDA
            )
            or (
                self.tipo in (TipoSala.COMBATE, TipoSala.COMBATE_FINAL)
                and random.random() < 0.35
            )
        )

        if deve_ter_portal:
            tx = SALA_LARGURA_TILES // 2 - 1
            ty = SALA_ALTURA_TILES - 2

            if ty < len(self.grid) and tx < len(self.grid[ty]):
                if self.tmx_data is None:
                    self.grid[ty][tx] = TILE_SAIDA if self.tipo == TipoSala.SAIDA else TILE_PORTAL
                self.tem_portal = True
                self.pos_portal = (tx, ty)

    def carregar_dados_sala(self, tmx_data_fornecido=None, arquivo_tmx=None):
        if arquivo_tmx is not None:
            self.arquivo_tmx = arquivo_tmx
        self.tiles_especiais = obter_tiles_especiais(arquivo_tmx)
        self.grid = []
        self.objetos = []
        self.tem_portal = False
        self.pos_portal = None

        if tmx_data_fornecido is not None:
            self.tmx_data = tmx_data_fornecido
        else:
            try:
                self.arquivo_tmx, self.tmx_data = carregar_tmx_individual_com_caminho(self.tipo, self.fase_alvo)
                self.tiles_especiais = obter_tiles_especiais(self.arquivo_tmx)
            except FileNotFoundError:
                self.tmx_data = None
            except Exception as erro:
                raise RuntimeError(
                    f"Erro ao carregar o mapa da sala {self.tipo}: {erro}"
                ) from erro

        if self.tmx_data is not None:
            tmx_in, tmx_out = self.extrair_in_out_tmx(self.tmx_data)
            if not self.direcoes_in:
                self.direcoes_in = tmx_in
            if not self.direcoes_out:
                self.direcoes_out = tmx_out

            for y in range(SALA_ALTURA_TILES):
                linha = []
                for x in range(SALA_LARGURA_TILES):
                    tile_logico = 0
                    for layer_idx in range(len(self.tmx_data.layers) - 1, -1, -1):
                        layer = self.tmx_data.layers[layer_idx]
                        if not isinstance(layer, pytmx.TiledTileLayer):
                            continue

                        nome_camada = (layer.name or "").lower()
                        if (
                            "camada de blocos 1" in nome_camada
                            or "fundo" in nome_camada
                            or "background" in nome_camada
                        ):
                            continue

                        gid = self.tmx_data.get_tile_gid(x, y, layer_idx)
                        if gid and gid > 0:
                            gid_original = self.tmx_data.tiledgidmap[gid]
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
                            'x': obj.x,
                            'y': obj.y,
                            'largura': obj.width,
                            'altura': obj.height,
                            'propriedades': obj.properties
                        })
        else:
            if not self.direcoes_in:
                self.direcoes_in = self.DIRECOES_VALIDAS.copy()
            if not self.direcoes_out:
                self.direcoes_out = self.DIRECOES_VALIDAS.copy()
            self._gerar_grid_padrao()

        if self.tipo == TipoSala.INICIO and self.fase_alvo == 3:
            self.direcoes_out = {'L', 'N'}

        self._configurar_portal_se_necessario()

    def aplicar_conexoes(self):
        """Abre passagens nas paredes da sala utilizando os valores de vãos da fase."""
        if self.tmx_data is not None:
            return
        if not self.grid or not self.grid[0] or not self.conexoes:
            return

        config_fase = CONFIG_FASES.get(self.fase_alvo, CONFIG_FASES[1])

        if 'N' in self.conexoes:
            x_inicial, x_final = self.offsets_conexoes.get('N', config_fase["vertical_x"])
            for x in range(max(0, x_inicial), min(SALA_LARGURA_TILES, x_final + 1)):
                for y in range(0, 3):
                    if y < len(self.grid) and x < len(self.grid[y]):
                        self.grid[y][x] = 0

        if 'S' in self.conexoes:
            x_inicial, x_final = self.offsets_conexoes.get('S', config_fase["vertical_x"])
            for x in range(max(0, x_inicial), min(SALA_LARGURA_TILES, x_final + 1)):
                for y in range(SALA_ALTURA_TILES - 3, SALA_ALTURA_TILES):
                    if y < len(self.grid) and x < len(self.grid[y]):
                        self.grid[y][x] = 0

        if 'O' in self.conexoes:
            y_inicial, y_final = self.offsets_conexoes.get('O', config_fase["lateral_y"])
            for y in range(max(0, y_inicial), min(SALA_ALTURA_TILES, y_final + 1)):
                for x in range(0, 3):
                    if y < len(self.grid) and x < len(self.grid[y]):
                        self.grid[y][x] = 0

        if 'L' in self.conexoes:
            y_inicial, y_final = self.offsets_conexoes.get('L', config_fase["lateral_y"])
            for y in range(max(0, y_inicial), min(SALA_ALTURA_TILES, y_final + 1)):
                for x in range(SALA_LARGURA_TILES - 3, SALA_LARGURA_TILES):
                    if y < len(self.grid) and x < len(self.grid[y]):
                        self.grid[y][x] = 0


# ==========================================================
# GERADOR DE MAPA
# ==========================================================

class GeradorMapaDeadCells:
    DIRECOES = {
        'L': (1, 0, 'O'),
        'O': (-1, 0, 'L'),
        'S': (0, 1, 'N'),
        'N': (0, -1, 'S')
    }

    def __init__(self, fase_alvo=None):
        self.fase_atual = fase_alvo if fase_alvo is not None else mapa.fase
        self.config_fase = CONFIG_FASES.get(self.fase_atual, CONFIG_FASES[1])

        config_salas = self.config_fase.get("salas_principais", 15)
        if isinstance(config_salas, tuple):
            self.num_salas_principais = random.randint(config_salas[0], config_salas[1])
        else:
            self.num_salas_principais = config_salas

        self.qtd_ramificacoes = self.config_fase.get("ramificacoes", 10)
        self.layout_estilo = self.config_fase.get("layout_estilo", "comum")
        self.max_tentativas = 100
        self.tem_saida = True
        self.salas_isoladas = []
        self.salas = {}

        self._diagnostico_falhas = []
        self._ultimo_motivo = ""

    def _saidas_inicio_padrao(self):
        if self.fase_atual == 3:
            return {'L', 'N'}
        return {'L'}

    def _garantir_conexoes_inicio_fase_tres(self, entradas_mapa):
        """
        Na fase 3, garante que a sala INICIO em (0, 0) tenha conexão efetiva
        tanto para 'L' quanto para 'N'.
        """
        if self.fase_atual != 3:
            return True

        sala_inicio = self.salas.get((0, 0))
        if sala_inicio is None:
            return False

        for direcao in ('L', 'N'):
            if direcao in sala_inicio.conexoes:
                continue

            dx, dy, oposta = self.DIRECOES[direcao]
            nx, ny = dx, dy

            if not self._pode_posicionar(nx, ny, 0, 0):
                self._ultimo_motivo = (
                    f"Não foi possível posicionar sala conectada à saída '{direcao}' "
                    f"do INICIO na Fase 3."
                )
                return False

            nova_sala = Sala(nx, ny, TipoSala.COMBATE, fase_alvo=self.fase_atual, carregar_tmx=False)
            self._conectar(sala_inicio, nova_sala, direcao)
            self.salas[(nx, ny)] = nova_sala
            entradas_mapa[(nx, ny)] = oposta

        return True

    def _atribuir_in_out_das_conexoes(self, entrada_por_pos=None):
        """
        Define direcoes_in e direcoes_out de cada sala a partir do mapa gerado.
        - Sala INICIO tem out: {'L', 'N'} na fase 3 e {'L'} nas demais.
        - Sala SAIDA tem sempre in: {'O'}.
        """
        entrada_por_pos = entrada_por_pos or {}
        for pos, sala in self.salas.items():
            dir_entrada = entrada_por_pos.get(pos)
            if dir_entrada is not None:
                sala.direcoes_in = {dir_entrada}
                sala.direcoes_out = set(sala.conexoes) - {dir_entrada}
            else:
                sala.direcoes_in = set()
                sala.direcoes_out = set(sala.conexoes)

            if sala.tipo == TipoSala.INICIO:
                saidas_inicio = self._saidas_inicio_padrao()
                sala.direcoes_out = set(saidas_inicio)
                sala.conexoes.update(saidas_inicio)
            elif sala.tipo == TipoSala.SAIDA:
                sala.direcoes_in = {'O'}
                sala.conexoes.add('O')

    def _resolver_tmxs_do_mapa(self):
        """Após gerar o mapa e definir tipo/in/out, encontra e carrega os TMX correspondentes."""
        for pos, sala in self.salas.items():
            candidato = encontrar_tmx_correspondente(
                tipo_sala=sala.tipo,
                direcoes_in=sala.direcoes_in,
                direcoes_out=sala.direcoes_out,
                extrair_in_out_fn=Sala.extrair_in_out_tmx,
                fase_alvo=self.fase_atual,
            )
            if candidato is not None:
                arquivo_tmx, tmx_escolhido = candidato
                sala.carregar_dados_sala(tmx_data_fornecido=tmx_escolhido, arquivo_tmx=arquivo_tmx)
            else:
                sala._gerar_grid_padrao()
                sala._configurar_portal_se_necessario()

    def _gerar_layout_fase_zero(self):
        self.salas.clear()

        sala_inicio = Sala(0, 0, TipoSala.INICIO, fase_alvo=self.fase_atual, carregar_tmx=False)
        sala_saida = Sala(1, 0, TipoSala.SAIDA, fase_alvo=self.fase_atual, carregar_tmx=False)

        self._conectar(sala_inicio, sala_saida, 'L')

        self.salas[(0, 0)] = sala_inicio
        self.salas[(1, 0)] = sala_saida

        self._atribuir_in_out_das_conexoes({(1, 0): 'O'})
        self._resolver_tmxs_do_mapa()

        for sala in self.salas.values():
            sala.aplicar_conexoes()

        return self.salas

    def _gerar_layout_fase_quatro(self):
            self.salas.clear()
    
            sequencia = [
                (0, 0, TipoSala.INICIO),
                (1, 0, TipoSala.LOJA),
                (2, 0, TipoSala.COMBATE),
                (3, 0, TipoSala.SAIDA),
            ]
    
            for gx, gy, tipo in sequencia:
                self.salas[(gx, gy)] = Sala(
                    gx, gy, tipo, fase_alvo=self.fase_atual, carregar_tmx=False
                )
    
            for i in range(len(sequencia) - 1):
                origem = self.salas[(i, 0)]
                destino = self.salas[(i + 1, 0)]
                self._conectar(origem, destino, 'L')
    
            self._atribuir_in_out_das_conexoes({
                (1, 0): 'O',
                (2, 0): 'O',
                (3, 0): 'O',
            })
            self._resolver_tmxs_do_mapa()
    
            for sala in self.salas.values():
                sala.aplicar_conexoes()
    
            return self.salas

    def gerar(self):
        config_salas = self.config_fase.get("salas_principais", 15)
        if isinstance(config_salas, tuple):
            self.num_salas_principais = random.randint(config_salas[0], config_salas[1])
        else:
            self.num_salas_principais = config_salas

        if self.layout_estilo == "inicio_saida":
            return self._gerar_layout_fase_zero()

        if self.layout_estilo == "linha_reta_4":
            return self._gerar_layout_fase_quatro()

        self._diagnostico_falhas.clear()

        for _ in range(self.max_tentativas):
            self.salas.clear()
            self._ultimo_motivo = "Layout principal atingiu limite de iterações ou ficou sem espaço."

            if self._tentar_gerar_layout() and self._validar_caminho_ate_saida():
                for tipo, gx, gy in self.salas_isoladas:
                    self.adicionar_sala_isolada(tipo, gx, gy)

                self._resolver_tmxs_do_mapa()

                for sala in self.salas.values():
                    sala.aplicar_conexoes()

                return self.salas

            self._diagnostico_falhas.append(self._ultimo_motivo)

        self.salas.clear()
        raise RuntimeError(
            f"Não foi possível gerar um mapa válido para a Fase {self.fase_atual} "
            f"após {self.max_tentativas} tentativas."
        )

    def _conectar(self, origem, destino, direcao):
        oposta = self.DIRECOES[direcao][2]
        origem.conexoes.add(direcao)
        destino.conexoes.add(oposta)

        if direcao in ('L', 'O'):
            origem.offsets_conexoes[direcao] = self.config_fase["lateral_y"]
            destino.offsets_conexoes[oposta] = self.config_fase["lateral_y"]
        else:
            origem.offsets_conexoes[direcao] = self.config_fase["vertical_x"]
            destino.offsets_conexoes[oposta] = self.config_fase["vertical_x"]

    def _remover_sala(self, posicao):
        if posicao not in self.salas:
            return

        sala = self.salas[posicao]
        x, y = posicao

        for direcao in list(sala.conexoes):
            dx, dy, oposta = self.DIRECOES[direcao]
            vizinho_pos = (x + dx, y + dy)

            if vizinho_pos in self.salas:
                vizinho = self.salas[vizinho_pos]
                vizinho.conexoes.discard(oposta)
                vizinho.offsets_conexoes.pop(oposta, None)

        del self.salas[posicao]

    def _remover_ramo(self, coordenadas):
        for posicao in reversed(coordenadas):
            self._remover_sala(posicao)

    def _pode_posicionar(self, nx, ny, origem_x, origem_y):
        if (nx, ny) in self.salas:
            return False

        for dx, dy, _ in self.DIRECOES.values():
            vizinho = (nx + dx, ny + dy)
            if vizinho in self.salas and vizinho != (origem_x, origem_y):
                return False

        return True

    def adicionar_sala_isolada(self, tipo, gx, gy):
        if not self._pode_posicionar(gx, gy, None, None):
            raise ValueError(
                f"Posição {(gx, gy)} ocupada ou adjacente a outra sala."
            )

        sala = Sala(gx, gy, tipo, fase_alvo=self.fase_atual, carregar_tmx=False)
        self.salas[(gx, gy)] = sala
        return sala

    def _criar_estado(self, posicao, direcao_atual, passos):
        if direcao_atual in ('N', 'S') and passos >= 2:
            direcao_atual = random.choice(['L', 'L', 'O'])
            passos = 0
        elif direcao_atual in ('L', 'O') and passos >= random.randint(3, 6):
            direcao_atual = random.choice(['S', 'S', 'N'])
            passos = 0

        ordem = [direcao_atual] + [
            d for d in ['L', 'O', 'S', 'N']
            if d != direcao_atual
        ]

        return {
            'posicao': posicao,
            'direcao': direcao_atual,
            'passos': passos,
            'direcoes': ordem,
            'indice': 0
        }

    def _tentar_gerar_layout(self):
        self.salas[(0, 0)] = Sala(0, 0, TipoSala.INICIO, fase_alvo=self.fase_atual, carregar_tmx=False)
        caminho = [(0, 0)]
        entradas_mapa = {}

        if self.num_salas_principais == 1:
            if not self._garantir_conexoes_inicio_fase_tres(entradas_mapa):
                return False
            self._atribuir_in_out_das_conexoes(entradas_mapa)
            return True

        saidas_inicio = list(self._saidas_inicio_padrao())
        random.shuffle(saidas_inicio)
        dir_inicial = saidas_inicio[0]

        pilha = [{
            'posicao': (0, 0),
            'direcao': dir_inicial,
            'passos': 0,
            'direcoes': saidas_inicio,
            'indice': 0
        }]
        iteracoes = 0
        max_iteracoes = 3000

        while pilha and iteracoes < max_iteracoes:
            iteracoes += 1
            estado = pilha[-1]
            cx, cy = estado['posicao']
            sala_atual = self.salas[(cx, cy)]

            if estado['indice'] >= len(estado['direcoes']):
                if len(pilha) == 1:
                    return False

                pilha.pop()
                posicao_removida = caminho.pop()
                entradas_mapa.pop(posicao_removida, None)
                self._remover_sala(posicao_removida)
                continue

            direcao = estado['direcoes'][estado['indice']]
            estado['indice'] += 1

            dx, dy, oposta = self.DIRECOES[direcao]
            nx = cx + dx
            ny = cy + dy

            if not self._pode_posicionar(nx, ny, cx, cy):
                continue

            eh_ultima = (len(caminho) == self.num_salas_principais - 1)
            eh_combate_final = (
                self.num_salas_principais >= 3
                and len(caminho) == self.num_salas_principais - 2
            )

            # Garante que a sala SAIDA receba entrada sempre por 'O' (logo, vinda de 'L')
            if eh_ultima and self.tem_saida and oposta != 'O':
                continue

            if eh_ultima and self.tem_saida:
                tipo = TipoSala.SAIDA
            elif eh_combate_final:
                tipo = TipoSala.COMBATE_FINAL
            else:
                tipo = TipoSala.COMBATE

            nova_sala = Sala(nx, ny, tipo, fase_alvo=self.fase_atual, carregar_tmx=False)
            self._conectar(sala_atual, nova_sala, direcao)
            self.salas[(nx, ny)] = nova_sala
            entradas_mapa[(nx, ny)] = oposta
            caminho.append((nx, ny))

            if eh_ultima:
                if not self._garantir_conexoes_inicio_fase_tres(entradas_mapa):
                    return False
                self._atribuir_in_out_das_conexoes(entradas_mapa)
                self._gerar_ramificacoes(entradas_mapa)
                self._atribuir_in_out_das_conexoes(entradas_mapa)
                return True

            novos_passos = (
                estado['passos'] + 1
                if direcao == estado['direcao']
                else 1
            )

            pilha.append(
                self._criar_estado((nx, ny), direcao, novos_passos)
            )

        return False

    def _gerar_ramificacoes(self, entradas_mapa):
        for i in range(self.qtd_ramificacoes):
            recompensa_final = (
                TipoSala.TESOURO
                if i % 3 != 0
                else TipoSala.LOJA
            )

            tamanho_ala = random.choices(
                [1, 2, 3, 4],
                weights=[2, 4, 3, 2]
            )[0]

            candidatos = [
                posicao
                for posicao, sala in self.salas.items()
                if sala.tipo == TipoSala.COMBATE
                and len(sala.conexoes) <= 2
            ]

            if not candidatos:
                continue

            random.shuffle(candidatos)

            for cx, cy in candidatos:
                dirs_iniciais = ['L', 'O', 'S', 'N']
                random.shuffle(dirs_iniciais)

                dir_galho = None
                for d in dirs_iniciais:
                    dx, dy, _ = self.DIRECOES[d]
                    if self._pode_posicionar(cx + dx, cy + dy, cx, cy):
                        dir_galho = d
                        break

                if dir_galho is None:
                    continue

                atual_x, atual_y = cx, cy
                direcao = dir_galho
                coordenadas_criadas = []
                falhou = False

                for passo in range(tamanho_ala):
                    if passo == 1 and direcao in ('N', 'S'):
                        direcao = random.choice(['L', 'O'])

                    dx, dy, oposta = self.DIRECOES[direcao]
                    nx = atual_x + dx
                    ny = atual_y + dy

                    if not self._pode_posicionar(nx, ny, atual_x, atual_y):
                        falhou = True
                        break

                    eh_ponta = (passo == tamanho_ala - 1)
                    tipo_nova = recompensa_final if eh_ponta else TipoSala.COMBATE

                    sala_atual = self.salas[(atual_x, atual_y)]
                    nova_sala = Sala(nx, ny, tipo_nova, fase_alvo=self.fase_atual, carregar_tmx=False)

                    self._conectar(sala_atual, nova_sala, direcao)
                    self.salas[(nx, ny)] = nova_sala
                    entradas_mapa[(nx, ny)] = oposta
                    coordenadas_criadas.append((nx, ny))

                    atual_x, atual_y = nx, ny

                if falhou:
                    for coord in reversed(coordenadas_criadas):
                        entradas_mapa.pop(coord, None)
                    self._remover_ramo(coordenadas_criadas)
                    continue

                if coordenadas_criadas:
                    break

    def _validar_caminho_ate_saida(self):
        if not self.tem_saida:
            return True

        inicio = self.salas.get((0, 0))
        if inicio is not None and self.num_salas_principais == 1:
            return True

        visitados = {(0, 0)}
        fila = deque([(0, 0)])

        while fila:
            cx, cy = fila.popleft()
            sala_atual = self.salas[(cx, cy)]

            if sala_atual.tipo == TipoSala.SAIDA:
                return True

            for direcao in sala_atual.conexoes:
                dx, dy, _ = self.DIRECOES[direcao]
                vizinho = (cx + dx, cy + dy)

                if vizinho in self.salas and vizinho not in visitados:
                    visitados.add(vizinho)
                    fila.append(vizinho)

        self._ultimo_motivo = "Caminho gerado não alcançou nenhuma sala do tipo SAIDA."
        return False