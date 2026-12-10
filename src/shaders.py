from array import array
import math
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

# Fase -1: sem pós-processamento (repassa a tela limpa)
FRAG_SEM_SHADER = """
#version 330 core

uniform sampler2D tex;
in vec2 uvs;
out vec4 f_color;

void main() {
    f_color = texture(tex, uvs);
}
"""

# Fase 0 (Vila): realce sutil sem efeitos da floresta
FRAG_FASE_0 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;

in vec2 uvs;
out vec4 f_color;

void main() {
    vec4 cor = texture(tex, uvs);
    vec3 realce = vec3(cor.r * 1.03, cor.g * 1.03, cor.b * 1.10);
    f_color = vec4(mix(cor.rgb, realce, intensidade), cor.a);
}
"""

# Fase 1 (Floresta): atmosfera úmida com raios de sol e folhas caindo
FRAG_FASE_1 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;
uniform vec2 resolucao;

in vec2 uvs;
out vec4 f_color;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

vec3 camada_folhas(vec2 uv, float t, float escala, float velocidade_queda, float vento_oeste, float seed) {
    vec2 p = uv * escala;
    p.y += t * velocidade_queda;
    p.x += t * vento_oeste + sin(t * 1.3 + p.y * 1.6 + seed * 10.0) * 0.22;

    vec2 cell = floor(p);
    vec2 local = fract(p) - 0.5;

    float rnd = hash21(cell + seed);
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
    vec3 base_floresta = vec3(cor.r * 0.90, cor.g * 1.06, cor.b * 0.92);

    float aspect = resolucao.x / max(resolucao.y, 1.0);
    vec2 uv_corrigido = vec2(uvs.x * aspect, uvs.y);

    float diag = uv_corrigido.x * 0.85 - uv_corrigido.y * 0.55;
    float raios = sin(diag * 18.0 - time * 0.015 + sin(uvs.y * 5.0 + time * 0.015) * 1.2) * 0.5 + 0.5;
    float raios_finos = sin(diag * 37.0 - time * 0.02) * 0.5 + 0.5;
    float feixes = pow(raios, 2.2) * mix(0.65, 1.15, raios_finos);

    float atenuacao_vertical = mix(1.0, 0.35, clamp(uvs.y, 0.0, 1.0));
    vec3 luz_sol = vec3(1.0, 0.90, 0.62) * feixes * atenuacao_vertical * 0.28;

    float t_seg = time / 60.0;
    vec3 folhas = vec3(0.0);
    folhas += camada_folhas(uv_corrigido, t_seg, 7.5, 0.20, 0.35, 1.1) * 0.55;
    folhas += camada_folhas(uv_corrigido, t_seg, 4.8, 0.32, 0.55, 4.7) * 0.85;

    vec3 cena_floresta = base_floresta + luz_sol + folhas;
    vec3 final_rgb = mix(cor.rgb, clamp(cena_floresta, 0.0, 1.0), intensidade);
    f_color = vec4(final_rgb, cor.a);
}
"""

# Fase 2: escuridão de caverna + chama inicial fraca ou tocha completa
FRAG_FASE_2 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;
uniform vec2 jogador_uv;
uniform vec2 resolucao;
uniform float raio_luz;
uniform float suavidade_luz;
uniform int tem_tocha;

in vec2 uvs;
out vec4 f_color;

float ruido_fogo(float t) {
    float w1 = sin(t * 0.14) * 0.045;
    float w2 = sin(t * 0.31 + 1.7) * 0.028;
    float w3 = cos(t * 0.67 + 0.4) * 0.015;
    return w1 + w2 + w3;
}

