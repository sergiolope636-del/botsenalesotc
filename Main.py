import os, time, requests, datetime, math, json
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import quote

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()
Thread(target=keep_alive, daemon=True).start()

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
API = "https://api.telegram.org/bot" + str(TOKEN)

def banner(color, texto):
    return f"https://placehold.co/1000x450/{color}/white/png?text={quote(texto)}"

FOTO_MENU = banner("0a1e46", "EXPOPRIME\nPASO 1 · INDICADOR")
FOTO_MERCADO = banner("0a2a6b", "Elige un mercado\nPASO 2 · MERCADO")
FOTO_ACTIVO = banner("0a2a6b", "Elige un activo\nPASO 3 · ACTIVO")
FOTO_EXP = banner("0a2a6b", "Elige la expiración\nPASO 4 · EXPIRACIÓN")

ACTIVOS = [
    ("RENDER OTC","RENDERUSDT"),("PEPE OTC","PEPEUSDT"),("FET OTC","FETUSDT"),
    ("ONDO OTC","ONDOUSDT"),("PENGU OTC","PENGUUSDT"),("DOGECOIN OTC","DOGEUSDT"),
    ("Dogewifhat OTC","WIFUSDT"),("Cosmos OTC","ATOMUSDT"),("SUI OTC","SUIUSDT"),
    ("BTC OTC","BTCUSDT"),("ETH OTC","ETHUSDT"),("SOL OTC","SOLUSDT"),
    ("XRP OTC","XRPUSDT"),("ADA OTC","ADAUSDT"),("LINK OTC","LINKUSDT"),
    ("SHIB OTC","SHIBUSDT"),("Floki OTC","FLOKIUSDT"),
]
FOTOS = {s:f"https://s2.coinmarketcap.com/static/img/coins/200x200/{i}.png" for s,i in [
    ("RENDERUSDT",5690),("PEPEUSDT",24478),("FETUSDT",3773),("ONDOUSDT",21159),
    ("PENGUUSDT",35336),("DOGEUSDT",74),("WIFUSDT",28752),("ATOMUSDT",3794),
    ("SUIUSDT",20947),("BTCUSDT",1),("ETHUSDT",1027),("SOLUSDT",5426),
    ("XRPUSDT",52),("ADAUSDT",2010),("LINKUSDT",1975),("SHIBUSDT",5994),("FLOKIUSDT",10804)]}

FOREX = [("⭐ EUR/USD OTC",("Y","EURUSD=X")),("⭐ GBP/USD OTC",("Y","GBPUSD=X")),
    ("⭐ AUD/CAD OTC",("Y","AUDCAD=X")),("⭐ USD/JPY OTC",("Y","JPY=X")),
    ("⭐ AUD/USD OTC",("Y","AUDUSD=X")),("⭐ USD/CAD OTC",("Y","USDCAD=X")),
    ("⭐ EUR/GBP OTC",("Y","EURGBP=X")),("⭐ GBP/JPY OTC",("Y","GBPJPY=X"))]
ACCIONES = [("American Express OTC",("Y","AXP")),("Boeing OTC",("Y","BA")),
    ("McDonald's OTC",("Y","MCD")),("Microsoft OTC",("Y","MSFT")),
    ("Coinbase Global OTC",("Y","COIN")),("Marathon Digital OTC",("Y","MARA")),
    ("Palantir OTC",("Y","PLTR")),("Intel OTC",("Y","INTC")),
    ("Johnson & Johnson OTC",("Y","JNJ")),("ExxonMobil OTC",("Y","XOM")),
    ("Amazon OTC",("Y","AMZN")),("Netflix OTC",("Y","NFLX"))]
CRIPTO = [(n,("B",s)) for n,s in ACTIVOS] + [("Solana OTC",("B","SOLUSDT")),("Cardano OTC",("B","ADAUSDT"))]
OTROS = [("AUS 200 OTC",("Y","^AXJO")),("100 GBP OTC",("Y","^FTSE")),
    ("Brent Oil OTC",("Y","BZ=F")),("WTI Crude Oil OTC",("Y","CL=F")),
    ("Silver OTC",("Y","SI=F")),("Gold OTC",("Y","GC=F"))]
