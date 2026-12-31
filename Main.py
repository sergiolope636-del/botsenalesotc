import os, time, requests, datetime, math, json
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs, quote

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
API = "https://api.telegram.org/bot" + str(TOKEN)
APP_URL = os.environ.get("RENDER_EXTERNAL_URL", "").rstrip("/")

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

def precios_binance(simbolo, intervalo="1m"):
    for base in ["https://api.binance.com","https://api.binance.us","https://api1.binance.com"]:
        try:
            r = requests.get(f"{base}/api/v3/klines?symbol={simbolo}&interval={intervalo}&limit=100", timeout=8).json()
            if isinstance(r, list) and len(r) > 30: return [float(x[4]) for x in r]
        except Exception: continue
    return None

def precios_yahoo(simbolo, intervalo="1m"):
    try:
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(simbolo)}",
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

def confianza_historica(p, direccion, es_caso):
    casos = 0; ganados = 0
    for i in range(30, len(p)-1):
        if es_caso(p[:i+1]):
            casos += 1
            if (direccion == "COMPRA" and p[i+1] > p[i]) or (direccion == "VENTA" and p[i+1] < p[i]):
                ganados += 1
    confianza = round(ganados/casos*100) if casos else 0
    return confianza, casos, ganados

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
    def votos_de(q):
        r = rsi_calc(q)
        return [1 if ema(q,12) > ema(q,26) else -1, 1 if r > 50 else -1,
                1 if ema(q,12)-ema(q,26) > 0 else -1, 1 if q[-1]-q[-4] > 0 else -1]
    votos = votos_de(p)
    suma = sum(votos)
    direccion = "COMPRA" if suma >= 0 else "VENTA"
    confianza, casos, ganados = confianza_historica(p, direccion,
        lambda q: (sum(votos_de(q)) >= 0) == (direccion == "COMPRA") and abs(sum(votos_de(q))) >= abs(suma))
    return {"tendencia":tendencia,"rsi":rsi,"zona":zona,"volatilidad":volatilidad,
            "direccion":direccion,
            "fuerza":confianza,"casos":casos,"ganados":ganados,
            "votos":votos,"precio":p[-1]}

DATOS_APP = json.dumps({k:{"nombre":v[0],"nivel":v[1],
    "activos":[a[0] for a in v[2]]} for k,v in MODOS.items()}, ensure_ascii=False)

HTML = """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<title>EXPOPRIME</title><style>
*{box-sizing:border-box;font-family:Arial,sans-serif}body{margin:0;background:#0b1622;color:#fff}
.banner{background:linear-gradient(180deg,#123a8a,#081a3d);padding:34px 16px;text-align:center}
.banner h1{margin:0;font-size:30px}.banner p{margin:6px 0 0;letter-spacing:2px;font-weight:bold}
.naranja{background:radial-gradient(circle at 50% 0,#ff8a00,#3a1500 70%)}
.roja{background:radial-gradient(circle at 50% 0,#ff2233,#200005 75%)}
.verde{background:radial-gradient(circle at 50% 0,#00c853,#00240f 75%)}
.circulo{width:74px;height:74px;border:4px solid #fff;border-radius:50%;margin:0 auto 14px;
display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:bold}
.lista{padding:14px}.btn{display:block;width:100%;padding:16px;margin:0 0 10px;border:0;border-radius:12px;
background:#24384d;color:#fff;font-size:17px;text-align:left}
.btn:active{background:#31506e}.desc{font-size:13px;opacity:.75;margin-top:4px}
.grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;padding:14px}
.grid .btn{text-align:center;margin:0}.dos{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.dos .btn{text-align:center}.info{padding:16px;font-size:17px;line-height:1.7}
.barra{height:14px;background:#24384d;border-radius:8px;overflow:hidden;margin:14px 0}
.barra div{height:100%;width:0;background:#ffb300;transition:width .7s}
</style></head><body><div id="app"></div><script>
const MODOS=__DATOS__;let modo=null,mercado=null,activo=null,exp=null;
const app=document.getElementById('app');
try{Telegram.WebApp.ready();Telegram.WebApp.expand()}
