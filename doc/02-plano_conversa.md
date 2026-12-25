# Plano da conversa: passos 8 a 11

Objetivo: conversar com uma LLM, primeiro por texto e depois por voz, com a aura reagindo.
Cada passo funciona sozinho e acrescenta **uma** ideia ao anterior.

Fora do escopo: ferramentas (como agendar consulta), banco de dados, login, publicação na internet e
interrupção da fala no meio.

---

## 1. A peça nova: um servidor

A página não pode chamar a LLM direto, porque a chave da API ficaria visível para quem a abrisse.
Um programa pequeno em Python, rodando no seu computador, guarda a chave e faz a chamada.

```
navegador ──POST /chat──► servidor.py (tem a chave) ──► OpenAI
navegador ◄──{resposta}── servidor.py ◄─────────────────┘
```

O mesmo servidor entrega a página, então ela passa a abrir em `http://localhost:8000`, e não mais com
dois cliques no arquivo.

Usaremos só a biblioteca padrão do Python (`http.server` e `urllib`), sem instalar nada.

```
new_project/
├── .env                 (sua chave; NÃO vai para o GitHub)
├── .env.example         (modelo, sem a chave)
├── src/
│   ├── servidor.py
│   └── index.html       (aura + conversa, igual ao passo 11)
└── doc/passos/
    ├── 08-chat-texto.html
    ├── 09-aura-estados.html
    ├── 10-ela-fala.html
    └── 11-ela-ouve.html
```

## 2. Antes de começar

1. Ter uma chave da API da OpenAI. O uso da API é pago.
2. Criar o `new_project/.env` você mesmo, sem colar a chave no chat:

```
OPENAI_API_KEY=sua-chave
OPENAI_MODEL=gpt-6-luna
```

O `.env` já está no `.gitignore`. Como o repositório é público, confira com `git status` que ele não
aparece antes de cada envio.

---

## 3. Os passos

### Passo 8: chat por texto

**Conceito.** A LLM não lembra de nada entre uma chamada e outra. A "memória" é a página enviando o
**histórico inteiro** a cada mensagem. As **instruções** (prompt) dizem quem ela é.

No navegador:

```js
historico.push({ role: "user", content: texto });
const r = await fetch("/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ historico }),
});
const { resposta } = await r.json();
historico.push({ role: "assistant", content: resposta });
```

No servidor:

```python
corpo = {
    "model": MODELO,
    "instructions": "Você é a Aura. Responda em português, em no máximo duas frases.",
    "input": historico,
    "store": False,
}
# POST https://api.openai.com/v1/responses, com a chave no cabeçalho Authorization
```

Cuidados no servidor:

- aceitar conexões só do seu computador (`127.0.0.1`);
- entregar só os arquivos da página, nunca o `.env`;
- limitar o tamanho do histórico, para o custo não crescer sem limite.

**O que se vê:** a aura, um campo de texto e as mensagens.
**Experimente:** dizer seu nome e perguntar depois; mudar as instruções.

### Passo 9: aura com estados

**Conceito.** A conversa tem estados, e cada um é um conjunto de valores do shader. Em vez de trocar de
uma vez, os valores **se aproximam** do novo alvo a cada quadro.

| Estado | Quando | Velocidade | Escala | Amplitude | Frequência | Brilho |
|---|---|---|---|---|---|---|
| repouso | sem atividade | 8 | 0.22 | 0.9 | 0.4 | 0.9 ↔ 1.6 |
| pensando | esperando a resposta | 30 | 0.30 | 0.5 | 1.0 | 0.5 ↔ 2.5 |
| falando | mostrando ou falando a resposta | 70 | 0.30 | 0.75 | 1.25 | 1.5 |
| ouvindo | microfone aberto (passo 11) | 20 | 0.30 | 1.0 | 0.7 | 1.5 ↔ 2.0 |

```js
atual += (alvo - atual) * (1 - Math.exp(-dt / 0.3));
```

**O que se vê:** a aura muda ao enviar a mensagem e ao chegar a resposta.
**Experimente:** trocar os valores de "pensando".

### Passo 10: ela fala

**Conceito.** Texto em fala com o `speechSynthesis`, que já vem no navegador. O começo e o fim da fala
ligam e desligam o estado "falando".

```js
const fala = new SpeechSynthesisUtterance(resposta);
fala.lang = "pt-BR";
fala.onstart = () => mudarEstado("falando");
fala.onend = () => mudarEstado("repouso");
speechSynthesis.speak(fala);
```

O navegador não informa o volume dessa voz, então o pulso da aura será **simulado**.

**O que se vê:** a resposta é lida em voz alta.
**Experimente:** `fala.rate` em 1.3; escolher outra voz.

### Passo 11: ela ouve

**Conceito.** Fala em texto com o reconhecimento do navegador. O texto reconhecido entra no mesmo
caminho do passo 8.

```js
const ouvido = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
ouvido.lang = "pt-BR";
ouvido.onresult = (e) => enviar(e.results[0][0].transcript);
ouvido.start();
```

- Tocar na aura abre o microfone, e o campo de texto continua funcionando.
- O microfone fica fechado enquanto ela fala, para ela não ouvir a própria voz.
- Funciona melhor no Chrome, que envia o áudio para o Google processar. Onde não houver suporte, a
  página avisa.

**O que se vê:** uma conversa por voz completa.
**Experimente:** fazer uma pausa longa no meio da frase e ver onde ele corta.

---

## 4. Como conferir

```bash
cd new_project
python3 src/servidor.py              # a versão final
python3 src/servidor.py doc/passos   # os passos, um por um
```

| Passo | Funcionou se |
|---|---|
| 8 | ela responde e lembra do que você disse antes |
| 9 | a aura muda de "pensando" para "falando" e volta ao repouso |
| 10 | você ouve a resposta em português |
| 11 | o que você fala aparece escrito e é respondido |

Em todos: nenhum erro no console, e a chave não aparece no código da página nem na aba de rede.

## 5. Depois (passo 12, plano separado)

Versão em tempo real, como a do app de origem: LiveKit, Deepgram e Fish Audio, com interrupção e
detecção do fim da sua vez.

## 6. Seus ajustes

Escolhi estes padrões; mude o que quiser:

- ela se chama Aura e é uma assistente de conversa geral, não uma recepcionista de clínica;
- respostas curtas, de até duas frases;
- o modelo é o mesmo que o projeto de origem usa.

Outros ajustes:

-
