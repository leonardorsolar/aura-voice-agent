"""Servidor da Riley: usa o servidor.py sem alterá-lo, trocando só o que é diferente.

Uso, dentro de new_project:  python3 src/servidor_riley.py
Depois abra http://localhost:8001
"""

import sys
import threading
from urllib.parse import unquote

sys.dont_write_bytecode = True  # não cria a pasta __pycache__ ao importar

import servidor

servidor.PORTA = 8001  # assim pode rodar junto com o servidor.py (porta 8000)
INSTRUCOES = (
    "Você é {nome}, da recepção médica da clínica Juniper Health, em uma ligação telefônica. "
    "Responda em português do Brasil, em no máximo duas frases curtas, sem listas nem símbolos. "
    "Você não tem acesso à agenda nem aos cadastros: nunca diga que marcou, confirmou ou cancelou "
    "uma consulta, e não invente horários, preços ou nomes de médicos. Não dê diagnóstico nem "
    "indique remédio. Em caso de emergência, peça para ligar para o SAMU, no 192."
)


trava = threading.Lock()  # as instruções são globais: um pedido de cada vez


class Riley(servidor.Servidor):
    def do_GET(self):
        if self.path.split("?")[0] == "/":
            self.path = "/call.html"  # aqui a página inicial é a da ligação
        super().do_GET()

    def do_POST(self):
        # A página informa o nome da voz escolhida. Só letras, números, espaço e hífen passam.
        recebido = unquote(self.headers.get("X-Nome", ""))
        nome = "".join(c for c in recebido if c.isalnum() or c in " -")[:40].strip()
        with trava:
            servidor.INSTRUCOES = INSTRUCOES.format(nome=nome or "Atendente")
            super().do_POST()


if __name__ == "__main__":
    servidor.carregar_env()
    print(f"Abra http://localhost:{servidor.PORTA}")
    print("Para parar: Ctrl+C")
    try:
        servidor.ThreadingHTTPServer(("127.0.0.1", servidor.PORTA), Riley).serve_forever()
    except KeyboardInterrupt:
        pass
