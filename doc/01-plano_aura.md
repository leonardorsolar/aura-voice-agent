# Plano da aura: só o visual, em passos

Objetivo: entender a aura do app recriando-a em HTML e JavaScript puros, sem React, bibliotecas ou build.
Cada passo é um arquivo completo, que abre direto no navegador.

Fora do escopo: estados da ligação, cor do paciente, microfone, giro ao conectar e botão de ligar.

---

## 1. Como a aura funciona no app

A aura não é uma imagem nem uma animação em CSS. É um **fragment shader**: um programa pequeno, escrito
em GLSL, que a placa de vídeo roda **para cada pixel, a cada quadro**. A pergunta que ele responde é
sempre "de que cor é este pixel, neste instante?".

```
posição do pixel ─► entorta a posição (turb) ─► mede a distância até um círculo ─► cor
                    repetido 36 vezes, somando os resultados
```

| Arquivo | Papel |
|---|---|
| [agent-audio-visualizer-aura.tsx](../frontend/src/components/agents-ui/agent-audio-visualizer-aura.tsx) | O shader (o desenho em si) e os parâmetros que ele recebe |
| [react-shader-toy.tsx](../frontend/src/components/agents-ui/react-shader-toy.tsx) | O encanamento WebGL: canvas, retângulo, uniforms e laço de animação |
| [use-agent-audio-visualizer-aura.ts](../frontend/src/hooks/agents-ui/use-agent-audio-visualizer-aura.ts) | Os valores de cada estado (vamos usar só o de repouso) |
| [call-view.tsx](../frontend/src/components/call-view.tsx) | `AuraButton`: tamanho, máscara redonda e "respiração" |

Palavras que aparecem em todos os passos:

- **Uniform:** valor que o JavaScript envia ao shader, igual para todos os pixels (cor, tempo, escala).
- **UV:** posição do pixel em proporção, de 0 a 1, em vez de em pixels.
- **SDF** (*signed distance function*): função que diz a distância de um ponto até uma forma.

## 2. Valores que vamos copiar (aura em repouso)

| Parâmetro | Valor | O que controla |
|---|---|---|
| `uColor` | `#1FD5F9` | cor |
| velocidade | 8 | quão rápido a fase avança |
| `uScale` | 0.22 | raio do círculo |
| `uAmplitude` | 0.9 | força da deformação |
| `uFrequency` | 0.4 | quantidade de ondas |
| `uMix` (brilho) | oscila entre 0.9 e 1.6, 2,4 s cada ida | respiração do brilho |
| `uBlur` | 0.2 | suavidade da borda |
| `uColorShift` | 0.05 | variação de tom entre as camadas |
| `uSpacing` | 0.5 | diferença entre uma camada e outra |
| `uVariance` | 0.1 | irregularidade das ondas |
| `uSmoothing` | 1.0 | desfoque onde a forma se move muito |
| modo | claro | fundo branco |

Dois detalhes do código original:

- No modo claro, brilho acima de 1 não muda nada. Então a respiração que se vê vem principalmente
  da **escala** (1 → 1,05 → 1 em 3,2 s), aplicada por fora do shader.
- O `uBloom` do app é 0, ou seja, o efeito de *bloom* não aparece. Vamos deixá-lo de fora.

---

## 3. Os passos

```
new_project/
├── plano_aura.md
├── passos/
│   ├── 01-canvas.html
│   ├── 02-circulo.html
│   ├── 03-movimento.html
│   ├── 04-turbulencia.html
│   ├── 05-camadas.html
│   ├── 06-modo-claro.html
│   └── 07-acabamento.html
└── index.html          (cópia do passo 07)
```

### Passo 1: canvas e primeiro shader

**Conceito.** O WebGL só desenha triângulos. Desenhamos dois, que juntos cobrem o canvas inteiro, e
deixamos o fragment shader pintar cada pixel. O *vertex shader* só posiciona os 4 cantos.

```js
const gl = canvas.getContext('webgl');
const cantos = new Float32Array([1, 1, -1, 1, 1, -1, -1, -1]);
// compilar os dois shaders, ligar em um programa, enviar os cantos
gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
```

```glsl
precision highp float;
void main() { gl_FragColor = vec4(0.12, 0.84, 0.98, 1.0); }
```

**O que se vê:** um quadrado azul.
**Experimente:** trocar os três primeiros números da cor (vermelho, verde e azul, de 0 a 1).

### Passo 2: um anel parado

**Conceito.** Cada pixel descobre onde está (`gl_FragCoord` dividido por `iResolution`), mede a distância
até a borda de um círculo e acende se estiver perto.

