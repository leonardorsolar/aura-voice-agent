# Plano do passo 11: ela ouve

Objetivo: falar em vez de digitar, fechando a conversa por voz.

## Como funciona

```
toca na aura ──► microfone abre ("ouvindo") ──► você fala ──► frase vira texto
                                                                    │
repouso ◄── "falando" ◄── "pensando" ◄── mesmo caminho do passo 10 ◄┘
```

O reconhecimento é do próprio navegador: sem chave extra e sem mudar o `servidor.py`.

```js
const ouvido = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
ouvido.lang = "pt-BR";
ouvido.interimResults = true;              // mostra o texto enquanto você fala
ouvido.onstart = () => mudarEstado("ouvindo");
ouvido.onresult = (e) => {
  const resultado = e.results[0];
  campo.value = resultado[0].transcript;
  if (resultado.isFinal) formulario.requestSubmit(); // envia como se fosse digitado
};
ouvido.onend = () => { if (estado === "ouvindo") mudarEstado("repouso"); };
ouvido.start();
```

## O que muda em relação ao passo 10

| Antes | Agora |
|---|---|
| só dá para digitar | tocar na aura abre o microfone; digitar continua funcionando |
| três estados | um quarto, "ouvindo" |

- **Estado "ouvindo":** velocidade 20, escala 0.30, amplitude 1.0, frequência 0.7 e brilho entre 1.5 e
  2.0. O brilho não acompanha o volume da sua voz.
- **Envio automático:** quando você faz uma pausa, a frase é enviada sem precisar clicar.
- **Desistir:** tocar na aura de novo fecha o microfone sem enviar.
- **Sem eco:** enquanto ela pensa ou fala, tocar na aura não faz nada.
- **Teclado:** a aura passa a ser um botão, então também abre com Tab e Enter.
- **Avisos na tela:** microfone bloqueado, nada foi ouvido ou navegador sem suporte.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `doc/passos/11-ela-ouve.html` | novo, a partir do passo 10 |
| `src/index.html` e `README.md` | recebem o passo 11, depois do seu ok |

## Como testar

`python3 src/servidor.py doc/passos` e abrir http://localhost:8000/11-ela-ouve.html no Chrome. Na
primeira vez, permita o uso do microfone.

| Faça | Deve acontecer |
|---|---|
| Toque na aura e faça uma pergunta | o texto aparece, é enviado e ela responde em voz alta |
| Toque na aura e fique em silêncio | ela volta ao repouso e avisa que não ouviu |
| Toque na aura duas vezes | o microfone abre e fecha, sem enviar |
| Toque na aura enquanto ela fala | nada muda |

## Limites

- No Chrome, o áudio do microfone é enviado ao Google para virar texto, e precisa de internet.
- O suporte varia entre navegadores; o Firefox não tem.
- Uma pausa longa no meio da frase encerra a escuta.
- Ainda não dá para interromper a fala dela com a sua voz.

## Seus ajustes

-
