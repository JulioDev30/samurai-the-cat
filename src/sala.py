import pytmx
import random
from collections import deque
import mapa
from config import (
    SALA_LARGURA_TILES,
    SALA_ALTURA_TILES,
    TILE_PORTAL,
    TILE_SAIDA,
)
from mapa import TipoSala, carregar_tmx_individual, carregar_tmx_candidatos, CONFIG_FASES


# ==========================================================
# SALA
# ==========================================================

class Sala:
    DIRECOES_VALIDAS = {'N', 'S', 'O', 'L'}

    def __init__(self, gx, gy, tipo, fase_alvo=None, tmx_data=None):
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

        self.direcoes_in = set()
        self.direcoes_out = set()

        self.carregar_dados_sala(tmx_data_fornecido=tmx_data)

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
            if 'out' in propriedades
            else cls.DIRECOES_VALIDAS.copy()
        )
        return direcoes_in, direcoes_out

    def _interpretar_direcoes(self, valor):
        return self.interpretar_direcoes_estatico(valor)

    def carregar_dados_sala(self, tmx_data_fornecido=None):
        self.grid = []
        self.objetos = []
        self.tem_portal = False
        self.pos_portal = None

        if tmx_data_fornecido is not None:
            self.tmx_data = tmx_data_fornecido
        else:
            try:
                self.tmx_data = carregar_tmx_individual(self.tipo, self.fase_alvo)
            except FileNotFoundError:
                self.tmx_data = None
            except Exception as erro:
                raise RuntimeError(
                    f"Erro ao carregar o mapa da sala {self.tipo}: {erro}"
                ) from erro

        if self.tmx_data is not None:
            self.direcoes_in, self.direcoes_out = self.extrair_in_out_tmx(self.tmx_data)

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
            self.direcoes_in = self.DIRECOES_VALIDAS.copy()
            self.direcoes_out = self.DIRECOES_VALIDAS.copy()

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
                self.grid[ty][tx] = TILE_SAIDA if self.tipo == TipoSala.SAIDA else TILE_PORTAL
                self.tem_portal = True
                self.pos_portal = (tx, ty)

    def aplicar_conexoes(self):
        """Abre passagens nas paredes da sala utilizando os valores de vãos da fase."""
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

    def _escolher_sala_compativel(self, gx, gy, tipo, sala_origem, direcao_saida):
        """Escolhe aleatoriamente entre as variantes TMX do tipo cuja entrada 'in' aceita a conexão."""
        if direcao_saida not in sala_origem.direcoes_out:
            return None

        oposta = self.DIRECOES[direcao_saida][2]
        candidatos = carregar_tmx_candidatos(tipo, self.fase_atual)

        # Caso não existam arquivos TMX para esse tipo/fase, cria sala com grid padrão
        if not candidatos:
            return Sala(gx, gy, tipo, fase_alvo=self.fase_atual, tmx_data=None)

        compativeis = []
        for _, tmx_data in candidatos:
            dir_in, _ = Sala.extrair_in_out_tmx(tmx_data)
            if oposta in dir_in:
                compativeis.append(tmx_data)

        if not compativeis:
            return None

        # Se houver 2 ou mais opções compatíveis, sorteia aleatoriamente entre elas
        tmx_escolhido = random.choice(compativeis)
        return Sala(gx, gy, tipo, fase_alvo=self.fase_atual, tmx_data=tmx_escolhido)

    def _gerar_layout_fase_zero(self):
        self.salas.clear()

        sala_inicio = Sala(0, 0, TipoSala.INICIO, fase_alvo=self.fase_atual)
        sala_saida = self._escolher_sala_compativel(1, 0, TipoSala.SAIDA, sala_inicio, 'L')
        if sala_saida is None:
            sala_saida = Sala(1, 0, TipoSala.SAIDA, fase_alvo=self.fase_atual)

        self._conectar(sala_inicio, sala_saida, 'L')

        self.salas[(0, 0)] = sala_inicio
        self.salas[(1, 0)] = sala_saida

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

        for _ in range(self.max_tentativas):
            self.salas.clear()

            if (
                self._tentar_gerar_layout()
                and self._validar_caminho_ate_saida()
            ):
                for tipo, gx, gy in self.salas_isoladas:
                    self.adicionar_sala_isolada(tipo, gx, gy)

                for sala in self.salas.values():
                    sala.aplicar_conexoes()

                return self.salas

        self.salas.clear()
        raise RuntimeError(
            f"Não foi possível gerar um mapa válido após {self.max_tentativas} tentativas."
        )

    def _pode_conectar(self, origem, destino, direcao):
        oposta = self.DIRECOES[direcao][2]
        return (
            direcao in origem.direcoes_out
            and oposta in destino.direcoes_in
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

        sala = Sala(gx, gy, tipo, fase_alvo=self.fase_atual)
        if sala.direcoes_in or sala.direcoes_out:
            raise ValueError(
                f"A sala isolada {tipo} precisa ter in e out vazios."
            )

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
        self.salas[(0, 0)] = Sala(0, 0, TipoSala.INICIO, fase_alvo=self.fase_atual)
        caminho = [(0, 0)]

        if not self.salas[(0, 0)].direcoes_out:
            return True

        if self.num_salas_principais == 1:
            return True

        pilha = [self._criar_estado((0, 0), 'L', 0)]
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
                self._remover_sala(posicao_removida)
                continue

            direcao = estado['direcoes'][estado['indice']]
            estado['indice'] += 1

            dx, dy, _ = self.DIRECOES[direcao]
            nx = cx + dx
            ny = cy + dy

            if not self._pode_posicionar(nx, ny, cx, cy):
                continue

            eh_ultima = (len(caminho) == self.num_salas_principais - 1)
            eh_combate_final = (
                self.num_salas_principais >= 3
                and len(caminho) == self.num_salas_principais - 2
            )

            if eh_ultima and self.tem_saida:
                tipo = TipoSala.SAIDA
            elif eh_combate_final:
                tipo = TipoSala.COMBATE_FINAL
            else:
                tipo = TipoSala.COMBATE

            nova_sala = self._escolher_sala_compativel(nx, ny, tipo, sala_atual, direcao)
            if nova_sala is None:
                continue

            self._conectar(sala_atual, nova_sala, direcao)
            self.salas[(nx, ny)] = nova_sala
            caminho.append((nx, ny))

            if eh_ultima:
                self._gerar_ramificacoes()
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

    def _gerar_ramificacoes(self):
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
                if sala.tipo in (TipoSala.COMBATE, TipoSala.INICIO)
                and len(sala.conexoes) <= 2
            ]

            if not candidatos:
                continue

            random.shuffle(candidatos)

            for cx, cy in candidatos:
                dirs_iniciais = ['L', 'O', 'S', 'N']
                random.shuffle(dirs_iniciais)

                dir_galho = None
                primeira_sala = None

                for direcao in dirs_iniciais:
                    dx, dy, _ = self.DIRECOES[direcao]
                    nx = cx + dx
                    ny = cy + dy

                    if not self._pode_posicionar(nx, ny, cx, cy):
                        continue

                    tipo = (
                        recompensa_final
                        if tamanho_ala == 1
                        else TipoSala.COMBATE
                    )

                    candidata = self._escolher_sala_compativel(
                        nx, ny, tipo, self.salas[(cx, cy)], direcao
                    )
                    if candidata is not None:
                        dir_galho = direcao
                        primeira_sala = candidata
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

                    dx, dy, _ = self.DIRECOES[direcao]
                    nx = atual_x + dx
                    ny = atual_y + dy

                    if not self._pode_posicionar(nx, ny, atual_x, atual_y):
                        falhou = True
                        break

                    eh_ponta = (passo == tamanho_ala - 1)
                    tipo_nova = (
                        recompensa_final
                        if eh_ponta
                        else TipoSala.COMBATE
                    )

                    sala_atual = self.salas[(atual_x, atual_y)]

                    if passo == 0:
                        nova_sala = primeira_sala
                    else:
                        nova_sala = self._escolher_sala_compativel(
                            nx, ny, tipo_nova, sala_atual, direcao
                        )

                    if nova_sala is None:
                        falhou = True
                        break

                    self._conectar(sala_atual, nova_sala, direcao)
                    self.salas[(nx, ny)] = nova_sala
                    coordenadas_criadas.append((nx, ny))

                    atual_x, atual_y = nx, ny

                if falhou:
                    self._remover_ramo(coordenadas_criadas)
                    continue

                if coordenadas_criadas:
                    break

    def _validar_caminho_ate_saida(self):
        if not self.tem_saida:
            return True

        inicio = self.salas.get((0, 0))
        if inicio is not None and not inicio.direcoes_out:
            return True

        if self.num_salas_principais == 1:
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

        return False