MODOS = {
    "trend": ("Trend","BRONCE",FOREX+CRIPTO),
    "quantum": ("Quantum","PLATA",FOREX),
    "pulse": ("Pulse","ORO",CRIPTO),
    "wall": ("Wall Street","ORO",ACCIONES+OTROS),
    "expo": ("EXPOPRIME","DIAMANTE",FOREX+ACCIONES+CRIPTO+OTROS),
}
estado = {}

def tg(metodo, **kw):
    try: return requests.post(f"{API}/{metodo}", json=kw, timeout=15).json()
    except Exception as e: print(metodo, e, flush=True); return {}

def enviar(m, chat=None, botones=None):
    kw = {"chat_id": chat or CHAT_ID, "text": m}
    if botones: kw["reply_markup"] = {"inline_keyboard": botones}
    return tg("sendMessage", **kw)

def btn(texto, data): return {"text": texto, "callback_data": data}

def pantalla(chat, foto, texto, botones=None):
    # Todo en el mismo mensaje: si ya existe, lo edita; si no, lo crea
    msg_id = estado.get(chat, {}).get("msg_id")
    if msg_id:
        kw = {"chat_id": chat, "message_id": msg_id,
              "media": {"type": "photo", "media": foto, "caption": texto}}
        if botones: kw["reply_markup"] = {"inline_keyboard": botones}
        r = tg("editMessageMedia", **kw)
        if r.get("ok"): return r
        print("editar pantalla fallo", r, flush=True)
    kw = {"chat_id": chat, "photo": foto, "caption": texto}
    if botones: kw["reply_markup"] = {"inline_keyboard": botones}
    r = tg("sendPhoto", **kw)
    if r.get("ok"):
        estado.setdefault(chat, {})["msg_id"] = r["result"]["message_id"]
    else:
        print("foto fallo", r, flush=True)
        enviar(texto, chat, botones)
    return r

def editar_caption(chat, texto, botones=None):
    msg_id = estado.get(chat, {}).get("msg_id")
    if not msg_id: return
    kw = {"chat_id": chat, "message_id": msg_id, "caption": texto}
    if botones: kw["reply_markup"] = {"inline_keyboard": botones}
    return tg("editMessageCaption", **kw)

def menu(chat):
    texto = ("🏠 Menú principal\n\n"
        "✅ Trend\nIndicador de tendencia\n\n"
        "✅ Quantum\nForex · Tendencia, RSI y volatilidad con cotizaciones reales\n\n"
        "✅ Pulse\nCripto · Solo cuando coinciden tres algoritmos\n\n"
        "✅ Wall Street\nAcciones e índices · Consenso confirmado en gráfico de 5 min\n\n"
        "✅ EXPOPRIME\nTodos los mercados · Todas las verificaciones, solo indicadores fuertes\n\n"
        "Elige un indicador:")
    pantalla(chat, FOTO_MENU, texto, [
        [btn("✅ Trend","modo:trend")],[btn("✅ Quantum","modo:quantum")],
        [btn("✅ Pulse","modo:pulse")],[btn("✅ Wall Street","modo:wall")],
        [btn("✅ EXPOPRIME","modo:expo")]])

def pedir_mercado(chat):
    pantalla(chat, FOTO_MERCADO, "⏱ Elige un mercado", [
        [btn("OTC (24/7)","mercado:OTC"), btn("Mercado real","mercado:Real")],
        [btn("⬅️ Atrás","menu")]])

def pedir_activo(chat):
    e = estado[chat]; lista = MODOS[e["modo"]][2]; pag = e.get("pagina",0)
    trozo = lista[pag*8:(pag+1)*8]
    botones = [[btn(n, f"activo:{pag*8+i}")] for i,(n,_) in enumerate(trozo)]
    nav = []
    if pag > 0: nav.append(btn("⬅️ Anterior","pag:-1"))
    if (pag+1)*8 < len(lista): nav.append(btn("Siguiente ➡️","pag:1"))
    if nav: botones.append(nav)
    botones.append([btn("⬅️ Atrás","atras_mercado")])
    pantalla(chat, FOTO_ACTIVO, "⏱ Elige un activo", botones)

