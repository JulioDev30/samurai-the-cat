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

# Fase 0 (Vila): leve onda suave e realce sutil
FRAG_FASE_0 = """
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float intensidade;

in vec2 uvs;
out vec4 f_color;

void main() {
    vec2 sample_pos = vec2(
        uvs.x + sin(uvs.y * 8.0 + time * 0.015) * 0.015 * intensidade,
        uvs.y
    );
    vec4 cor = texture(tex, sample_pos);
    f_color = mix(cor, vec4(cor.r * 1.05, cor.g * 1.05, cor.b * 1.8, cor.a), intensidade);
}
"""

# Fase 1 (Floresta): tom esverdeado / atmosfera úmida
FRAG_FASE_1 = """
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

    // Corrige proporção para manter o círculo redondo na tela
    float aspect = resolucao.x / max(resolucao.y, 1.0);
    vec2 delta = (uvs - jogador_uv) * vec2(aspect, 1.0);
    float dist = length(delta);

    // 1.0 dentro do círculo, 0.0 fora da área iluminada
    float luz = 1.0 - smoothstep(raio_luz, raio_luz + suavidade_luz, dist);

    // Leve oscilação opcional na luz
    float pulso = 1.0 + sin(time * 0.04) * 0.02;
    luz = clamp(luz * pulso, 0.0, 1.0);

    // Escuridão fora do círculo (ajuste 0.08 para mais ou menos escuro)
    vec3 cor_escura = cor.rgb * 0.08;
    vec3 cor_final_rgb = mix(cor_escura, cor.rgb, luz);

    // Respeita a intensidade do shader (0.0 = sem efeito escuro, 1.0 = efeito total)
    vec3 resultado = mix(cor.rgb, cor_final_rgb, intensidade);
    f_color = vec4(resultado, cor.a);
}
"""

# Fase 2: contraste e leve deslocamento cromático / pulso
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

    def _obter_pipeline_fase(self, fase: int):
        if fase in self._pipelines:
            return self._pipelines[fase]
        if self._fases_ordenadas:
            # Usa o shader da maior fase menor/igual à fase atual, ou o último disponível
            escolhida = self._fases_ordenadas[-1]
            for f in self._fases_ordenadas:
                if f <= fase:
                    escolhida = f
            return self._pipelines[escolhida]
        return next(iter(self._pipelines.values()))

    def limpar_display(self, cor=(0, 0, 0)):
        self.display.fill(cor)
        return self.display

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