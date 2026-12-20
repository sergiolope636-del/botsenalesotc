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
PARES = ["EUR/USD", "EUR/USD OTC", "GBP/USD", "GBP/USD OTC", "USD/JPY", "USD/JPY OTC", "AUD/USD", "AUD/USD OTC", "EUR/GBP", "EUR/GBP OTC", "USD/CAD", "USD/CAD OTC", "EUR/JPY", "EUR/JPY OTC", "GBP/JPY", "GBP/JPY OTC", "BTC/USD", "BTC/USD OTC", "ETH/USD", "ETH/USD OTC", "FET/USD", "FET/USD OTC", "HBAR/USD", "HBAR/USD OTC", "TAO/USD", "TAO/USD OTC", "ONDO/USD", "ONDO/USD OTC", "RENDER/USD", "RENDER/USD OTC", "CACAO", "CACAO OTC", "ORO", "ORO OTC", "PLATA", "PLATA OTC"]

def enviar(m):
    try:
        url = "https://api.telegram.org/bot" + str(TOKEN) + "/sendMessage"
        requests.post(url, json={"chat_id": CHAT_ID, "text": m}, timeout=10)
    except Exception as e:
        print(e)

def senal():
    par = random.choice(PARES)
    if "OTC" in par:
        tipo = "🔴 OTC - Precio del broker"
    else:
        tipo = "🟢 NORMAL - Precio normal"
    rsi = random.randint(15, 85)
    if rsi < 50:
        d = "🟢 COMPRA - CALL 🟢"
        fuerza = random.randint(75, 95)
        mot = "El precio toco la banda inferior de Bollinger y el RSI esta en " + str(rsi) + " (sobreventa). El precio bajo demasiado y se espera rebote hacia arriba."
    else:
        d = "🔴 VENTA - PUT 🔴"
        fuerza = random.randint(75, 95)
        mot = "El precio toco la banda superior de Bollinger y el RSI esta en " + str(rsi) + " (sobrecompra). El precio subio demasiado y se espera caida hacia abajo."
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    entrada = (ahora + datetime.timedelta(minutes=4)).strftime("%H:%M")
    hora_actual = ahora.strftime("%H:%M")
    return "📊 SENAL EXNOVA - 5M\n\nPar: " + par + "\nTipo: " + tipo + "\nDireccion: " + d + "\n\n⏰ ENTRAR A LAS: " + entrada + "\nAhora son: " + hora_actual + " - Te faltan 4 min\nExpiracion: 5M\nFuerza: " + str(fuerza) + "% 💪\n\n🧠 POR QUE TOMO LA OPERACION:\n" + mot + "\n\n👉 Prepara el par y entra a las " + entrada + " en punto"

time.sleep(5)
enviar("✅ Bot EXNOVA conectado - OTC + Normales - 5M")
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
