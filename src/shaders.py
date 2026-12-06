from array import array
import moderngl
import pygame

VERT_SHADER_PADRAO = """
#version 330 core

in vec2 vert;
in vec2 texcoord;
out vec2 uvs;

void main() {
    uvs = texcoord;
    gl_Position = vec4(vert, 0.0, 1.0);
}
"""

FRAG_OVERLAY_UI = """
#version 330 core

uniform sampler2D ui_tex;
in vec2 uvs;
out vec4 f_color;

void main() {
    f_color = texture(ui_tex, uvs);
}
"""

# Fase 0 (Vila): leve onda suave e realce sutil
# FRAG_FASE_0 = """
# #version 330 core

# uniform sampler2D tex;
# uniform float time;
# uniform float intensidade;

# in vec2 uvs;
# out vec4 f_color;

# void main() {
#     vec2 sample_pos = vec2(
#         uvs.x + sin(uvs.y * 8.0 + time * 0.015) * 0.015 * intensidade,
#         uvs.y
#     );
#     vec4 cor = texture(tex, sample_pos);
#     f_color = mix(cor, vec4(cor.r * 1.05, cor.g * 1.05, cor.b * 1.8, cor.a), intensidade);
# }
# """

FRAG_FASE_0 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;
uniform vec2 resolucao;

in vec2 uvs;
out vec4 f_color;

// Hash simples 2D para variação de folhas
float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

// Camada de folhas caindo de cima para baixo com vento para o oeste (esquerda)
vec3 camada_folhas(vec2 uv, float t, float escala, float velocidade_queda, float vento_oeste, float seed) {
    vec2 p = uv * escala;

    // Queda de cima para baixo (uvs.y vai de 0.0 no topo a 1.0 embaixo)
    p.y += t * velocidade_queda;

    // Vento constante para o oeste (somar em uv.x puxa a amostra da direita para a esquerda,
    // fazendo a folha se mover visualmente para a esquerda/oeste) + leve balanço
    p.x += t * vento_oeste + sin(t * 1.3 + p.y * 1.6 + seed * 10.0) * 0.22;

    vec2 cell = floor(p);
    vec2 local = fract(p) - 0.5;

    float rnd = hash21(cell + seed);
    // Quanto maior o limite (ex.: 0.88), menos folhas aparecem na tela
    if (rnd < 0.88) {
        return vec3(0.0);
    }

    vec2 offset = vec2(
        hash21(cell + 13.7 + seed) - 0.5,
        hash21(cell + 29.3 + seed) - 0.5
    ) * 0.4;
    vec2 q = local - offset;

    float ang = t * (1.2 + rnd * 2.0) + rnd * 6.2831;
    float c = cos(ang);
    float s = sin(ang);
    q = mat2(c, -s, s, c) * q;

    float folha = length(q * vec2(2.4, 1.1));
    float mask = 1.0 - smoothstep(0.10, 0.16, folha);

    vec3 cor_folha = mix(vec3(0.25, 0.55, 0.15), vec3(0.85, 0.55, 0.15), fract(rnd * 7.13));
    return cor_folha * mask * 0.75;
}

