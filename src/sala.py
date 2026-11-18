
import pytmx
import random

from collections import deque

from config import (
    SALA_LARGURA_TILES,
    SALA_ALTURA_TILES,
    TILE_CONEXAO,
    TILE_PORTAL,
    TILE_VAZIO
)

from mapa import TipoSala, carregar_tmx_individual


# ==========================================================
# SALA
# ==========================================================

class Sala:
    DIRECOES_VALIDAS = {'N', 'S', 'O', 'L'}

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
        self.objetos = []

        # Inicializa as direções antes de carregar o TMX.
        self.direcoes_in = set()
        self.direcoes_out = set()

        self.carregar_dados_sala()

    # --------------------------------------------------
    # DIREÇÕES
    # --------------------------------------------------

    def _interpretar_direcoes(self, valor):
        # Ausente ou vazio significa NENHUMA conexão permitida.
        if valor is None:
            return set()

        # Aceita strings como "N,S", "N S" ou "N,S,L".
        if isinstance(valor, str):
            direcoes = valor.replace(',', ' ').split()
        else:
            direcoes = valor

        resultado = {
            str(d).strip().upper()
            for d in direcoes
            if str(d).strip()
        }

        # Identifica direções inválidas.
        invalidas = resultado - self.DIRECOES_VALIDAS

        if invalidas:
            raise ValueError(
                f"Direções inválidas na sala {self.tipo}: {invalidas}"
            )

        return resultado

    # --------------------------------------------------
    # CARREGAMENTO DO TMX
    # --------------------------------------------------

    def carregar_dados_sala(self):
        self.grid = []
        self.objetos = []

        self.tem_portal = False
        self.pos_portal = None

        try:
            self.tmx_data = carregar_tmx_individual(self.tipo)

        except FileNotFoundError:
            # A ausência do mapa é permitida.
            self.tmx_data = None

        except Exception as erro:
            # Outros erros não devem ser ignorados.
            raise RuntimeError(
                f"Erro ao carregar o mapa da sala {self.tipo}: {erro}"
            ) from erro

        if self.tmx_data is not None:

            propriedades = self.tmx_data.properties

            # Lê as propriedades customizadas do Tiled.
            self.direcoes_in = self._interpretar_direcoes(
                propriedades.get('in')
            )

            self.direcoes_out = self._interpretar_direcoes(
                propriedades.get('out')
            )

            # Monta a matriz lógica da sala.
            for y in range(SALA_ALTURA_TILES):
                linha = []

                for x in range(SALA_LARGURA_TILES):
                    tile_logico = 0

                    # Percorre as camadas de cima para baixo.
                    for layer_idx in range(
                        len(self.tmx_data.layers) - 1,
                        -1,
                        -1
                    ):
                        layer = self.tmx_data.layers[layer_idx]

                        if not isinstance(layer, pytmx.TiledTileLayer):
                            continue

                        nome_camada = (layer.name or "").lower()

                        # Ignora camadas de fundo e estéticas.
                        if (
                            "camada de blocos 1" in nome_camada
                            or "fundo" in nome_camada
                            or "background" in nome_camada
                        ):
                            continue

                        gid = self.tmx_data.get_tile_gid(
                            x, y, layer_idx
                        )

                        if gid and gid > 0:
                            gid_original = self.tmx_data.tiledgidmap[gid]
                            tile_logico = gid_original
                            break

                    linha.append(tile_logico)

                self.grid.append(linha)

            # Carrega os objetos presentes no mapa.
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
            # Sem TMX, a sala não inventa entradas nem saídas.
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

        # Portais são objetos internos da sala; não são conexões
        # do mapa e não alteram as propriedades in/out.
        # Define quais salas podem possuir portais.
        deve_ter_portal = (
            self.tipo in (
                TipoSala.INICIO,
                TipoSala.LOJA,
                TipoSala.TESOURO,
                TipoSala.SAIDA
            )
            or (
                self.tipo == TipoSala.COMBATE
                and random.random() < 0.35
            )
        )

        if deve_ter_portal:
            tx = SALA_LARGURA_TILES // 2 - 1
            ty = SALA_ALTURA_TILES - 2

            if ty < len(self.grid) and tx < len(self.grid[ty]):
                self.grid[ty][tx] = TILE_PORTAL

                self.tem_portal = True
                self.pos_portal = (tx, ty)

    # --------------------------------------------------
    # APLICAÇÃO DAS CONEXÕES
    # --------------------------------------------------

    def aplicar_conexoes(self):
        meio_x = SALA_LARGURA_TILES // 2
        
        if not self.grid or not self.grid[0]:
            return  # Evita erro se a grid estiver vazia
        
        #se nao tiver conexoes, nao faz nada
        if not self.conexoes:
            return

        if 'N' in self.conexoes:
            for x in range(meio_x - 2, meio_x + 2):
                self.grid[0][x] = 0

        if 'S' in self.conexoes:
            for x in range(meio_x - 2, meio_x + 2):
                self.grid[SALA_ALTURA_TILES - 1][x] = 0

        if 'O' in self.conexoes:
            for y in range(SALA_ALTURA_TILES - 5, SALA_ALTURA_TILES - 1):
                self.grid[y][0] = 0

        if 'L' in self.conexoes:
            for y in range(SALA_ALTURA_TILES - 5, SALA_ALTURA_TILES - 1):
                self.grid[y][SALA_LARGURA_TILES - 1] = 0


