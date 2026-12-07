# Como criar uma animação com uma spritesheet

Uma *spritesheet* é uma imagem que reúne vários quadros. Para criar uma animação, use `get_animation_frames()` para recortar os quadros e passe a lista resultante para `Animation`.

## 1. Recorte os quadros

```python
quadros = sprite_sheet.get_animation_frames(
    x=64,
    y=0,
    width=64,
    height=64,
    num_frames=2,
    scale=self.scale,
)
```

| Parâmetro | O que controla |
| --- | --- |
| `x` | Posição horizontal do canto superior esquerdo do primeiro quadro, em pixels. |
| `y` | Posição vertical do canto superior esquerdo do primeiro quadro, em pixels. |
| `width` | Largura de cada quadro na imagem original, em pixels. |
| `height` | Altura de cada quadro na imagem original, em pixels. |
| `num_frames` | Quantidade de quadros consecutivos na mesma linha. |
| `scale` | Tamanho dos quadros após o recorte. `1.0` mantém o tamanho original e `0.5` reduz pela metade. |

A origem `(0, 0)` fica no canto superior esquerdo da imagem. A função lê os quadros da esquerda para a direita, avançando `width` pixels por vez. No exemplo, ela recorta os quadros que começam em `(64, 0)` e `(128, 0)`.

## 2. Defina a duração de cada quadro

```python
self.animations["walking_right"] = Animation(quadros, frame_duration=0.1)
```

`frame_duration` é o tempo **de cada quadro**, em segundos. Com dois quadros de `0.1` segundo, um ciclo dura `0.2` segundo. A animação se repete por padrão. Use `loop=False` para reproduzi-la uma vez e parar no último quadro.

Para uma animação parada, como `idle`, basta recortar um único quadro com `num_frames=1`. Para reaproveitar a caminhada na direção oposta, use `get_flipped_animation_frames()` com os mesmos argumentos. A função espelha cada quadro na horizontal.

## 3. Atualize a animação durante o jogo

No método `atualizar`, passe `dt` em segundos para avançar a animação e obtenha a imagem a ser desenhada.

```python
self.current_animation.update(dt)
self.sprite = self.current_animation.get_current_frame()
```