void main() {
    vec4 cor = texture(tex, uvs);

    // Atmosfera base da floresta (leve tom verde-úmido)
    vec3 base_floresta = vec3(cor.r * 0.90, cor.g * 1.06, cor.b * 0.92);

    // 1. Luz do sol passando entre árvores em direção ao SUDESTE (cima-esquerda -> baixo-direita)
    float aspect = resolucao.x / max(resolucao.y, 1.0);
    vec2 uv_corrigido = vec2(uvs.x * aspect, uvs.y);

    // Linhas diagonais inclinadas para sudeste
    float diag = uv_corrigido.x * 0.85 - uv_corrigido.y * 0.55;

    // Movimento sutil dos raios acompanhando a direção sudeste
    float raios = sin(diag * 18.0 - time * 0.015 + sin(uvs.y * 5.0 + time * 0.015) * 1.2) * 0.5 + 0.5;
    float raios_finos = sin(diag * 37.0 - time * 0.02) * 0.5 + 0.5;
    float feixes = pow(raios, 2.2) * mix(0.65, 1.15, raios_finos);

    // Atenuação gradual de cima para baixo (luz vindo do topo/noroeste em direção ao sudeste)
    float atenuacao_vertical = mix(1.0, 0.35, clamp(uvs.y, 0.0, 1.0));
    vec3 luz_sol = vec3(1.0, 0.90, 0.62) * feixes * atenuacao_vertical * 0.28;

    // 2. Poucas folhas caindo de cima para baixo com vento para o oeste
    float t_seg = time / 60.0;
    vec3 folhas = vec3(0.0);
    folhas += camada_folhas(uv_corrigido, t_seg, 7.5, 0.20, 0.35, 1.1) * 0.55;
    folhas += camada_folhas(uv_corrigido, t_seg, 4.8, 0.32, 0.55, 4.7) * 0.85;

    vec3 cena_floresta = base_floresta + luz_sol + folhas;

    vec3 final_rgb = mix(cor.rgb, clamp(cena_floresta, 0.0, 1.0), intensidade);
    f_color = vec4(final_rgb, cor.a);
}
"""

# Fase 1 (Floresta): tom esverdeado / atmosfera úmida
FRAG_FASE_1 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;
uniform vec2 resolucao;

in vec2 uvs;
out vec4 f_color;

// Hash simples 2D para variação de folhas
float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

// Camada de folhas caindo de cima para baixo com vento para o oeste (esquerda)
vec3 camada_folhas(vec2 uv, float t, float escala, float velocidade_queda, float vento_oeste, float seed) {
    vec2 p = uv * escala;

    // Queda de cima para baixo (uvs.y vai de 0.0 no topo a 1.0 embaixo)
    p.y += t * velocidade_queda;

    // Vento constante para o oeste (somar em uv.x puxa a amostra da direita para a esquerda,
    // fazendo a folha se mover visualmente para a esquerda/oeste) + leve balanço
    p.x += t * vento_oeste + sin(t * 1.3 + p.y * 1.6 + seed * 10.0) * 0.22;

    vec2 cell = floor(p);
    vec2 local = fract(p) - 0.5;

    float rnd = hash21(cell + seed);
    // Quanto maior o limite (ex.: 0.88), menos folhas aparecem na tela
    if (rnd < 0.88) {
        return vec3(0.0);
    }

    vec2 offset = vec2(
        hash21(cell + 13.7 + seed) - 0.5,
        hash21(cell + 29.3 + seed) - 0.5
    ) * 0.4;
    vec2 q = local - offset;

    float ang = t * (1.2 + rnd * 2.0) + rnd * 6.2831;
    float c = cos(ang);
    float s = sin(ang);
    q = mat2(c, -s, s, c) * q;

    float folha = length(q * vec2(2.4, 1.1));
    float mask = 1.0 - smoothstep(0.10, 0.16, folha);

    vec3 cor_folha = mix(vec3(0.25, 0.55, 0.15), vec3(0.85, 0.55, 0.15), fract(rnd * 7.13));
    return cor_folha * mask * 0.75;
}

void main() {
    vec4 cor = texture(tex, uvs);

    // Atmosfera base da floresta (leve tom verde-úmido)
    vec3 base_floresta = vec3(cor.r * 0.90, cor.g * 1.06, cor.b * 0.92);

    // 1. Luz do sol passando entre árvores em direção ao SUDESTE (cima-esquerda -> baixo-direita)
    float aspect = resolucao.x / max(resolucao.y, 1.0);
    vec2 uv_corrigido = vec2(uvs.x * aspect, uvs.y);

    // Linhas diagonais inclinadas para sudeste
    float diag = uv_corrigido.x * 0.85 - uv_corrigido.y * 0.55;

    // Movimento sutil dos raios acompanhando a direção sudeste
    float raios = sin(diag * 18.0 - time * 0.015 + sin(uvs.y * 5.0 + time * 0.015) * 1.2) * 0.5 + 0.5;
    float raios_finos = sin(diag * 37.0 - time * 0.02) * 0.5 + 0.5;
    float feixes = pow(raios, 2.2) * mix(0.65, 1.15, raios_finos);

    // Atenuação gradual de cima para baixo (luz vindo do topo/noroeste em direção ao sudeste)
    float atenuacao_vertical = mix(1.0, 0.35, clamp(uvs.y, 0.0, 1.0));
    vec3 luz_sol = vec3(1.0, 0.90, 0.62) * feixes * atenuacao_vertical * 0.28;

    // 2. Poucas folhas caindo de cima para baixo com vento para o oeste
    float t_seg = time / 60.0;
    vec3 folhas = vec3(0.0);
    folhas += camada_folhas(uv_corrigido, t_seg, 7.5, 0.20, 0.35, 1.1) * 0.55;
    folhas += camada_folhas(uv_corrigido, t_seg, 4.8, 0.32, 0.55, 4.7) * 0.85;

    vec3 cena_floresta = base_floresta + luz_sol + folhas;

    vec3 final_rgb = mix(cor.rgb, clamp(cena_floresta, 0.0, 1.0), intensidade);
    f_color = vec4(final_rgb, cor.a);
}
"""

# Fase 2: escuridão com círculo de luz ao redor do jogador
FRAG_FASE_2 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;
uniform vec2 jogador_uv;
uniform vec2 resolucao;
uniform float raio_luz;
uniform float suavidade_luz;

in vec2 uvs;
out vec4 f_color;

