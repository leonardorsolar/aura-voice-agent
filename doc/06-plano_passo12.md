# Plano do passo 12: conversa em tempo real

Objetivo: conversar como numa ligação. O microfone fica aberto, ela percebe quando você terminou de
falar e você pode interrompê-la.

É o maior salto do projeto: entram três serviços novos, bibliotecas para instalar e um segundo
programa rodando.

## 1. O que muda

| | Passo 11 | Passo 12 |
|---|---|---|
| Abrir o microfone | um toque por frase | um toque começa a conversa, outro encerra |
| Fim da sua vez | uma pausa | um modelo decide se você terminou |
| Interromper | não dá | é só falar por cima |
| Ouvir | reconhecimento do navegador | Deepgram |
| Falar | voz do navegador | Fish Audio, com a OpenAI de reserva |
| Pulso da aura | simulado | segue o volume real da voz dela |
| Instalação | nada | pacotes Python com `uv` |

## 2. Como funciona

```
                              ┌──────────────── agente.py (seu computador) ───────────────┐
navegador ◄──áudio──► LiveKit │ fim da vez ──► Deepgram ──► OpenAI ──► Fish Audio (voz)   │
    │                         └───────────────────────────────────────────────────────────┘
    └── GET do token ──► servidor.py
```

- **LiveKit** leva o áudio nos dois sentidos. Navegador e agente entram na mesma "sala".
- **agente.py** é o programa novo: ouve, pensa e fala.
- **servidor.py** continua entregando a página e passa a gerar o token de entrada na sala, para as
  chaves não irem ao navegador.

O desenho copia o app de origem ([worker.py](../../backend/src/voice_agent/voice/worker.py) e
[token.py](../../backend/src/voice_agent/api/token.py)), sem agenda, ferramentas nem banco de dados.

## 3. Antes de começar

Você cria as contas e preenche o `new_project/.env`, sem colar chaves no chat.

```
LIVEKIT_URL=
LIVEKIT_API_KEY=
LIVEKIT_API_SECRET=
DEEPGRAM_API_KEY=
FISH_API_KEY=
```

`OPENAI_API_KEY` e `OPENAI_MODEL` continuam os mesmos.

### Custos (consultados em 25/12/2026; confira antes de criar as contas)

| Serviço | Para começar | Atenção |
|---|---|---|
| [LiveKit](https://livekit.com/pricing) | plano Build gratuito, com cotas mensais | tem limite de uso |
| [Deepgram](https://deepgram.com/pricing) | US$ 200 de crédito, sem cartão | depois é pago por uso |
| [Fish Audio](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits) | modelo `s2.1-pro-free`, a US$ 0 | não confirmei até quando é grátis; pode já ter acabado ou acabar sem aviso |
| OpenAI | o que você já usa | a voz de reserva é cobrada à parte |

## 4. As etapas

Três etapas, cada uma funcionando sozinha.

### 12a: conectar e conversar

Toque na aura para entrar na sala; ela cumprimenta e responde por voz. A aura ainda não reage.

```python
session = AgentSession(
    stt=deepgram.STT(model="nova-3", language="pt-BR"),
    llm=openai.responses.LLM(model=os.environ["OPENAI_MODEL"], store=False),
    tts=tts.FallbackAdapter([fishaudio.TTS(model="s2.1-pro-free", voice_id=VOZ),
                             openai.TTS(model="gpt-4o-mini-tts", voice="coral")]),
)
```

### 12b: a aura acompanha

O agente informa o próprio estado, e a página troca o da aura.

| LiveKit (`lk.agent.state`) | Aura |
|---|---|
| `listening` | ouvindo |
| `thinking` | pensando |
| `speaking` | falando |
| desconectado | repouso |

O pulso passa a usar o volume do áudio recebido, medido com a Web Audio API.

### 12c: interromper e mostrar a conversa

- Detector de fim de vez e interrupção a partir de duas palavras, como no app de origem, para um
  "aham" não cortar a fala.
- As duas falas aparecem escritas na tela.
- O campo de texto continua funcionando, enviando para o mesmo agente.

## 5. Arquivos

| Arquivo | Mudança |
|---|---|
| `src/agente.py` | novo |
| `src/servidor.py` | ganha o endereço `/token`; o `/chat` fica para os passos 8 a 11 |
| `pyproject.toml` | novo, com `livekit-agents[deepgram,fishaudio,openai]` e `livekit-api` |
| `doc/passos/12a-...` a `12c-...` | novos, um HTML por etapa |
| `.env.example` | ganha os cinco nomes novos, sem valores |
| `src/index.html` e `README.md` | só depois do seu ok |

A página carrega a biblioteca `livekit-client` de uma CDN, com versão fixa.

## 6. Como testar

Dois terminais, dentro de `new_project`:

```bash
uv run python src/servidor.py doc/passos
uv run python src/agente.py dev
```

| Faça | Deve acontecer |
|---|---|
| Toque na aura | ela entra e cumprimenta |
| Faça uma pergunta | ela responde sem você tocar em nada |
| Fale por cima dela | ela para e escuta |
| Faça uma pausa no meio da frase | ela espera você terminar (pode errar) |
| Toque na aura de novo | a conversa encerra e o microfone fecha |

## 7. Limites e cuidados

- O áudio passa por LiveKit, Deepgram, OpenAI e Fish Audio. Nada é gravado por este projeto.
- Funciona só no seu computador. Publicar na internet exigiria login e limite de uso no `/token`.
- Sem fone de ouvido, o som da caixa pode entrar no microfone e causar falsas interrupções.
- Uma conversa esquecida aberta continua consumindo cota.

## 8. Decisões para você

Escolhi estes padrões; mude o que quiser:

- o agente roda no seu computador, não na nuvem do LiveKit;
- a voz é a mesma do app de origem (Fish Audio, com a OpenAI de reserva);
- o `index.html` passa a exigir as chaves novas quando receber o passo 12. O passo 11 continua em
  `doc/passos` para quem só tem a chave da OpenAI.

## Seus ajustes

-
