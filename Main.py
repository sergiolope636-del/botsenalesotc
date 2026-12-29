import os
import time
import random
import requests
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from flask import Flask
import threading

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
        r = requests.get(
            "https://botsenalesotc.onrender.com/activos.json",
            timeout=15
        )
        if r.status_code == 200:
            FOTOS = r.json()
            print("Fotos cargadas:", len(FOTOS))
    except Exception as e:
        print("Error cargando fotos:", e)

def foto_del_activo(simbolo):
    codigo = simbolo.replace("/", "")
    if not FOTOS:
        cargar_fotos()
    url = FOTOS.get(codigo)
    if not url:
        return None
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200:
            return r.content
    except Exception as e:
        print("Error bajando foto:", e)
    return None

def enviar_foto(foto, texto):
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendPhoto",
            data={"chat_id": CHAT_ID, "caption": texto, "parse_mode": "HTML"},
            files={"photo": ("activo.jpg", foto)},
            timeout=20
        )
        return r.status_code == 200
    except Exception as e:
        print("Error enviando foto:", e)
        return False

def enviar_texto(texto):
    try:
        requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": texto, "parse_mode": "HTML"},
            timeout=20
        )
    except Exception as e:
        print("Error enviando texto:", e)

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

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot de señales OTC activo"

def correr_web():
    puerto = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=puerto)

def correr_bot():
    cargar_fotos()
    enviar_texto("✅ <b>Bot de señales OTC activado</b>")
    while True:
        enviar_senal()
        time.sleep(300)

if __name__ == "__main__":
    threading.Thread(target=correr_web, daemon=True).start()
    correr_bot()
