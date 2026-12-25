# Plano do passo 10: ela fala

Objetivo: a resposta ser lida em voz alta, com a aura acompanhando a voz.
O microfone fica para o passo 11.

## Como funciona

```
resposta chega ──► navegador fala (speechSynthesis) ──► aura "falando" ──► voz termina ──► repouso
                                   └── texto aparece letra por letra ao mesmo tempo
```

A voz é do próprio navegador e do sistema: sem chave, sem custo de áudio e sem mudar o `servidor.py`.

```js
const fala = new SpeechSynthesisUtterance(resposta);
fala.lang = "pt-BR";
fala.onstart = () => mudarEstado("falando");
fala.onend = () => mudarEstado("repouso");
fala.onerror = () => mudarEstado("repouso");
speechSynthesis.speak(fala);
```

## O que muda em relação ao passo 9

| Antes | Agora |
|---|---|
| "falando" dura enquanto o texto é escrito | dura enquanto a voz toca |
| tamanho fixo ao falar | pulsa, imitando a voz |
| sem som | voz em português e botão para silenciar |

- **Pulso simulado:** o navegador não informa o volume dessa voz. A escala vai variar entre 0.24 e 0.34
  com duas ondas somadas, para não parecer um relógio.
- **Sem voz disponível** ou com o som desligado: funciona como no passo 9.
- **Qual voz:** a primeira em `pt-BR` que o sistema oferecer. A lista pode demorar um instante para
  carregar.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `doc/passos/10-ela-fala.html` | novo, a partir do passo 9 |
| `src/index.html` | recebe o passo 10, depois do seu ok |

## Como testar

`python3 src/servidor.py doc/passos` e abrir http://localhost:8000/10-ela-fala.html, com o som ligado.

| Faça | Deve acontecer |
|---|---|
| Envie uma pergunta | ela responde em voz alta e a aura pulsa |
| Espere a voz terminar | volta a ficar calma |
| Silencie e envie outra | só o texto aparece |

## Limites

A voz é mais robótica que a do app de origem e muda de um computador para outro. Ainda não dá para
interromper a fala.

## Seus ajustes

-
