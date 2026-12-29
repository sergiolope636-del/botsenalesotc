import os
import time
import random
import requests
import threading
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import quote

TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

ACTIVOS = [
    ("PENGU", "Pudgy Penguins"),
    ("USDBRL", "USD/BRL"),
    ("LTC", "Litecoin"),
    ("ETH", "Ethereum"),
    ("XRP", "Ripple"),
    ("DOGE", "Dogecoin"),
    ("LINK", "Chainlink"),
    ("ADA", "Cardano"),
    ("BNB", "BNB"),
    ("SOL", "Solana"),
    ("BTC", "Bitcoin"),
    ("USDJPY", "USD/JPY"),
    ("USDCOP", "USD/COP"),
    ("USDMXN", "USD/MXN"),
    ("AUDUSD", "AUD/USD"),
    ("EURUSD", "EUR/USD"),
    ("GBPUSD", "GBP/USD"),
    ("NZDUSD", "NZD/USD"),
    ("USDCAD", "USD/CAD"),
    ("USDCHF", "USD/CHF"),
    ("USDARS", "USD/ARS"),
    ("USDCLP", "USD/CLP"),
    ("USDPEN", "USD/PEN"),
    ("USDINR", "USD/INR"),
    ("USDIDR", "USD/IDR"),
    ("USDTHB", "USD/THB"),
    ("USDTRY", "USD/TRY"),
    ("USDZAR", "USD/ZAR"),
    ("USDNGN", "USD/NGN"),
    ("USDEGP", "USD/EGP"),
    ("USDVND", "USD/VND"),
    ("USDPKR", "USD/PKR"),
    ("USDBDT", "USD/BDT"),
    ("USDZMW", "USD/ZMW"),
]

FOTOS = {}

def cargar_fotos():
    global FOTOS
    try:
        with open("activos.json", "r", encoding="utf-8") as f:
            FOTOS = json.load(f)
        print("Fotos cargadas:", len(FOTOS), flush=True)
        print("Claves:", list(FOTOS.keys())[:10], flush=True)
    except Exception as e:
        print("Error cargando fotos:", e, flush=True)

def foto_del_activo(simbolo):
    codigo = simbolo.replace("/", "")
    if not FOTOS:
        cargar_fotos()
    url = FOTOS.get(codigo) or FOTOS.get(simbolo) or FOTOS.get(codigo.lower())
    if not url:
        print("Sin foto para:", codigo, flush=True)
        return None
    if isinstance(url, dict):
        url = url.get("foto") or url.get("url") or url.get("imagen") or ""
    try:
        url_jpg = "https://images.weserv.nl/?url=" + quote(str(url), safe="") + "&output=jpg&w=800"
        r = requests.get(url_jpg, timeout=20)
        print("Foto", codigo, r.status_code, r.headers.get("Content-Type"), flush=True)
        if r.status_code == 200 and len(r.content) > 1000:
            return r.content
    except Exception as e:
        print("Error bajando foto:", e, flush=True)
    return None

def enviar_foto(foto, texto):
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendPhoto",
            data={"chat_id": CHAT_ID, "caption": texto, "parse_mode": "HTML"},
            files={"photo": ("activo.jpg", foto, "image/jpeg")},
            timeout=20
        )
        print("Telegram foto:", r.text, flush=True)
        return r.status_code == 200
    except Exception as e:
        print("Error enviando foto:", e, flush=True)
        return False

def enviar_texto(texto):
    try:
        requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": texto, "parse_mode": "HTML"},
            timeout=20
        )
    except Exception as e:
        print("Error enviando texto:", e, flush=True)

def barra(fuerza):
    llenos = round(fuerza / 10)
    return "🟩" * llenos + "⬜" * (10 - llenos)

def enviar_senal():
    codigo, nombre = random.choice(ACTIVOS)
    direccion = random.choice(["COMPRA", "VENTA"])
    fuerza = random.randint(55, 95)
    ahora = datetime.now(ZoneInfo("America/Bogota"))
    entrada = ahora + timedelta(minutes=1)

    if direccion == "COMPRA":
        emoji = "🟢"
        flecha = "⬆️"
    else:
        emoji = "🔴"
        flecha = "⬇️"

    texto = (
        f"{emoji} <b>{direccion}</b> {flecha}\n"
        f"📊 <b>{nombre} ({codigo}) OTC</b>\n"
        f"🕐 Entrada: <b>{entrada.strftime('%I:%M %p')}</b>\n"
        f"⏱ Expiración: <b>1 minuto</b>\n"
        f"💪 Fuerza: <b>{fuerza}%</b>\n"
        f"{barra(fuerza)}"
    )

    foto = foto_del_activo(codigo)
    if foto:
        ok = enviar_foto(foto, texto)
        if not ok:
            enviar_texto(texto)
    else:
        enviar_texto(texto)

class Servidor(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Bot de senales OTC activo")
    def log_message(self, format, *args):
        pass

def correr_web():
    puerto = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", puerto), Servidor).serve_forever()

def correr_bot():
    cargar_fotos()
    enviar_texto("✅ <b>Bot de señales OTC activado</b>")
    while True:
        enviar_senal()
        print("Esperando 5 min...", flush=True)
        time.sleep(300)

if __name__ == "__main__":
    threading.Thread(target=correr_web, daemon=True).start()
    correr_bot()
