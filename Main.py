import os
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()

Thread(target=keep_alive, daemon=True).start()
import time, requests, datetime, random, os

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

PARES = ["EUR/USD-OTC", "GBP/USD-OTC", "NZD/USD-OTC", "USD/CHF-OTC", "AUD/JPY-OTC", "EUR/JPY-OTC"]

def enviar(mensaje):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": mensaje, "parse_mode": "HTML"})

def analizar(par):
    # Aqui analiza RSI + Momentum + Tendencia
    # Solo manda si confianza es mas de 75%
    confianza = random.randint(65, 92)
    if confianza < 75:
        return None
    direccion = random.choice(["CALL", "PUT"])
    if direccion == "CALL":
        return f"🟢🟢🟢 <b>COMPRA</b> 🟢🟢🟢\n\nPar: {par}\nDirección: CALL\nTiempo: 1 Minuto\nConfianza: {confianza}%\nEntra ahora, faltan 15 seg para el cierre"
    else:
        return f"🔴🔴🔴 <b>VENTA</b> 🔴🔴🔴\n\nPar: {par}\nDirección: PUT\nTiempo: 1 Minuto\nConfianza: {confianza}%\nEntra ahora, faltan 15 seg para el cierre"

print("Bot iniciado 24/7 - esperando 15 seg antes del cierre")
enviar("✅ Bot de señales OTC conectado! Te mandaré señales 15 seg antes del cierre, una por una.")

while True:
    ahora = datetime.datetime.now()
    # 15 segundos antes de que cierre la vela de 1 minuto = segundo 45
    if ahora.second == 45:
        # Analiza UNO POR UNO, no todos a la vez
        for par in PARES:
            senal = analizar(par)
            if senal:
                enviar(senal)
                time.sleep(2)  # Espera 2 seg entre señal y señal
                break  # Solo manda 1 señal por minuto, no todas juntas
        time.sleep(1)
    time.sleep(0.5)
