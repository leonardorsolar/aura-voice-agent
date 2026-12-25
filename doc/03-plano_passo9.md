# Plano do passo 9: a aura reage à conversa

Objetivo: a aura mostrar o que está acontecendo. Hoje ela se mexe sempre igual.
Ainda não há voz nem microfone (passos 10 e 11).

## 1. Como funciona

A conversa passa por três estados:

```
repouso ──(você envia)──► pensando ──(resposta chega)──► falando ──(texto termina)──► repouso
                              └──(deu erro)──────────────────────────────────────────► repouso
```

Cada estado é só um **conjunto de números** enviados ao shader. O desenho não muda; mudam os valores.

| Estado | Velocidade | Escala | Amplitude | Frequência | Brilho | O que se nota |
|---|---|---|---|---|---|---|
| repouso | 8 | 0.22 | 0.9 | 0.4 | 0.9 ↔ 1.6 (2,4 s) | calma, respirando |
| pensando | 30 | 0.30 | 0.5 | 1.0 | 0.5 ↔ 2.5 (0,35 s) | maior, mais rápida, piscando |
| falando | 70 | 0.30 | 0.75 | 1.25 | 1.5 | muito rápida |

São os valores do app de origem.

## 2. As três ideias do código

**1. Um estado atual.** Uma variável e uma função que o chat chama:

```js
let estado = "repouso";
const mudarEstado = (novo) => { estado = novo; };
```

**2. Transição suave.** Trocar os números de uma vez faria a aura saltar. A cada quadro, o valor atual
anda uma fração do caminho até o alvo:

```js
atual.escala += (alvo.escala - atual.escala) * (1 - Math.exp(-dt / 0.3));
```

O mesmo vale para velocidade, amplitude, frequência e brilho.

**3. Enviar a cada quadro.** No passo 8, escala, amplitude e frequência são enviadas uma vez só. Agora
passam para dentro da função `quadro`.

## 3. Quanto tempo ela fica "falando"

Sem voz, a resposta aparece **letra por letra**, e o estado dura enquanto o texto é escrito (cerca de
30 ms por letra). No passo 10, o começo e o fim da voz passam a controlar isso.

Enquanto ela pensa ou fala, o botão "Enviar" fica desativado.

## 4. Arquivos

| Arquivo | Mudança |
|---|---|
| `doc/passos/09-aura-estados.html` | novo, a partir do passo 8 |
| `src/index.html` | recebe o passo 9, **depois do seu ok** |

O `servidor.py` não muda.

Detalhes:

- a respiração do tamanho (1 → 1,05) só acontece no repouso;
- com "reduzir movimento" ligado, a velocidade cai para 5%, o brilho pulsa pouco e devagar, e o texto
  aparece de uma vez, com o estado "falando" por um instante.

## 5. Como testar

```bash
python3 src/servidor.py doc/passos
```

Abrir http://localhost:8000/09-aura-estados.html.

| Faça | Deve acontecer |
|---|---|
| Envie uma pergunta | a aura cresce e pisca (pensando) |
| Espere a resposta | ela acelera e o texto aparece aos poucos (falando) |
| Espere o texto acabar | volta a ficar calma |
| Desligue o servidor e envie | volta ao repouso e mostra o erro |

Para ver melhor o "pensando", peça uma resposta mais difícil, que demore um pouco.

## 6. Seus ajustes

-