# ==========================================================
# GERADOR DE MAPA
# ==========================================================

class GeradorMapaDeadCells:

    # Direção: deslocamento X, deslocamento Y, direção oposta.
    DIRECOES = {
        'L': (1, 0, 'O'),
        'O': (-1, 0, 'L'),
        'S': (0, 1, 'N'),
        'N': (0, -1, 'S')
    }

    def __init__(
        self,
        num_salas_principais=30,
        qtd_ramificacoes=18,
        max_tentativas=1000,
        tem_saida=True,
        salas_isoladas=None
    ):
        self.num_salas_principais = num_salas_principais
        self.qtd_ramificacoes = qtd_ramificacoes
        self.max_tentativas = max_tentativas
        self.tem_saida = tem_saida
        # Opcional: lista de tuplas (tipo, gx, gy) para salas especiais.
        self.salas_isoladas = list(salas_isoladas or [])

        self.salas = {}

        if num_salas_principais < 1:
            raise ValueError(
                "O mapa precisa ter pelo menos uma sala."
            )

        if max_tentativas < 1:
            raise ValueError(
                "O número de tentativas precisa ser positivo."
            )

    # --------------------------------------------------
    # GERAÇÃO
    # --------------------------------------------------

    def gerar(self):

        for _ in range(self.max_tentativas):
            self.salas.clear()

            # Gera o caminho principal e valida a saída.
            if (
                self._tentar_gerar_layout()
                and self._validar_caminho_ate_saida()
            ):

                # Adiciona salas que não possuem entrada nem saída.
                # Elas não fazem parte do caminho até a saída.
                for tipo, gx, gy in self.salas_isoladas:
                    self.adicionar_sala_isolada(tipo, gx, gy)

                # Aplica as passagens depois de finalizar o mapa.
                for sala in self.salas.values():
                    sala.aplicar_conexoes()

                return self.salas

        # Não deixa um mapa incompleto disponível após falhar.
        self.salas.clear()

        raise RuntimeError(
            f"Não foi possível gerar um mapa válido após "
            f"{self.max_tentativas} tentativas."
        )

    # --------------------------------------------------
    # CONEXÕES
    # --------------------------------------------------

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

    def _desconectar(self, origem, destino, direcao):
        oposta = self.DIRECOES[direcao][2]

        origem.conexoes.discard(direcao)
        destino.conexoes.discard(oposta)

    # --------------------------------------------------
    # REMOÇÃO DE SALAS
    # --------------------------------------------------

    def _remover_sala(self, posicao):

        if posicao not in self.salas:
            return

        sala = self.salas[posicao]
        x, y = posicao

        # Desfaz todas as conexões da sala removida.
        for direcao in list(sala.conexoes):
            dx, dy, oposta = self.DIRECOES[direcao]

            vizinho_pos = (x + dx, y + dy)

            if vizinho_pos in self.salas:
                vizinho = self.salas[vizinho_pos]
                vizinho.conexoes.discard(oposta)

        del self.salas[posicao]

    def _remover_ramo(self, coordenadas):

        for posicao in reversed(coordenadas):
            self._remover_sala(posicao)

    # --------------------------------------------------
    # POSICIONAMENTO
    # --------------------------------------------------

    def _pode_posicionar(self, nx, ny, origem_x, origem_y):

        # Não permite ocupar uma posição existente.
        if (nx, ny) in self.salas:
            return False

        # Não permite encostar em outras salas,
        # exceto na origem da conexão.
        for dx, dy, _ in self.DIRECOES.values():
            vizinho = (nx + dx, ny + dy)

            if vizinho in self.salas:
                if vizinho != (origem_x, origem_y):
                    return False

        return True

    # --------------------------------------------------
    # SALAS TOTALMENTE ISOLADAS
    # --------------------------------------------------

    def adicionar_sala_isolada(self, tipo, gx, gy):
        """Coloca uma sala especial, sem conexões, em coordenadas livres.

        A posição não pode estar ocupada nem encostar em outra sala.
        A sala deve ter ambos os conjuntos in e out vazios no TMX.
        """
        if not self._pode_posicionar(gx, gy, None, None):
            raise ValueError(
                f"Posição {(gx, gy)} ocupada ou adjacente a outra sala."
            )

        sala = Sala(gx, gy, tipo)
        if sala.direcoes_in or sala.direcoes_out:
            raise ValueError(
                f"A sala isolada {tipo} precisa ter in e out vazios."
            )

        self.salas[(gx, gy)] = sala
        return sala

    # --------------------------------------------------
    # ESTADO DO BACKTRACKING
    # --------------------------------------------------

    def _criar_estado(self, posicao, direcao_atual, passos):

        # Evita corredores verticais muito longos.
        if direcao_atual in ('N', 'S') and passos >= 2:
            direcao_atual = random.choice(['L', 'L', 'O'])
            passos = 0

        # Evita corredores horizontais muito longos.
        elif (
            direcao_atual in ('L', 'O')
            and passos >= random.randint(3, 6)
        ):
            direcao_atual = random.choice(['S', 'S', 'N'])
            passos = 0

        # Prioriza a direção atual, mas mantém alternativas.
        # A verificação de in/out ocorre antes de cada conexão.
        ordem = (
            [direcao_atual]
            + [
                d for d in ['L', 'O', 'S', 'N']
                if d != direcao_atual
            ]
        )

        return {
            'posicao': posicao,
            'direcao': direcao_atual,
            'passos': passos,
            'direcoes': ordem,
            'indice': 0
        }

    # --------------------------------------------------
    # CAMINHO PRINCIPAL
    # --------------------------------------------------

    def _tentar_gerar_layout(self):

        # Cria a sala inicial, mesmo que ela não tenha nenhuma saída.
        self.salas[(0, 0)] = Sala(
            0, 0, TipoSala.INICIO
        )

        caminho = [(0, 0)]

        # Sem saídas na sala inicial, ela é todo o caminho principal.
        # Não criamos conexões artificiais nem tentamos gerar mais salas.
        if not self.salas[(0, 0)].direcoes_out:
            return True

        # Um caminho de uma única sala também termina aqui.
        if self.num_salas_principais == 1:
            return True

        # Cada estado guarda as direções já tentadas
        # e a posição atual do caminho.
        pilha = [
            self._criar_estado(
                (0, 0),
                'L',
                0
            )
        ]

        while pilha:

            estado = pilha[-1]

            cx, cy = estado['posicao']
            sala_atual = self.salas[(cx, cy)]

            # Todas as direções dessa sala foram tentadas.
            if estado['indice'] >= len(estado['direcoes']):

                # Não há mais como retroceder.
                if len(pilha) == 1:
                    return False

                # Remove o estado atual.
                pilha.pop()

                # Remove a posição correspondente do caminho.
                posicao_removida = caminho.pop()

                # Remove a sala e desfaz sua conexão com o pai.
                self._remover_sala(posicao_removida)

                # O estado anterior continua com seu índice
                # atualizado, portanto tentará outra direção.
                continue

            # Pega a próxima direção ainda não testada.
            direcao = estado['direcoes'][estado['indice']]
            estado['indice'] += 1

            dx, dy, _ = self.DIRECOES[direcao]

            nx = cx + dx
            ny = cy + dy

            # Verifica se a posição está disponível.
            if not self._pode_posicionar(nx, ny, cx, cy):
                continue

            # A última sala será a saída.
            eh_ultima = (len(caminho) == self.num_salas_principais - 1)

            tipo = (
                TipoSala.SAIDA
                if eh_ultima and self.tem_saida
                else TipoSala.COMBATE
            )

            nova_sala = Sala(nx, ny, tipo)

            # Verifica as propriedades in e out.
            if not self._pode_conectar(
                sala_atual,
                nova_sala,
                direcao
            ):
                continue

            # Cria a conexão.
            self._conectar(
                sala_atual,
                nova_sala,
                direcao
            )

            # Registra a nova sala.
            self.salas[(nx, ny)] = nova_sala
            caminho.append((nx, ny))

            # Se chegou à quantidade desejada, o caminho acabou.
            # As salas terminais (out vazio) só aparecem aqui
            # se forem a última sala do caminho principal.
            if eh_ultima:
                self._gerar_ramificacoes()
                return True

            # Atualiza a direção e o comprimento do corredor.
            if direcao == estado['direcao']:
                novos_passos = estado['passos'] + 1
            else:
                novos_passos = 1

            # Cria um novo estado para a sala recém-adicionada.
            novo_estado = self._criar_estado(
                (nx, ny),
                direcao,
                novos_passos
            )

            pilha.append(novo_estado)

        return False

    # --------------------------------------------------
    # RAMIFICAÇÕES
    # --------------------------------------------------

    def _gerar_ramificacoes(self):

        for i in range(self.qtd_ramificacoes):

            # Alterna entre tesouros e lojas.
            recompensa_final = (
                TipoSala.TESOURO
                if i % 3 != 0
                else TipoSala.LOJA
            )

            # Define o tamanho do ramo.
            tamanho_ala = random.choices(
                [1, 2, 3, 4],
                weights=[2, 4, 3, 2]
            )[0]

            # Seleciona salas que podem receber ramificações.
            candidatos = [
                posicao
                for posicao, sala in self.salas.items()
                if sala.tipo in (
                    TipoSala.COMBATE,
                    TipoSala.INICIO
                )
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

                # Procura uma direção inicial válida.
                for direcao in dirs_iniciais:

                    dx, dy, _ = self.DIRECOES[direcao]

                    nx = cx + dx
                    ny = cy + dy

                    if not self._pode_posicionar(
                        nx, ny, cx, cy
                    ):
                        continue

                    tipo = (
                        recompensa_final
                        if tamanho_ala == 1
                        else TipoSala.COMBATE
                    )

                    candidata = Sala(nx, ny, tipo)

                    if self._pode_conectar(
                        self.salas[(cx, cy)],
                        candidata,
                        direcao
                    ):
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

                    # Se o ramo começou na vertical,
                    # tenta mudar para uma direção horizontal.
                    if passo == 1 and direcao in ('N', 'S'):
                        direcao = random.choice(['L', 'O'])

                    dx, dy, _ = self.DIRECOES[direcao]

                    nx = atual_x + dx
                    ny = atual_y + dy

                    if not self._pode_posicionar(
                        nx, ny, atual_x, atual_y
                    ):
                        falhou = True
                        break

                    # A última sala será a recompensa.
                    eh_ponta = passo == tamanho_ala - 1

                    tipo_nova = (
                        recompensa_final
                        if eh_ponta
                        else TipoSala.COMBATE
                    )

                    # Reutiliza a sala que já foi testada
                    # durante a escolha da primeira direção.
                    if passo == 0:
                        nova_sala = primeira_sala
                    else:
                        nova_sala = Sala(nx, ny, tipo_nova)

                    sala_atual = self.salas[(atual_x, atual_y)]

                    if not self._pode_conectar(
                        sala_atual,
                        nova_sala,
                        direcao
                    ):
                        falhou = True
                        break

                    # Estabelece a conexão.
                    self._conectar(
                        sala_atual,
                        nova_sala,
                        direcao
                    )

                    self.salas[(nx, ny)] = nova_sala
                    coordenadas_criadas.append((nx, ny))

                    atual_x, atual_y = nx, ny

                # Se qualquer etapa falhar, remove o ramo inteiro.
                if falhou:
                    self._remover_ramo(coordenadas_criadas)
                    continue

                # Ramo concluído.
                if coordenadas_criadas:
                    break

    # --------------------------------------------------
    # VALIDAÇÃO
    # --------------------------------------------------

    def _validar_caminho_ate_saida(self):

        if not self.tem_saida:
            return True

        # Sem saídas na sala inicial, o mapa de uma única sala
        # é válido mesmo sem sala do tipo SAIDA.
        inicio = self.salas.get((0, 0))
        if inicio is not None and not inicio.direcoes_out:
            return True

        # Com apenas uma sala principal configurada, não há
        # como colocar uma saída conectada a partir dela.
        if self.num_salas_principais == 1:
            return True

        visitados = {(0, 0)}
        fila = deque([(0, 0)])

        while fila:

            cx, cy = fila.popleft()

            sala_atual = self.salas[(cx, cy)]

            # Encontrou a saída.
            if sala_atual.tipo == TipoSala.SAIDA:
                return True

            # Explora as conexões da sala atual.
            for direcao in sala_atual.conexoes:

                dx, dy, _ = self.DIRECOES[direcao]

                vizinho = (cx + dx, cy + dy)

                if (
                    vizinho in self.salas
                    and vizinho not in visitados
                ):
                    visitados.add(vizinho)
                    fila.append(vizinho)

        return False
