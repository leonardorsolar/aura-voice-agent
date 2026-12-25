# aura-voice-agent

A aura de um agente de voz, recriada em HTML, JavaScript e WebGL puros, em passos, para entender
como funciona. [src/index.html](src/index.html) tem sempre o último passo concluído (hoje, o 9).

A aura (passos 1 a 7) é só o visual. A partir do passo 8 há conversa por texto com uma LLM, que
precisa de um servidor local.

| Pasta | O que tem |
|---|---|
| [src](src) | O projeto atual e o servidor |
| [doc/passos](doc/passos) | A construção, um arquivo por passo |
| [doc/01-plano_aura.md](doc/01-plano_aura.md) | A explicação dos passos 1 a 7 |
| [doc/02-plano_conversa.md](doc/02-plano_conversa.md) | O plano dos passos 8 a 11 |
| [doc/03-plano_passo9.md](doc/03-plano_passo9.md) | Como a aura reage à conversa |

## Como ligar o servidor

Você precisa do Python 3 e de uma chave da API da OpenAI (o uso é pago). Não há nada para instalar
com `pip`.

**1. Entre na pasta do projeto** (`new_project`, ou `aura-voice-agent` se você clonou do GitHub):

```bash
cd "/Users/solar/Documents/interessantes proejtos ia/voice-agent-main/new_project"
```

**2. Crie o `.env`** (só na primeira vez):

```bash
cp -n .env.example .env
open -e .env
```

Preencha `OPENAI_API_KEY` com a sua chave e salve. O `.env` não vai para o GitHub.

**3. Ligue o servidor:**

```bash
python3 src/servidor.py
```

Deve aparecer `Abra http://localhost:8000`. Deixe esse terminal aberto enquanto testa.

**4. Abra no navegador:** http://localhost:8000

Abra por esse endereço, e não com dois cliques no arquivo: sem o servidor não há conversa.

Para ver um passo isolado, ligue com `python3 src/servidor.py doc/passos` e abra, por exemplo,
http://localhost:8000/08-chat-texto.html.

**5. Para desligar:** `Ctrl+C` no terminal. Depois de mudar o `.env` ou o `servidor.py`, desligue e
ligue de novo.

## Como testar

| Faça | Deve acontecer |
|---|---|
| Escreva "Meu nome é Ana" | ela responde em até duas frases |
| Pergunte "Qual é o meu nome?" | ela responde "Ana" (o histórico funciona) |
| Recarregue a página e pergunte de novo | ela não sabe mais |
| Envie uma mensagem e olhe a aura | ela pisca (pensando), acelera enquanto escreve e volta à calma |
| Desligue o servidor e envie algo | aparece "Sem conexão com o servidor" |

## Se der erro

| Aviso | Causa provável |
|---|---|
| "Preencha o new_project/.env" | falta a chave ou o modelo no `.env` |
| "A OpenAI recusou o pedido (401)" | chave errada |
| OpenAI com 400 ou 404 | nome errado em `OPENAI_MODEL`; o terminal mostra o detalhe |
| OpenAI com 429 | sem crédito na conta ou pedidos demais |
| `Address already in use` | já há um programa na porta 8000, talvez o próprio servidor em outro terminal |
| Página não encontrada | o servidor foi ligado com `doc/passos` e o endereço não tem o nome do passo |

O documento do plano cita arquivos `frontend/` do projeto de origem, que não fazem parte deste
repositório.

## Crédito

O shader é uma adaptação do visualizador *Aura* dos componentes
[Agents UI do LiveKit](https://github.com/livekit/components-js), a partir de um projeto de recepcionista
por voz baseado no [guia do Lucas Albuquerque](https://lucasalbuquerque.me/primeiro-emprego-dev).
