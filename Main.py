import os
import time, requests, datetime
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
import math, zlib, struct

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()
Thread(target=keep_alive, daemon=True).start()

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

ACTIVOS = [
    ("RENDER OTC", "RENDERUSDT"), ("PEPE OTC", "PEPEUSDT"),
    ("FET OTC", "FETUSDT"), ("ONDO OTC", "ONDOUSDT"),
    ("PENGU OTC", "PENGUUSDT"), ("DOGECOIN OTC", "DOGEUSDT"),
    ("Dogewifhat OTC", "WIFUSDT"), ("Cosmos OTC", "ATOMUSDT"),
    ("SUI OTC", "SUIUSDT"), ("BTC OTC", "BTCUSDT"),
    ("ETH OTC", "ETHUSDT"), ("SOL OTC", "SOLUSDT"),
    ("XRP OTC", "XRPUSDT"), ("ADA OTC", "ADAUSDT"),
    ("LINK OTC", "LINKUSDT"), ("SHIB OTC", "SHIBUSDT"),
    ("Floki OTC", "FLOKIUSDT"),
]

def enviar(m):
    try:
        url = "https://api.telegram.org/bot" + str(TOKEN) + "/sendMessage"
        requests.post(url, json={"chat_id": CHAT_ID, "text": m}, timeout=10)
        print("ENVIADO", flush=True)
    except Exception as e:
        print("Error enviar:", e, flush=True)

def enviar_foto(foto_bytes, texto):
    try:
        url = "https://api.telegram.org/bot" + str(TOKEN) + "/sendPhoto"
        r = requests.post(url, data={"chat_id": CHAT_ID, "caption": texto[:1024]},
                          files={"photo": ("grafico.png", foto_bytes)}, timeout=20)
        if not r.json().get("ok"):
            print("Foto rechazada:", r.text, flush=True)
            enviar(texto)
        print("FOTO ENVIADA", flush=True)
    except Exception as e:
        print("Error foto:", e, flush=True)
        enviar(texto)

