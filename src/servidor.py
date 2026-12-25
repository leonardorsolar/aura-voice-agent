"""Servidor do passo 8: entrega a página e repassa a conversa para a OpenAI.

A chave fica aqui, no seu computador, e nunca vai para o navegador.
Uso, dentro de new_project:  python3 src/servidor.py [pasta das páginas]
"""

import json
import os
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORTA = 8000
INSTRUCOES = "Você é a Aura. Responda em português do Brasil, em no máximo duas frases."
MAX_MENSAGENS = 20      # só as últimas vão para a LLM, para o custo não crescer sem limite
MAX_CARACTERES = 2000   # por mensagem
MAX_BYTES = 200_000     # por pedido

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = (RAIZ / (sys.argv[1] if len(sys.argv) > 1 else "src")).resolve()


def carregar_env():
    """Lê o new_project/.env (linhas NOME=valor)."""
    arquivo = RAIZ / ".env"
    if not arquivo.exists():
        return
    for linha in arquivo.read_text().splitlines():
        nome, separador, valor = linha.partition("=")
        if separador and not nome.strip().startswith("#"):
            os.environ.setdefault(nome.strip(), valor.strip().strip("\"'"))


def perguntar(historico):
    """Envia o histórico inteiro: a LLM não lembra de nada entre uma chamada e outra."""
    corpo = {
        "model": os.environ["OPENAI_MODEL"],
        "instructions": INSTRUCOES,
        "input": historico,
        "store": False,
    }
    pedido = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(corpo).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(pedido, timeout=60) as resposta:
        dados = json.load(resposta)

    # A resposta vem em blocos; juntamos os pedaços de texto.
    return "".join(
        parte["text"]
        for item in dados["output"] if item["type"] == "message"
        for parte in item["content"] if parte["type"] == "output_text"
    )


def validar(historico):
    if not isinstance(historico, list) or not historico:
        raise ValueError("histórico vazio")
    limpo = []
    for mensagem in historico[-MAX_MENSAGENS:]:
        papel, texto = mensagem["role"], mensagem["content"]
        if papel not in ("user", "assistant") or not isinstance(texto, str):
            raise ValueError("mensagem inválida")
        limpo.append({"role": papel, "content": texto[:MAX_CARACTERES]})
    return limpo


class Servidor(BaseHTTPRequestHandler):
    def responder(self, status, conteudo, tipo="application/json"):
        if tipo == "application/json":
            conteudo = json.dumps(conteudo).encode()
        self.send_response(status)
        self.send_header("Content-Type", f"{tipo}; charset=utf-8")
        self.send_header("Content-Length", str(len(conteudo)))
        self.end_headers()
        self.wfile.write(conteudo)

    def endereco_local(self):
        """Recusa pedidos feitos com outro nome de endereço."""
        return self.headers.get("Host") in (f"localhost:{PORTA}", f"127.0.0.1:{PORTA}")

    def do_GET(self):
        # Só entrega os .html que estão na pasta das páginas (nunca o .env).
        nome = self.path.split("?")[0].lstrip("/") or "index.html"
        paginas = {p.name: p for p in PAGINAS.glob("*.html")}
        if not self.endereco_local() or nome not in paginas:
            return self.responder(404, {"erro": "página não encontrada"})
        self.responder(200, paginas[nome].read_bytes(), "text/html")

    def do_POST(self):
        # Exigir JSON impede que um formulário de outro site use a sua chave.
        if (self.path != "/chat" or not self.endereco_local()
                or self.headers.get("Content-Type") != "application/json"):
            return self.responder(404, {"erro": "não encontrado"})

        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            if not 0 < tamanho <= MAX_BYTES:
                raise ValueError("tamanho inválido")
            historico = validar(json.loads(self.rfile.read(tamanho))["historico"])
        except (ValueError, KeyError, TypeError):
            return self.responder(400, {"erro": "pedido inválido"})

        if not os.environ.get("OPENAI_API_KEY") or not os.environ.get("OPENAI_MODEL"):
            return self.responder(500, {"erro": "Preencha o new_project/.env e reinicie o servidor."})

        try:
            self.responder(200, {"resposta": perguntar(historico)})
        except urllib.error.HTTPError as erro:
            # O detalhe aparece no terminal; a página recebe um aviso curto.
            print(f"OpenAI respondeu {erro.code}: {erro.read().decode(errors='replace')}")
            self.responder(502, {"erro": f"A OpenAI recusou o pedido ({erro.code}). Veja o terminal."})
        except Exception as erro:
            print(f"Falha ao chamar a OpenAI: {erro!r}")
            self.responder(502, {"erro": "Não consegui falar com a OpenAI. Veja o terminal."})


if __name__ == "__main__":
    carregar_env()
    print(f"Abra http://localhost:{PORTA}  (páginas de {PAGINAS})")
    print("Para parar: Ctrl+C")
    try:
        ThreadingHTTPServer(("127.0.0.1", PORTA), Servidor).serve_forever()
    except KeyboardInterrupt:
        pass