void main() {
    vec4 cor = texture(tex, uvs);

    float aspect = resolucao.x / max(resolucao.y, 1.0);
    vec2 delta = (uvs - jogador_uv) * vec2(aspect, 1.0);
    float dist = length(delta);

    float luz = 1.0 - smoothstep(raio_luz, raio_luz + suavidade_luz, dist);

    float pulso = 1.0 + sin(time * 0.04) * 0.02;
    luz = clamp(luz * pulso, 0.0, 1.0);

    vec3 cor_escura = cor.rgb * 0.2;
    vec3 cor_final_rgb = mix(cor_escura, cor.rgb, luz);

    vec3 resultado = mix(cor.rgb, cor_final_rgb, intensidade);
    f_color = vec4(resultado, cor.a);
}
"""

# Fase 3: efeito mais intenso (ex.: distorção / tom avermelhado)
FRAG_FASE_3 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;

in vec2 uvs;
out vec4 f_color;

void main() {
    vec2 sample_pos = vec2(
        uvs.x + sin(uvs.y * 16.0 + time * 0.03) * 0.04 * intensidade,
        uvs.y
    );
    vec4 cor = texture(tex, sample_pos);
    vec3 tint = vec3(cor.r * 1.2, cor.g * 0.85, cor.b * 0.85);
    f_color = vec4(mix(cor.rgb, tint, intensidade), 1.0);
}
"""

SHADERS_POR_FASE = {
    0: FRAG_FASE_0,
    1: FRAG_FASE_1,
    2: FRAG_FASE_2,
    3: FRAG_FASE_3,
}


class ShaderManager:
    def __init__(
        self,
        largura,
        altura,
        shaders_fases=None,
        vert_shader=VERT_SHADER_PADRAO,
    ):
        self.largura = largura
        self.altura = altura

        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
        pygame.display.gl_set_attribute(
            pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE
        )
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG, 1)

        self.ctx = moderngl.create_context()
        self.display = pygame.Surface((largura, altura))
        self.ui_display = pygame.Surface((largura, altura), pygame.SRCALPHA)

        self.quad_buffer = self.ctx.buffer(
            data=array(
                "f",
                [
                    # position (x, y), uv coords (x, y)
                    -1.0,  1.0, 0.0, 0.0,
                     1.0,  1.0, 1.0, 0.0,
                    -1.0, -1.0, 0.0, 1.0,
                     1.0, -1.0, 1.0, 1.0,
                ],
            )
        )

        mapa_frag = shaders_fases if shaders_fases is not None else SHADERS_POR_FASE
        self._pipelines = {}

        for fase_id, frag_src in mapa_frag.items():
            prog = self.ctx.program(vertex_shader=vert_shader, fragment_shader=frag_src)
            vao = self.ctx.vertex_array(
                prog,
                [(self.quad_buffer, "2f 2f", "vert", "texcoord")],
            )
            self._pipelines[fase_id] = (prog, vao)

        self._fases_ordenadas = sorted(
            [k for k in self._pipelines.keys() if isinstance(k, int)]
        )

        self.ui_program = self.ctx.program(
            vertex_shader=vert_shader,
            fragment_shader=FRAG_OVERLAY_UI,
        )
        self.ui_vao = self.ctx.vertex_array(
            self.ui_program,
            [(self.quad_buffer, "2f 2f", "vert", "texcoord")],
        )

    def _obter_pipeline_fase(self, fase: int):
        if fase in self._pipelines:
            return self._pipelines[fase]
        if self._fases_ordenadas:
            escolhida = self._fases_ordenadas[-1]
            for f in self._fases_ordenadas:
                if f <= fase:
                    escolhida = f
            return self._pipelines[escolhida]
        return next(iter(self._pipelines.values()))

    def limpar_display(self, cor=(0, 0, 0)):
        self.display.fill(cor)
        return self.display

    def limpar_ui(self):
        self.ui_display.fill((0, 0, 0, 0))
        return self.ui_display

    def _surf_to_texture(self, surf: pygame.Surface):
        tex = self.ctx.texture(surf.get_size(), 4)
        tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        tex.swizzle = "BGRA"
        tex.write(surf.get_view("1"))
        return tex

    def renderizar(
        self,
        tempo: float,
        fase: int = 0,
        ativo: bool = True,
        intensidade: float = 1.0,
        jogador_uv: tuple[float, float] = (0.5, 0.5),
        raio_luz: float = 0.16,
        suavidade_luz: float = 0.08,
    ):
        program, render_object = self._obter_pipeline_fase(fase)

        self.ctx.clear(0.0, 0.0, 0.0, 1.0)
        frame_tex = self._surf_to_texture(self.display)
        frame_tex.use(0)

        if "tex" in program:
            program["tex"] = 0
        if "time" in program:
            program["time"] = float(tempo)
        if "intensidade" in program:
            program["intensidade"] = float(intensidade) if ativo else 0.0
        if "jogador_uv" in program:
            program["jogador_uv"] = (float(jogador_uv[0]), float(jogador_uv[1]))
        if "resolucao" in program:
            program["resolucao"] = (float(self.largura), float(self.altura))
        if "raio_luz" in program:
            program["raio_luz"] = float(raio_luz)
        if "suavidade_luz" in program:
            program["suavidade_luz"] = float(suavidade_luz)

        render_object.render(mode=moderngl.TRIANGLE_STRIP)
        frame_tex.release()

    def renderizar_overlay(self):
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA

        ui_tex = self._surf_to_texture(self.ui_display)
        ui_tex.use(0)
        if "ui_tex" in self.ui_program:
            self.ui_program["ui_tex"] = 0

        self.ui_vao.render(mode=moderngl.TRIANGLE_STRIP)
        ui_tex.release()
        self.ctx.disable(moderngl.BLEND)