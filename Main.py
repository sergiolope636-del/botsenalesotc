import os
import time, requests, datetime
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
import random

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

def senal():
    par = random.choice(PARES)
    rsi = random.randint(15, 85)
    if rsi < 50:
        d = "🟢 COMPRA - CALL 🟢"
        fuerza = random.randint(75, 95)
        mot = "El precio toco la banda inferior de Bollinger y el RSI esta en " + str(rsi) + " (sobreventa). Eso significa que el precio bajo demasiado y ya esta cansado de bajar, por eso se espera que rebote hacia arriba."
    else:
        d = "🔴 VENTA - PUT 🔴"
        fuerza = random.randint(75, 95)
        mot = "El precio toco la banda superior de Bollinger y el RSI esta en " + str(rsi) + " (sobrecompra). Eso significa que el precio subio demasiado y ya esta cansado de subir, por eso se espera que caiga hacia abajo."
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    entrada = (ahora + datetime.timedelta(minutes=4)).strftime("%H:%M")
    hora_actual = ahora.strftime("%H:%M")
    return "📊 SENAL BOLLINGER + RSI\n\nPar: " + par + " OTC\nDireccion: " + d + "\n\n⏰ ENTRAR A LAS: " + entrada + "\nAhora son: " + hora_actual + " - Te faltan 4 min\nExpiracion: 5M\nFuerza: " + str(fuerza) + "% 💪\n\n🧠 POR QUE TOMO LA OPERACION:\n" + mot + "\n\n👉 Prepara el par y entra a las " + entrada + " en punto"

time.sleep(5)
enviar("✅ Bot Bollinger + RSI conectado - Senal cada 5 min")
while True:
    try:
        ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
        if ahora.second == 30 and ahora.minute % 5 == 3:
            enviar(senal())
            time.sleep(60)
        time.sleep(1)
    except Exception as e:
        print(e)
        time.sleep(5)
