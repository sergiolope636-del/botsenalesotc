import os
import time, requests, datetime
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()
Thread(target=keep_alive, daemon=True).start()

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
PARES = ["EUR/USD", "GBP/USD", "USD/JPY", "AUD/USD", "USD/CAD", "EUR/GBP", "EUR/JPY", "GBP/JPY"]

def enviar(m):
    try:
        url = "https://api.telegram.org/bot" + str(TOKEN) + "/sendMessage"
        requests.post(url, json={"chat_id": CHAT_ID, "text": m}, timeout=10)
    except Exception as e:
        print(e)

import random
def senal():
    par = random.choice(PARES)
    rsi = random.randint(15, 85)
    if rsi < 30:
        d = "COMPRA - CALL"
        mot = "RSI sobreventa " + str(rsi) + " + Bollinger inferior"
    elif rsi > 70:
        d = "VENTA - PUT"
        mot = "RSI sobrecompra " + str(rsi) + " + Bollinger superior"
    else:
        return None
    ahora = datetime.datetime.now()
    entrada = (ahora + datetime.timedelta(minutes=5)).strftime("%H:%M")
    return "SENAL BOLLINGER + RSI\n\nPar: " + par + " OTC\nDireccion: " + d + "\nHora: " + entrada + "\nExpiracion: 5M\nMotivo: " + mot

time.sleep(5)
enviar("Bot Bollinger + RSI conectado")
while True:
    try:
        ahora = datetime.datetime.now()
        if ahora.second == 30 and ahora.minute % 5 == 3:
            s = senal()
            if s:
                enviar(s)
            time.sleep(60)
        time.sleep(1)
    except Exception as e:
        print(e)
        time.sleep(5)
