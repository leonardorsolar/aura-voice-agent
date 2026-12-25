# aura-voice-agent

A aura de um agente de voz, recriada em HTML, JavaScript e WebGL puros, em passos, para entender
como funciona. [src/index.html](src/index.html) tem sempre o último passo concluído (hoje, o 11).

A aura (passos 1 a 7) é só o visual. A partir do passo 8 há conversa por texto com uma LLM, que
precisa de um servidor local. No passo 10 a resposta também é lida em voz alta, com a voz do próprio
navegador e do sistema (sem chave extra e sem custo de áudio). No passo 11 dá para falar em vez
de digitar: toque na aura e o navegador transforma a sua fala em texto.

| Pasta | O que tem |
|---|---|
| [src](src) | O projeto atual e o servidor |
| [doc/passos](doc/passos) | A construção, um arquivo por passo |
| [doc/01-plano_aura.md](doc/01-plano_aura.md) | A explicação dos passos 1 a 7 |
| [doc/02-plano_conversa.md](doc/02-plano_conversa.md) | O plano dos passos 8 a 11 |
| [doc/03-plano_passo9.md](doc/03-plano_passo9.md) | Como a aura reage à conversa |
| [doc/04-plano_passo10.md](doc/04-plano_passo10.md) | Como ela fala |
| [doc/05-plano_passo11.md](doc/05-plano_passo11.md) | Como ela ouve |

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

## Como usar a tela de ligação

A tela de ligação ([src/call.html](src/call.html)) usa outro servidor, o
[src/servidor_riley.py](src/servidor_riley.py). Nela, quem atende é a recepcionista da clínica
fictícia Juniper Health. O `.env` é o mesmo dos passos acima.

**1. Ligue o servidor da recepcionista**, na pasta do projeto:

```bash
python3 src/servidor_riley.py
```

**2. Abra no Chrome:** http://localhost:8001

Ele usa a porta 8001, então pode rodar junto com o `servidor.py` (porta 8000), cada um em um
terminal. Para desligar, `Ctrl+C`.

**3. Faça a ligação:**

1. Escolha a **voz do atendimento**. O nome da voz vira o nome de quem atende.
2. Clique em **Ligar pelo navegador**. Ela cumprimenta em voz alta.
3. Espere aparecer **Pode falar**, permita o microfone e fale. A pausa envia a frase.
4. Ela responde e o microfone reabre sozinho, como em uma ligação.

| Botão | O que faz |
|---|---|
| Aura pequena | abre o microfone de novo, depois de um erro ou de muito silêncio |
| Seta circular | reinicia a chamada e apaga a conversa |
| X | encerra a chamada |

Depois de três silêncios seguidos ela para de ouvir: toque na aura pequena. Não dá para interromper
a fala dela. O campo para digitar só aparece quando o microfone não pode ser usado.

Ela não tem acesso a agenda nem a cadastros, então não marca nem cancela consultas. O botão
**Receber uma ligação** é só demonstração: nenhum SMS é enviado.

## Como testar

| Faça | Deve acontecer |
|---|---|
| Escreva "Meu nome é Ana" | ela responde em até duas frases |
| Pergunte "Qual é o meu nome?" | ela responde "Ana" (o histórico funciona) |
| Recarregue a página e pergunte de novo | ela não sabe mais |
| Envie uma mensagem, com o som ligado | ela pisca (pensando), responde em voz alta com a aura pulsando e volta à calma |
| Clique em "Som ligado" e envie outra | o botão vira "Som desligado" e só o texto aparece |
| Toque na aura, permita o microfone e faça uma pergunta | o texto aparece, é enviado na pausa e ela responde |
| Toque na aura duas vezes | o microfone abre e fecha, sem enviar |
| Toque na aura enquanto ela fala | nada muda |
| Desligue o servidor e envie algo | aparece "Sem conexão com o servidor" |

A voz muda de um computador para outro. A página prefere as vozes Luciana, Francisca ou Google em
português do Brasil e, se não houver, usa a primeira em `pt-BR`. O pulso da aura é simulado: o
navegador não informa o volume da voz. Ainda não há botão para interromper a fala, mas silenciar a
corta.

O microfone funciona melhor no Chrome, que envia o áudio ao Google para virar texto e precisa de
internet. O Firefox não reconhece fala. Uma pausa longa no meio da frase encerra a escuta.

## Se der erro

| Aviso | Causa provável |
|---|---|
| "Preencha o new_project/.env" | falta a chave ou o modelo no `.env` |
| "A OpenAI recusou o pedido (401)" | chave errada |
| OpenAI com 400 ou 404 | nome errado em `OPENAI_MODEL`; o terminal mostra o detalhe |
| OpenAI com 429 | sem crédito na conta ou pedidos demais |
| `Address already in use` | já há um programa na porta 8000, talvez o próprio servidor em outro terminal |
| Sem som | o botão está em "Som desligado", o volume está baixo ou o sistema não tem voz em português |
| "O microfone está bloqueado" | o acesso foi negado; libere nas permissões do site no navegador |
| "Este navegador não reconhece fala" | use o Chrome, ou digite |
| Página não encontrada | o servidor foi ligado com `doc/passos` e o endereço não tem o nome do passo |

O documento do plano cita arquivos `frontend/` do projeto de origem, que não fazem parte deste
repositório.

## Crédito

O shader é uma adaptação do visualizador *Aura* dos componentes
[Agents UI do LiveKit](https://github.com/livekit/components-js), a partir de um projeto de recepcionista
por voz.