```glsl
vec2 pos = gl_FragCoord.xy / iResolution.xy - 0.5;  // (0,0) no centro
float d = abs(length(pos) - uScale);                // distância até o anel
float ds = smoothstep(0.0, 0.02, d);                // 0 em cima do anel, 1 longe
gl_FragColor = vec4((1.0 - ds) * uColor, 1.0);
```

**O que se vê:** um anel azul em fundo preto.
**Experimente:** `uScale` em 0.1 e 0.4; trocar `0.02` por `0.2`.

### Passo 3: movimento

**Conceito.** `requestAnimationFrame` redesenha a cada quadro. Somamos `velocidade × tempo do quadro`
em uma **fase**, em vez de calcular `tempo × velocidade`: assim, mudar a velocidade não faz a
forma saltar. Um seno sobre a posição faz o anel ondular.

```js
fase += 8 * dt;            // dt = segundos desde o quadro anterior (máximo 0.1)
gl.uniform1f(uPhase, fase);
```

```glsl
pos += 0.02 * sin(12.0 * pos.yx + uPhase * 0.05 * 4.0);
```

**O que se vê:** o anel ondulando.
**Experimente:** velocidade 8 e 70 (é o valor de quando a recepcionista fala).

### Passo 4: turbulência

**Conceito.** Em vez de um seno só, são 4 camadas. Cada uma gira a anterior, aumenta a frequência
(mais detalhe) e varia a força. É a função `turb` do app, e é dela que vem o ar orgânico.

```glsl
for (int i = 0; i < 4; i++) {
  vec2 wave = sin(frequency * (pos * rotation) + float(i) * animTime + it);
  pos += (amplitude / frequency) * rotation[0] * wave;
  rotation *= layerRotation;
  amplitude *= mix(1.0, max(wave.x, wave.y), uVariance);
  frequency *= 1.4;
}
```

**O que se vê:** um anel com forma orgânica.
**Experimente:** `uAmplitude` em 0 (volta a ser círculo) e em 2; `uFrequency` em 0.1 e 1.25.

### Passo 5: 36 camadas

**Conceito.** A aura é o mesmo anel desenhado 36 vezes, cada vez com um `it` um pouco diferente, e
tirando a média. Onde as cópias se sobrepõem, a cor fica forte; onde se afastam, vira névoa. Quando uma
cópia fica muito longe da anterior, ela é desfocada (`dynamicBlur`) para não aparecer como um risco.

```glsl
for (float i = 1.0; i < 37.0; i++) {
  vec2 st = turb(pos, iter * spacing);   // iter = i / 36.0
  float d = abs(length(st) - uScale);
  float pd = distance(st, prevPos);      // o quanto andou desde a camada anterior
  prevPos = st;
  // ds usa uBlur e um desfoque proporcional a pd; a cor muda um pouco de tom a cada volta
  pp += (ds - 1.0) * color;
}
pp /= 36.0;
```

**O que se vê:** o efeito de aura, ainda em fundo preto.
**Experimente:** 6 camadas no lugar de 36; `uColorShift` em 1.0 (arco-íris).

### Passo 6: modo claro

**Conceito.** Em fundo branco não dá para "somar luz". A cor do pixel passa a ter **transparência**
(alfa): onde a aura é fraca, o branco da página aparece. Como isso desbota a cor, o shader aumenta a
saturação para compensar. Inclui também um ruído mínimo, que evita faixas visíveis no degradê.

```glsl
vec3 color = -pp;
// comprime o brilho sem mudar o tom, aumenta a saturação em 3x
gl_FragColor = vec4(color * fade, alpha * fade);   // fade vem de uMix (brilho)
```

**O que se vê:** a aura do app, em fundo branco.
**Experimente:** saturação em 1.0; `uMix` em 0.5.

### Passo 7: acabamento

**Conceito.** O que o app faz em volta do shader:

- tamanho de 176 px na tela, desenhando com até 2 pixels reais por pixel de CSS (mais que isso pesa e
  quase não se nota);
- máscara redonda, que apaga as bordas do quadrado:
  `mask-image: radial-gradient(circle, black 50%, transparent 70%);`
- respiração: escala 1 → 1,05 em 3,2 s e brilho 0,9 ↔ 1,6 (com cosseno, aproximando a curva do app);
- com "reduzir movimento" ligado no sistema: sem respiração de escala, fase a 5% da velocidade e brilho
  oscilando mais devagar e menos.

**O que se vê:** o resultado final. Copiamos para `index.html`.

---

## 4. Como conferir

Em cada passo:

1. Abrir o arquivo no navegador.
2. Olhar o console: nenhum erro de shader.
3. Fazer o "Experimente" e desfazer.

No passo 7, comparar lado a lado com a [aura do app](https://agente-voz-ten.vercel.app), antes de ligar.

## 5. Seus ajustes

Escreva aqui o que quer mudar antes de criarmos o código:

-