float dither(vec2 coord) {
    return (fract(sin(dot(coord, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0;
}

void main() {
    vec4 cor = texture(tex, uvs);

    float aspect = resolucao.x / max(resolucao.y, 1.0);
    vec2 delta = (uvs - jogador_uv) * vec2(aspect, 1.0);
    float dist = length(delta);

    vec3 sombra_ambiente = cor.rgb * vec3(0.06, 0.07, 0.12);
    vec3 cena_iluminada = sombra_ambiente;

    if (tem_tocha == 1) {
        float flicker = ruido_fogo(time);
        float raio_dinamico = raio_luz * (1.0 + flicker * 0.75);
        float borda_dinamica = suavidade_luz * (1.25 + flicker * 0.5);

        float halo = 1.0 - smoothstep(raio_dinamico * 0.45, raio_dinamico + borda_dinamica, dist);
        halo = pow(clamp(halo, 0.0, 1.0), 1.05);

        float fogo_medio = 1.0 - smoothstep(raio_dinamico * 0.15, raio_dinamico * 0.90, dist);
        fogo_medio = pow(clamp(fogo_medio, 0.0, 1.0), 1.35);

        float nucleo = 1.0 - smoothstep(0.0, raio_dinamico * 0.50, dist);
        nucleo = pow(clamp(nucleo, 0.0, 1.0), 2.0);

        vec3 cor_borda  = vec3(1.08, 0.86, 0.64);
        vec3 cor_meio   = vec3(1.16, 0.98, 0.78);
        vec3 cor_nucleo = vec3(1.25, 1.15, 0.98);

        vec3 tint_fogo = mix(cor_borda, cor_meio, fogo_medio);
        tint_fogo = mix(tint_fogo, cor_nucleo, nucleo);

        vec3 luz_aplicada = cor.rgb * tint_fogo * (1.02 + flicker * 1.1);

        vec3 brilho_ar = vec3(1.0, 0.78, 0.48) * fogo_medio * 0.07
                       + vec3(1.0, 0.92, 0.75) * nucleo * 0.09;

        cena_iluminada = mix(sombra_ambiente, luz_aplicada, halo) + brilho_ar;
    } else {
        float flicker = ruido_fogo(time);
        float raio_pequeno = (raio_luz * 0.62) * (1.0 + flicker * 0.6);
        float borda_pequena = suavidade_luz * 0.85;

        float halo_pequeno = 1.0 - smoothstep(raio_pequeno * 0.25, raio_pequeno + borda_pequena, dist);
        halo_pequeno = pow(clamp(halo_pequeno, 0.0, 1.0), 1.25);

        float nucleo_pequeno = 1.0 - smoothstep(0.0, raio_pequeno * 0.45, dist);
        nucleo_pequeno = pow(clamp(nucleo_pequeno, 0.0, 1.0), 2.0);

        vec3 cor_pequena = mix(vec3(1.02, 0.78, 0.55), vec3(1.15, 0.96, 0.75), nucleo_pequeno);
        vec3 luz_inicial = cor.rgb * cor_pequena * (0.92 + flicker * 0.8);
        vec3 brilho_inicial = vec3(1.0, 0.75, 0.45) * nucleo_pequeno * 0.06;

        cena_iluminada = mix(sombra_ambiente, luz_inicial, halo_pequeno) + brilho_inicial;
    }

    cena_iluminada += dither(gl_FragCoord.xy);
    vec3 resultado = mix(cor.rgb, clamp(cena_iluminada, 0.0, 1.0), intensidade);
    f_color = vec4(resultado, cor.a);
}
"""

# Fase 3: calor de deserto / lava (distorção térmica + brilho quente + brasas)
FRAG_FASE_3 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;
uniform vec2 resolucao;

in vec2 uvs;
out vec4 f_color;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

vec3 camada_brasas(vec2 uv, float t, float escala, float velocidade_subida, float seed) {
    vec2 p = uv * escala;
    p.y -= t * velocidade_subida;
    p.x += sin(t * 2.0 + p.y * 1.7 + seed * 10.0) * 0.22;

    vec2 cell = floor(p);
    vec2 local = fract(p) - 0.5;

    float rnd = hash21(cell + seed);
    if (rnd < 0.90) {
        return vec3(0.0);
    }

    vec2 offset = vec2(
        hash21(cell + 13.7 + seed) - 0.5,
        hash21(cell + 29.3 + seed) - 0.5
    ) * 0.45;
    vec2 q = local - offset;

    float pulso = 0.6 + 0.4 * sin(t * (3.5 + rnd * 4.0) + rnd * 6.2831);
    float mask = (1.0 - smoothstep(0.04, 0.12, length(q))) * pulso;

    vec3 cor_brasa = mix(vec3(1.0, 0.30, 0.05), vec3(1.0, 0.80, 0.25), fract(rnd * 7.13));
    return cor_brasa * mask * 0.85;
}

void main() {
    float t_seg = time / 60.0;
    float aspect = resolucao.x / max(resolucao.y, 1.0);

    float calor_base = smoothstep(0.55, 1.0, uvs.y);
    float onda_x = sin(uvs.y * 55.0 - t_seg * 4.5 + sin(uvs.x * 12.0 + t_seg * 2.0)) * 0.00055;
    float onda_y = cos(uvs.x * 40.0 - t_seg * 3.5) * 0.00025;
    vec2 uv_calor = clamp(uvs + vec2(onda_x, onda_y) * calor_base * intensidade, 0.001, 0.999);

    vec4 cor = texture(tex, uv_calor);

    vec3 cor_quente = vec3(
        min(1.0, cor.r * 1.10 + 0.02),
        cor.g * 0.94,
        cor.b * 0.78
    );

    float pulso = 0.85 + 0.15 * sin(t_seg * 3.0 + uvs.x * 5.0);
    float grad_lava = pow(smoothstep(0.45, 1.0, uvs.y), 1.8) * pulso;
    vec3 brilho_lava = mix(vec3(0.95, 0.25, 0.05), vec3(1.0, 0.55, 0.15), grad_lava) * grad_lava * 0.24;

    vec2 uv_corrigido = vec2(uvs.x * aspect, uvs.y);
    vec3 brasas = vec3(0.0);
    brasas += camada_brasas(uv_corrigido, t_seg, 8.5, 0.42, 1.7) * 0.65;
    brasas += camada_brasas(uv_corrigido, t_seg, 5.2, 0.65, 5.3) * 0.95;

    vec3 cena_fase_3 = cor_quente + brilho_lava + brasas;
    vec3 final_rgb = mix(cor.rgb, clamp(cena_fase_3, 0.0, 1.0), intensidade);
    f_color = vec4(final_rgb, cor.a);
}
"""

# Fase 4 (Praia Final): atmosfera azul com efeito de ondas suaves e brisa
FRAG_FASE_4 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;
uniform vec2 resolucao;

in vec2 uvs;
out vec4 f_color;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

vec3 camada_brisa_leve(vec2 uv, float t, float escala, float vel_vento, float vel_queda, float seed) {
    vec2 p = uv * escala;
    p.x += t * vel_vento;
    p.y += t * vel_queda + sin(t * 1.6 + p.x * 1.3 + seed * 10.0) * 0.25;

    vec2 cell = floor(p);
    vec2 local = fract(p) - 0.5;

    float rnd = hash21(cell + seed);
    if (rnd < 0.92) {
        return vec3(0.0);
    }

    vec2 offset = vec2(
        hash21(cell + 17.3 + seed) - 0.5,
        hash21(cell + 31.1 + seed) - 0.5
    ) * 0.42;
    vec2 q = local - offset;

    float ang = t * (1.4 + rnd * 2.0) + rnd * 6.2831;
    float c = cos(ang);
    float s = sin(ang);
    q = mat2(c, -s, s, c) * q;

    float particula = length(q * vec2(2.3, 1.2));
    float mask = 1.0 - smoothstep(0.06, 0.12, particula);

    // Partículas brancas e douradas suaves
    vec3 cor_particula = mix(vec3(1.0, 0.95, 0.82), vec3(1.0, 0.99, 0.96), fract(rnd * 9.17));
    return cor_particula * mask * 0.48;
}

void main() {
    float t_seg = time / 60.0;
    float aspect = resolucao.x / max(resolucao.y, 1.0);
    vec2 uv_corrigido = vec2(uvs.x * aspect, uvs.y);

    // Ondulação mínima na imagem (quase imperceptível, só dá sensação de movimento do ar)
    float onda_uv = sin(uvs.y * 10.0 - t_seg * 2.2 + uvs.x * 3.0) * 0.0003;
    vec2 uv_ondulado = clamp(uvs + vec2(onda_uv * intensidade, 0.0), 0.001, 0.999);

    vec4 cor = texture(tex, uv_ondulado);

    // Preserva as cores originais da arte com leve brilho ensolarado
    vec3 base_praia = vec3(
        min(1.0, cor.r * 1.03 + 0.008),
        min(1.0, cor.g * 1.02 + 0.008),
        min(1.0, cor.b * 1.01)
    );

    // Ondas de luz solar bem suaves e espalhadas
    float onda1 = sin(uv_corrigido.x * 4.5 - t_seg * 2.0 + sin(uv_corrigido.y * 3.0 + t_seg * 1.2) * 1.1) * 0.5 + 0.5;
    float onda2 = sin(uv_corrigido.x * 7.5 - t_seg * 2.6 - uv_corrigido.y * 4.0) * 0.5 + 0.5;
    float crista_onda = pow(onda1 * onda2, 1.8);
    vec3 luz_ondas = mix(vec3(1.0, 0.93, 0.78), vec3(1.0, 0.98, 0.94), crista_onda) * crista_onda * 0.11;

    // Brisa leve acompanhando as ondas
    vec3 brisa = camada_brisa_leve(uv_corrigido, t_seg, 5.2, 0.75, 0.14, 3.7);

    vec3 cena_praia = base_praia + luz_ondas + brisa;
    vec3 final_rgb = mix(cor.rgb, clamp(cena_praia, 0.0, 1.0), intensidade);
    f_color = vec4(final_rgb, cor.a);
}
"""

SHADERS_POR_FASE = {
    -1: FRAG_SEM_SHADER,
    0: FRAG_FASE_1,
    1: FRAG_FASE_1,
    2: FRAG_FASE_2,
    3: FRAG_FASE_3,
    4: FRAG_FASE_4,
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

        self._luz_uv_suave = [0.5, 0.5]

        self.quad_buffer = self.ctx.buffer(
            data=array(
                "f",
                [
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
        raio_luz: float = 0.22,
        suavidade_luz: float = 0.14,
        tem_tocha: bool = False,
    ):
        program, render_object = self._obter_pipeline_fase(fase)

        dx = jogador_uv[0] - self._luz_uv_suave[0]
        dy = jogador_uv[1] - self._luz_uv_suave[1]
        if math.hypot(dx, dy) > 0.25:
            self._luz_uv_suave[0] = float(jogador_uv[0])
            self._luz_uv_suave[1] = float(jogador_uv[1])
        else:
            self._luz_uv_suave[0] += dx * 0.22
            self._luz_uv_suave[1] += dy * 0.22

        self.ctx.clear(0.0, 0.0, 0.0, 1.0)
        frame_tex = self._surf_to_texture(self.display)
        frame_tex.use(0)

        efetivamente_ativo = bool(ativo) and fase != -1

        if "tex" in program:
            program["tex"] = 0
        if "time" in program:
            program["time"] = float(tempo)
        if "intensidade" in program:
            program["intensidade"] = float(intensidade) if efetivamente_ativo else 0.0
        if "jogador_uv" in program:
            program["jogador_uv"] = (self._luz_uv_suave[0], self._luz_uv_suave[1])
        if "resolucao" in program:
            program["resolucao"] = (float(self.largura), float(self.altura))
        if "raio_luz" in program:
            program["raio_luz"] = float(raio_luz)
        if "suavidade_luz" in program:
            program["suavidade_luz"] = float(suavidade_luz)
        if "tem_tocha" in program:
            program["tem_tocha"] = 1 if tem_tocha else 0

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