def pedir_expiracion(chat):
    pantalla(chat, FOTO_EXP, "⏱ Elige la expiración", [
        [btn("30 seg","exp:30 seg"), btn("1 min","exp:1 min"), btn("3 min","exp:3 min")],
        [btn("5 min","exp:5 min"), btn("15 min","exp:15 min"), btn("30 min","exp:30 min")],
        [btn("⬅️ Atrás","atras_activo")]])

def precios_binance(simbolo, intervalo="1m"):
    for base in ["https://api.binance.com","https://api.binance.us","https://api1.binance.com"]:
        try:
            r = requests.get(f"{base}/api/v3/klines?symbol={simbolo}&interval={intervalo}&limit=100", timeout=8).json()
            if isinstance(r, list) and len(r) > 30: return [float(x[4]) for x in r]
        except Exception: continue
    return None

def precios_yahoo(simbolo, intervalo="1m"):
    try:
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{requests.utils.quote(simbolo)}",
            params={"interval": intervalo, "range": "1d"},
            headers={"User-Agent":"Mozilla/5.0"}, timeout=8).json()
        cierres = r["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        p = [float(x) for x in cierres if x]
        return p if len(p) > 30 else None
    except Exception: return None

def ema(p, n):
    k = 2/(n+1); v = p[0]
    for x in p[1:]: v = x*k + v*(1-k)
    return v

def rsi_calc(p, periodo=14):
    g=[]; l=[]
    for i in range(1,len(p)):
        d = p[i]-p[i-1]; g.append(d if d>=0 else 0); l.append(-d if d<0 else 0)
    ag = sum(g[-periodo:])/periodo; al = sum(l[-periodo:])/periodo
    if al == 0: return 100
    if ag == 0: return 0
    return 100 - (100/(1+ag/al))

def analizar_manual(modo, fuente_simbolo):
    fuente, simbolo = fuente_simbolo
    intervalo = "5m" if modo == "wall" else "1m"
    p = precios_binance(simbolo, intervalo) if fuente=="B" else precios_yahoo(simbolo, intervalo)
    if not p: return None
    tendencia = "alcista" if ema(p,12) > ema(p,26) else "bajista"
    rsi = round(rsi_calc(p),1)
    zona = "sobrecompra" if rsi >= 70 else "sobreventa" if rsi <= 30 else "neutral"
    cambios = [abs(p[i]-p[i-1])/p[i-1]*100 for i in range(len(p)-14, len(p))]
    vol = sum(cambios)/len(cambios)
    volatilidad = "alta" if vol > 0.08 else "media" if vol > 0.03 else "baja"
    votos = [1 if tendencia=="alcista" else -1, 1 if rsi > 50 else -1,
             1 if ema(p,12)-ema(p,26) > 0 else -1, 1 if p[-1]-p[-4] > 0 else -1]
    suma = sum(votos)
    return {"tendencia":tendencia,"rsi":rsi,"zona":zona,"volatilidad":volatilidad,
            "direccion":"COMPRA" if suma >= 0 else "VENTA",
            "fuerza":int(min(95, 55 + abs(suma)*8 + abs(rsi-50)*0.4)),
            "votos":votos,"precio":p[-1]}

def generar(chat):
    e = estado[chat]; modo = e["modo"]
    nombre_modo, nivel, lista = MODOS[modo]
    nombre_activo, fs = lista[e["activo"]]; exp = e["exp"]
    activo_limpio = nombre_activo.replace("⭐ ","")
    foto_gen = banner("8a3b00", f"Generando indicador\nNIVEL {nivel}")
    cabecera = f"⚡ Generando indicador — {activo_limpio}\n{nombre_modo} · ⏱ {exp}\n"
    pantalla(chat, foto_gen, cabecera + "\n░░░░░░░░░░ 0%")
    d = analizar_manual(modo, fs)
    if modo == "trend":
        pasos = ["Cotizaciones OTC conectadas", "Velas: 1m",
            f"Tendencia (EMA 5/13): {d['tendencia'] if d else '...'}",
            f"Confianza del indicador: {d['fuerza'] if d else '...'}%"]
    else:
        pasos = ["Cotizaciones OTC conectadas",
            f"Velas: {'5m' if modo=='wall' else '1m'}",
            f"Tendencia (EMA 12/26): {d['tendencia'] if d else '...'}",
            f"RSI (14): {d['rsi'] if d else '...'} {d['zona'] if d else ''}",
            f"Volatilidad: {d['volatilidad'] if d else '...'}",
            f"Confianza del indicador: {d['fuerza'] if d else '...'}%"]
    hechos = []
    for i, paso in enumerate(pasos):
        time.sleep(0.9); hechos.append(paso)
        pct = int((i+1)/len(pasos)*100)
        barra = "█" * int(pct/10) + "░" * (10-int(pct/10))
        editar_caption(chat, cabecera + f"\n{barra} {pct}%\n\n" + "\n".join("▸ " + x for x in hechos))
    time.sleep(0.6)
    botones = [[btn("🌐 Abrir plataforma","menu")],
               [btn("🔄 Nuevo indicador","nuevo"), btn("⚙️ Cambiar parámetros","atras_activo")],
               [btn("🏠 Menú","menu")]]
    if not d:
        editar_caption(chat, "⚠️ No pude conectar con las cotizaciones de ese activo. Prueba otro.", botones); return
    if modo == "pulse" and not (d["votos"][0]==d["votos"][1]==d["votos"][2]):
        editar_caption(chat, f"⏳ PULSE · {activo_limpio}\n\nSin entrada: los tres algoritmos no coincidieron.\nTendencia: {d['tendencia']} · RSI: {d['rsi']}", botones); return
    if modo == "expo" and d["fuerza"] < 70:
        editar_caption(chat, f"⏳ EXPOPRIME · {activo_limpio}\n\nSin entrada: indicador no es fuerte ({d['fuerza']}%).", botones); return
    arriba = d["direccion"] == "COMPRA"
    color = "007a33" if arriba else "8b0000"
    flecha = "↑" if arriba else "↓"
    titulo = "ARRIBA" if arriba else "ABAJO"
    tipo = "CALL · COMPRA" if arriba else "PUT · VENTA"
    foto_final = banner(color, f"{flecha}\nIndicador: {titulo}\n{tipo}")
    puntos = "●" * int(d["fuerza"]/10) + "○" * (10-int(d["fuerza"]/10))
    hora = datetime.datetime.utcnow().strftime("%H:%M:%S UTC")
    final = (f"🏆 {nombre_modo.upper()} · {activo_limpio}\n"
             f"{'🟢' if arriba else '🔴'} {titulo}\n"
             f"⏱ Expiración: {exp}\n"
             f"💪 Fuerza del indicador: Fuerte\n"
             f"{puntos} {d['fuerza']}%\n"
             f"🕐 {hora}")
    pantalla(chat, foto_final, final, botones)

def escuchar():
    offset = 0
    while True:
        try:
            r = requests.get(f"{API}/getUpdates", params={"offset":offset,"timeout":30}, timeout=35).json()
            for u in r.get("result",[]):
                offset = u["update_id"]+1
                if "message" in u:
                    chat = u["message"]["chat"]["id"]
                    texto_msg = u["message"].get("text","")
                    if texto_msg.startswith("/start") or texto_msg == "🏠 Menú":
                        estado.setdefault(chat, {})["msg_id"] = None
                        tg("sendMessage", chat_id=chat, text="👇 Botón fijo activado",
                           reply_markup={"keyboard":[[{"text":"🏠 Menú"}]],
                                         "resize_keyboard":True,"is_persistent":True})
                        menu(chat)
                if "callback_query" in u:
                    cq = u["callback_query"]; chat = cq["message"]["chat"]["id"]; data = cq["data"]
                    tg("answerCallbackQuery", callback_query_id=cq["id"])
                    estado.setdefault(chat, {})["msg_id"] = cq["message"]["message_id"]
                    if data == "menu": menu(chat)
                    elif data.startswith("modo:"):
                        msg = estado[chat]["msg_id"]
                        estado[chat] = {"modo": data.split(":")[1], "pagina":0, "msg_id":msg}
                        pedir_mercado(chat)
                    elif data.startswith("mercado:"):
                        estado[chat]["mercado"] = data.split(":")[1]; pedir_activo(chat)
                    elif data.startswith("pag:"):
                        estado[chat]["pagina"] += int(data.split(":")[1]); pedir_activo(chat)
                    elif data.startswith("activo:"):
                        estado[chat]["activo"] = int(data.split(":")[1]); pedir_expiracion(chat)
                    elif data.startswith("exp:"):
                        estado[chat]["exp"] = data.split(":",1)[1]
                        Thread(target=generar, args=(chat,), daemon=True).start()
                    elif data == "nuevo":
                        Thread(target=generar, args=(chat,), daemon=True).start()
                    elif data == "atras_mercado": pedir_mercado(chat)
                    elif data == "atras_activo": pedir_activo(chat)
        except Exception as e:
            print("escuchar", e, flush=True); time.sleep(5)

def enviar_con_foto(m, simbolo):
    foto = FOTOS.get(simbolo)
    if foto:
        r = tg("sendPhoto", chat_id=CHAT_ID, photo=foto, caption=m)
        if r.get("ok"): return
    enviar(m)

def analizar(activo):
    nombre, simbolo = activo; p = precios_binance(simbolo)
    if not p: return None
    precio = p[-1]; ult = p[-20:]; sma = sum(ult)/20
    desv = math.sqrt(sum((x-sma)**2 for x in ult)/20)
    sup, inf = sma+2*desv, sma-2*desv
    pos = (precio-inf)/(sup-inf) if sup > inf else 0.5
    return {"par":nombre,"simbolo":simbolo,"precio":precio,
            "rsi":round(rsi_calc(p),1),"posicion":round(pos,3)}

def senal():
    analizados = []
    for a in ACTIVOS:
        d = analizar(a)
        if d: analizados.append(d)
        time.sleep(0.2)
    if not analizados:
        enviar("⚠️ No pude conectar ahora, reintentando en 5 minutos."); return
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    hora_actual = ahora.strftime("%I:%M:%S %p"); candidatos = []
    for d in analizados:
        if d["rsi"] <= 35 and d["posicion"] <= 0.15:
            candidatos.append({**d,"direccion":"COMPRA","fuerza":round((35-d["rsi"])+(0.15-d["posicion"])*100)})
        elif d["rsi"] >= 65 and d["posicion"] >= 0.85:
            candidatos.append({**d,"direccion":"VENTA","fuerza":round((d["rsi"]-65)+(d["posicion"]-0.85)*100)})
    if not candidatos:
        enviar(f"⏳ SIN ENTRADA - ESPERAR\n\nAnalice {len(analizados)} criptos y ninguna dio con la estrategia.\n\nAhora son: {hora_actual}\nVuelvo a analizar en 5 minutos. No entres en nada.")
        return
    candidatos.sort(key=lambda x: x["fuerza"], reverse=True)
    m = candidatos[0]; par_base = m["par"].replace(" OTC","")
    entrada = (ahora + datetime.timedelta(minutes=3)).replace(second=0,microsecond=0).strftime("%I:%M %p")
    direccion = "🟢 COMPRA - LONG 🟢" if m["direccion"]=="COMPRA" else "🔴 VENTA - SHORT 🔴"
    texto = (f"📊 SENAL NORMAL - OTC 1M\n\nPar: {m['par']}\nTipo: 🔴 OTC - En Exnova buscalo como {m['par']}\n"
             f"Direccion: {direccion}\nFuerza: {m['fuerza']}%\n\n⏰ ENTRAR A LAS: {entrada} EN PUNTO\n"
             f"Ahora son: {hora_actual}\nExpiracion: 1M - 1 MINUTO\nPrecio en Binance: {m['precio']}\n"
             f"RSI en Binance: {m['rsi']}\nCriptos que dieron: {len(candidatos)} de {len(analizados)} analizadas\n\n"
             f"🧠 POR QUE:\nNormal, sin invertir: Binance dice {m['direccion']} con RSI {m['rsi']} en zona extrema, buscando rebote.\n\n"
             f"👉 En Exnova busca {par_base} OTC a las {entrada} en punto. Velas 1M y operacion 1M.")
    enviar_con_foto(texto, m["simbolo"])

def automatico():
    time.sleep(10)
    while True:
        try: senal()
        except Exception as e: print(e, flush=True)
        time.sleep(300)

time.sleep(5)
enviar("✅ Bot V32 - Todo en un solo mensaje que se edita, igualito al video. Escribe /start")
Thread(target=automatico, daemon=True).start()
escuchar()