def crear_grafico(nombre, simbolo, direccion):
    try:
        velas = None
        for base in ["https://api.binance.com", "https://api.binance.us", "https://api1.binance.com"]:
            try:
                r = requests.get(base + "/api/v3/klines?symbol=" + simbolo + "&interval=1m&limit=25", timeout=8).json()
                if isinstance(r, list) and len(r) > 20:
                    velas = r
                    break
            except Exception:
                continue
        if not velas:
            return None
        W, H = 800, 500
        fondo = (17, 24, 39)
        pix = bytearray(bytes(fondo) * W * H)
        def rect(x0, y0, x1, y1, color):
            x0, x1 = max(0, int(x0)), min(W-1, int(x1))
            y0, y1 = max(0, int(y0)), min(H-1, int(y1))
            if x1 < x0: x0, x1 = x1, x0
            if y1 < y0: y0, y1 = y1, y0
            fila = bytes(color) * (x1 - x0 + 1)
            for y in range(y0, y1 + 1):
                i = (y * W + x0) * 3
                pix[i:i+len(fila)] = fila
        minimo = min(float(x[3]) for x in velas)
        maximo = max(float(x[2]) for x in velas)
        margen = (maximo - minimo) * 0.15 if maximo > minimo else maximo * 0.01
        minimo -= margen; maximo += margen
        def Y(precio):
            return 40 + (maximo - precio) / (maximo - minimo) * (H - 90)
        for i in range(6):
            y = 40 + i * (H - 90) // 5
            rect(20, y, W-20, y, (45, 55, 72))
        verde = (22, 199, 132); rojo = (234, 57, 67)
        ancho = (W - 60) / len(velas)
        for i, x in enumerate(velas):
            apertura, alto, bajo, cierre = float(x[1]), float(x[2]), float(x[3]), float(x[4])
            color = verde if cierre >= apertura else rojo
            cx = 30 + i * ancho + ancho / 2
            rect(cx-1, Y(alto), cx+1, Y(bajo), color)
            y1, y2 = Y(max(apertura, cierre)), Y(min(apertura, cierre))
            if y2 - y1 < 4: y2 = y1 + 4
            rect(cx - ancho*0.32, y1, cx + ancho*0.32, y2, color)
        color_flecha = verde if direccion == "COMPRA" else rojo
        rect(0, 0, W-1, 14, color_flecha)
        rect(0, H-15, W-1, H-1, color_flecha)
        crudo = b"".join(b"\x00" + bytes(pix[y*W*3:(y+1)*W*3]) for y in range(H))
        def bloque(tipo, datos):
            return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos) & 0xffffffff)
        png = (b"\x89PNG\r\n\x1a\n"
               + bloque(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + bloque(b"IDAT", zlib.compress(crudo))
               + bloque(b"IEND", b""))
        return png
    except Exception as e:
        print("Error grafico:", e, flush=True)
        return None

def get_datos_binance(simbolo):
    for base in ["https://api.binance.com", "https://api.binance.us", "https://api1.binance.com"]:
        try:
            url = base + "/api/v3/klines?symbol=" + simbolo + "&interval=1m&limit=50"
            r = requests.get(url, timeout=8).json()
            if isinstance(r, list) and len(r) > 20:
                return [float(x[4]) for x in r]
        except Exception:
            continue
    return None

def rsi_calc(precios, periodo=14):
    gains=[]; losses=[]
    for i in range(1, len(precios)):
        diff = precios[i] - precios[i-1]
        gains.append(diff if diff>=0 else 0)
        losses.append(-diff if diff<0 else 0)
    avg_gain = sum(gains[-periodo:]) / periodo
    avg_loss = sum(losses[-periodo:]) / periodo
    if avg_loss == 0: return 100
    if avg_gain == 0: return 0
    return 100 - (100 / (1 + avg_gain / avg_loss))

def analizar(activo):
    try:
        nombre, simbolo = activo
        precios = get_datos_binance(simbolo)
        if not precios: return None
        precio = precios[-1]
        ultimos20 = precios[-20:]
        sma = sum(ultimos20)/20
        desv = math.sqrt(sum((x-sma)**2 for x in ultimos20)/20)
        banda_sup = sma + 2*desv
        banda_inf = sma - 2*desv
        ancho = banda_sup - banda_inf
        posicion = (precio - banda_inf) / ancho if ancho > 0 else 0.5
        return {"par": nombre, "simbolo": simbolo, "precio": precio, "rsi": round(rsi_calc(precios),1),
                "posicion": round(posicion,3)}
    except Exception as e:
        print("Error analizar", e, flush=True)
        return None

def senal():
    analizados=[]
    for a in ACTIVOS:
        d = analizar(a)
        if d: analizados.append(d)
        time.sleep(0.2)
    print("Analizados:", len(analizados), "de", len(ACTIVOS), flush=True)
    if not analizados:
        return "⚠️ No pude conectar ahora, reintentando en 5 minutos."
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    hora_actual = ahora.strftime("%I:%M:%S %p")
    candidatos = []
    for d in analizados:
        if d["rsi"] <= 35 and d["posicion"] <= 0.15:
            candidatos.append({**d, "direccion": "COMPRA",
                               "fuerza": round((35 - d["rsi"]) + (0.15 - d["posicion"]) * 100)})
        elif d["rsi"] >= 65 and d["posicion"] >= 0.85:
            candidatos.append({**d, "direccion": "VENTA",
                               "fuerza": round((d["rsi"] - 65) + (d["posicion"] - 0.85) * 100)})
    if not candidatos:
        return f"⏳ SIN ENTRADA - ESPERAR\n\nAnalice {len(analizados)} criptos y ninguna dio con la estrategia.\n\nAhora son: {hora_actual}\nVuelvo a analizar en 5 minutos. No entres en nada."
    candidatos.sort(key=lambda x: x["fuerza"], reverse=True)
    mejor = candidatos[0]
    par = mejor["par"]; par_base = par.replace(" OTC","")
    rsi = mejor["rsi"]; precio = mejor["precio"]
    fuerza_pct = min(100, 50 + mejor["fuerza"])
    barra = "█" * round(fuerza_pct/10) + "░" * (10 - round(fuerza_pct/10))
    nivel = "MUY FUERTE 💪" if fuerza_pct >= 85 else "FUERTE" if fuerza_pct >= 70 else "NORMAL"
    entrada_dt = (ahora + datetime.timedelta(minutes=3)).replace(second=0, microsecond=0)
    entrada = entrada_dt.strftime("%I:%M %p")
    direccion = "🟢 COMPRA - LONG 🟢" if mejor["direccion"] == "COMPRA" else "🔴 VENTA - SHORT 🔴"
    mot = f"Normal, sin invertir: Binance dice {mejor['direccion']} con RSI {rsi} en zona extrema, buscando rebote."
    texto = f"📊 SENAL NORMAL - OTC 1M\n\nPar: {par}\nTipo: 🔴 OTC - En Exnova buscalo como {par}\nDireccion: {direccion}\nFuerza de la senal: {fuerza_pct}% - {nivel}\n{barra}\n\n⏰ ENTRAR A LAS: {entrada} EN PUNTO\nAhora son: {hora_actual}\nExpiracion: 1M - 1 MINUTO\nPrecio en Binance: {precio}\nRSI en Binance: {rsi}\nCriptos que dieron: {len(candidatos)} de {len(analizados)} analizadas\n\n🧠 POR QUE:\n{mot}\n\n👉 En Exnova busca {par_base} OTC a las {entrada} en punto. Velas 1M y operacion 1M."
    foto = crear_grafico(par, mejor["simbolo"], mejor["direccion"])
    return (foto, texto) if foto else texto

def enviar_senal():
    resultado = senal()
    if isinstance(resultado, tuple):
        enviar_foto(resultado[0], resultado[1])
    else:
        enviar(resultado)

time.sleep(5)
enviar("✅ Bot V25 - Normal sin invertir, 17 criptos confirmadas, demo")
print("Bot iniciado", flush=True)
time.sleep(10)
enviar_senal()
while True:
    try:
        print("Esperando 5 min...", flush=True)
        time.sleep(300)
        enviar_senal()
    except Exception as e:
        print(e, flush=True)
        time.sleep(10)
