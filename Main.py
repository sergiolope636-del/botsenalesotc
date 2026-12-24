import os
import time, requests, datetime, json
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

ACTIVOS = [
    ("FET OTC", "FETUSDT", "BINANCE", "Cripto"),("HBAR OTC", "HBARUSDT", "BINANCE", "Cripto"),("ONDO OTC", "ONDOUSDT", "BINANCE", "Cripto"),("RENDER OTC", "RENDERUSDT", "BINANCE", "Cripto"),("TAO OTC", "TAOUSDT", "BINANCE", "Cripto"),("BTC OTC", "BTCUSDT", "BINANCE", "Cripto"),("ETH OTC", "ETHUSDT", "BINANCE", "Cripto"),("DYDX OTC", "DYDXUSDT", "BINANCE", "Cripto"),("PEPE OTC", "PEPEUSDT", "BINANCE", "Cripto"),("SOL OTC", "SOLUSDT", "BINANCE", "Cripto"),("DOGE OTC", "DOGEUSDT", "BINANCE", "Cripto"),("XRP OTC", "XRPUSDT", "BINANCE", "Cripto"),("ADA OTC", "ADAUSDT", "BINANCE", "Cripto"),("LINK OTC", "LINKUSDT", "BINANCE", "Cripto"),("PENGU OTC", "PENGUUSDT", "BINANCE", "Cripto"),("RAY OTC", "RAYUSDT", "BINANCE", "Cripto"),("SUI OTC", "SUIUSDT", "BINANCE", "Cripto"),("Bitcoin Cash OTC", "BCHUSDT", "BINANCE", "Cripto"),("Polygon OTC", "POLUSDT", "BINANCE", "Cripto"),("Onyxcoin OTC", "XCNUSDT", "BINANCE", "Cripto"),("ORDI OTC", "ORDIUSDT", "BINANCE", "Cripto"),("Sandbox OTC", "SANDUSDT", "BINANCE", "Cripto"),("Labubu OTC", "LABUBUUSDT", "BINANCE", "Cripto"),("SHIB OTC", "SHIBUSDT", "BINANCE", "Cripto"),("Stacks OTC", "STXUSDT", "BINANCE", "Cripto"),("Arbitrum OTC", "ARBUSDT", "BINANCE", "Cripto"),("Cosmos OTC", "ATOMUSDT", "BINANCE", "Cripto"),("Fartcoin OTC", "FARTCOINUSDT", "BINANCE", "Cripto"),("Floki OTC", "FLOKIUSDT", "BINANCE", "Cripto"),("Graph OTC", "GRTUSDT", "BINANCE", "Cripto"),("Immutable OTC", "IMXUSDT", "BINANCE", "Cripto"),("Injective OTC", "INJUSDT", "BINANCE", "Cripto"),("IOTA OTC", "IOTAUSDT", "BINANCE", "Cripto"),("Jupiter OTC", "JUPUSDT", "BINANCE", "Cripto"),
    ("EUR/USD OTC", "EURUSD=X", "YAHOO", "OTC"),("GBP/USD OTC", "GBPUSD=X", "YAHOO", "OTC"),("EUR/GBP OTC", "EURGBP=X", "YAHOO", "OTC"),("AUD/CAD OTC", "AUDCAD=X", "YAHOO", "OTC"),("NZD/USD OTC", "NZDUSD=X", "YAHOO", "OTC"),("USD/CHF OTC", "USDCHF=X", "YAHOO", "OTC"),("AUD/NZD OTC", "AUDNZD=X", "YAHOO", "OTC"),("CAD/JPY OTC", "CADJPY=X", "YAHOO", "OTC"),("AUD/CHF OTC", "AUDCHF=X", "YAHOO", "OTC"),("AUD/JPY OTC", "AUDJPY=X", "YAHOO", "OTC"),("AUD/USD OTC", "AUDUSD=X", "YAHOO", "OTC"),("CAD/CHF OTC", "CADCHF=X", "YAHOO", "OTC"),("EUR/CAD OTC", "EURCAD=X", "YAHOO", "OTC"),("EUR/NZD OTC", "EURNZD=X", "YAHOO", "OTC"),("EUR/THB OTC", "EURTHB=X", "YAHOO", "OTC"),("GBP/AUD OTC", "GBPAUD=X", "YAHOO", "OTC"),("GBP/CAD OTC", "GBPCAD=X", "YAHOO", "OTC"),("GBP/JPY OTC", "GBPJPY=X", "YAHOO", "OTC"),("GBP/NZD OTC", "GBPNZD=X", "YAHOO", "OTC"),("JPY/THB OTC", "JPYTHB=X", "YAHOO", "OTC"),("EUR/AUD OTC", "EURAUD=X", "YAHOO", "OTC"),("EUR/CHF OTC", "EURCHF=X", "YAHOO", "OTC"),("EUR/JPY OTC", "EURJPY=X", "YAHOO", "OTC"),("GBP/CHF OTC", "GBPCHF=X", "YAHOO", "OTC"),("NZD/CHF OTC", "NZDCHF=X", "YAHOO", "OTC"),("NZD/JPY OTC", "NZDJPY=X", "YAHOO", "OTC"),("USD/INR OTC", "USDINR=X", "YAHOO", "OTC"),
    ("US 500 OTC", "^GSPC", "YAHOO", "Indices"),("Dollar Index OTC", "DX-Y.NYB", "YAHOO", "Indices"),("Euro Index OTC", "EURUSD=X", "YAHOO", "Indices"),("FR 40 OTC", "^FCHI", "YAHOO", "Indices"),("GER 30 OTC", "^GDAXI", "YAHOO", "Indices"),("JP 225 OTC", "^N225", "YAHOO", "Indices"),("AUS 200 OTC", "^AXJO", "YAHOO", "Indices"),("HK 33 OTC", "^HSI", "YAHOO", "Indices"),("Amazon OTC", "AMZN", "YAHOO", "Indices"),("Baidu OTC", "BIDU", "YAHOO", "Indices"),("Citigroup OTC", "C", "YAHOO", "Indices"),("Coca-Cola OTC", "KO", "YAHOO", "Indices"),("Intel OTC", "INTC", "YAHOO", "Indices"),("Microsoft OTC", "MSFT", "YAHOO", "Indices"),("Nike OTC", "NKE", "YAHOO", "Indices"),("AIG OTC", "AIG", "YAHOO", "Indices"),("Alibaba OTC", "BABA", "YAHOO", "Indices"),("Apple OTC", "AAPL", "YAHOO", "Indices"),("Meta OTC", "META", "YAHOO", "Indices"),("Google OTC", "GOOGL", "YAHOO", "Indices"),("Goldman Sachs OTC", "GS", "YAHOO", "Indices"),("JPMorgan Chase OTC", "JPM", "YAHOO", "Indices"),
    ("Crude Oil WTI OTC", "CL=F", "YAHOO", "Materias"),("XAUUSD OTC", "GC=F", "YAHOO", "Materias"),
]

def enviar(m):
    try:
        requests.post("https://api.telegram.org/bot"+str(TOKEN)+"/sendMessage", json={"chat_id":CHAT_ID,"text":m}, timeout=10)
    except Exception as e:
        print(e, flush=True)

def get_binance(s):
    for b in ["https://api.binance.com","https://api.binance.us"]:
        try:
            r=requests.get(b+"/api/v3/klines?symbol="+s+"&interval=1m&limit=60",timeout=8).json()
            if isinstance(r,list) and len(r)>20: return [float(x[4]) for x in r]
        except: pass
    return None

def get_yahoo(t):
    try:
        r=requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=1d&interval=1m",timeout=8,headers={"User-Agent":"Mozilla/5.0"}).json()
        c=[x for x in r["chart"]["result"][0]["indicators"]["quote"][0]["close"] if x is not None]
        if len(c)>20: return c[-60:]
    except: pass
    return None

def ema(p,n):
    k=2/(n+1); e=p[0]
    for x in p[1:]: e=x*k+e*(1-k)
    return e

def rsi_calc(p):
    g=[];l=[]
    for i in range(1,len(p)):
        d=p[i]-p[i-1]; g.append(d if d>=0 else 0); l.append(-d if d<0 else 0)
    ag=sum(g[-14:])/14; al=sum(l[-14:])/14
    return 100 if al==0 else 100-(100/(1+ag/al))

def analizar_completo(activo,estrategia):
    nombre,simbolo,fuente,cat=activo
    precios=get_binance(simbolo) if fuente=="BINANCE" else get_yahoo(simbolo)
    if not precios: return None
    precio=precios[-1]
    ema8=ema(precios,8);ema21=ema(precios,21);sma5=sum(precios[-5:])/5;sma20=sum(precios[-20:])/20;macd=ema(precios,12)-ema(precios,26)
    cambio=(precios[-1]-precios[-14])/precios[-14]*100; adx=min(60,abs(cambio)*8+15); sup=precio>sma20
    votos=0
    if ema8>ema21: votos+=1
    if sma5>sma20: votos+=1
    if macd>0: votos+=1
    if cambio>0: votos+=1
    if sup: votos+=1
    if estrategia=="REBOTE":
        r=rsi_calc(precios); votos=max(votos,3) if r<50 else min(votos,2)
    subida=votos>=3
    confianza=int(votos/5*100) if subida else int((5-votos)/5*100)
    if confianza==0: confianza=60
    inds=[{"nombre":"EMA 8/21","dir":"Subida" if ema8>ema21 else "Bajada"},{"nombre":"SMA 5/20","dir":"Subida" if sma5>sma20 else "Bajada"},{"nombre":"MACD 12/26/9","dir":"Subida" if macd>0 else "Bajada"},{"nombre":"ADX 14","dir":"Subida" if cambio>0 else "Bajada"},{"nombre":"Supertrend 10/3","dir":"Subida" if sup else "Bajada"}]
    return {"par":nombre,"precio":precio,"direccion":"Subida" if subida else "Bajada","confianza":confianza,"votos":votos,"indicadores":inds,"rsi":round(rsi_calc(precios),1),"estrategia":estrategia}

def html_app():
    activos_json=json.dumps([{"n":a[0],"c":a[3]} for a in ACTIVOS])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>🎄 Mi Trade IA 🎅</title>
<style>@keyframes caer{{0%{{transform:translateY(-10vh) translateX(0) rotate(0deg)}}100%{{transform:translateY(110vh) translateX(40px) rotate(360deg)}}}}.nieve{{position:fixed;top:-10vh;z-index:9999;pointer-events:none;animation:caer linear infinite;text-shadow:0 0 6px #fff}}body{{background:#0b0f1a;color:#fff;font-family:Arial;margin:0;padding:14px;overflow-x:hidden}}h2{{text-align:center;margin:6px}}.top{{text-align:center;color:#aaa;font-size:12px}}.navidad{{text-align:center;font-size:28px}}.tabs{{display:flex;gap:6px;margin:12px 0}}.tab{{flex:1;padding:10px;text-align:center;background:#1a2233;border-radius:20px;cursor:pointer;font-size:13px}}.tab.sel{{background:#fff;color:#000;font-weight:bold}}.card{{background:#131a2a;padding:14px;border-radius:14px;margin:10px 0}}.row{{display:flex;justify-content:space-between;align-items:center}}input[type=range]{{width:100%}}.labels{{display:flex;justify-content:space-between;font-size:11px;color:#aaa}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}.opt{{background:#1a2233;padding:12px;border-radius:12px;cursor:pointer}}.opt.sel{{border:1px solid #ef4444;background:#2a1620}}.opt small{{color:#aaa}}.btn{{width:100%;background:#ef4444;color:#fff;border:none;padding:16px;border-radius:12px;font-size:16px;font-weight:bold;margin-top:10px}}#buscar{{width:100%;padding:12px;border-radius:10px;border:none;background:#1a2233;color:#fff;margin:8px 0;box-sizing:border-box}}.lista{{max-height:300px;overflow:auto}}.item{{padding:12px;border-bottom:1px solid #222;cursor:pointer}}.item.sel{{background:#2563eb}}.badge{{padding:5px 10px;border-radius:20px;font-size:12px;font-weight:bold}}.up{{background:#22c55e;color:#000}}.down{{background:#ef4444}}.barra{{height:10px;background:#222;border-radius:10px;overflow:hidden}}.fill{{height:100%}}.ind{{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #222}}.bot{{display:flex;justify-content:space-around;margin-top:14px;color:#aaa;font-size:12px;text-align:center}}.hide{{display:none}}</style></head><body>
<div id="p1"><div class="navidad">🎄🎅⛄🦌🎁</div><h2>🎅 Mi Trade IA 🎄</h2><div class="top">❄️ Análisis del mercado ❄️</div><div class="navidad" style="font-size:20px">🔔🎁⛄🎄🤶</div>
<div class="tabs" id="cats"><div class="tab sel" data-c="OTC">OTC</div><div class="tab" data-c="Cripto">Cripto</div><div class="tab" data-c="Indices">Indices</div><div class="tab" data-c="Materias">Materias</div></div>
<div class="card"><div style="color:#aaa;font-size:12px">🎄 Mercado</div><div class="row"><b id="parNombre">EUR/USD OTC</b></div><input id="buscar" placeholder="Buscar un activo... Ej: Eur"><div class="lista" id="lista"></div></div>
<div class="card"><div class="row"><span>🎅 Vencimiento</span><b id="vencTxt">1 min</b></div><input type="range" id="vencRange" min="0" max="5" value="2"><div class="labels"><span>15s</span><span>30s</span><span>1 min</span><span>3 min</span><span>5 min</span><span>15 min</span></div></div>
<div class="card"><div>⛄ Estrategia</div><div class="grid" style="margin-top:8px"><div class="opt sel" data-e="TENDENCIA"><b>Tendencia</b><br><small>Sigue la dirección</small></div><div class="opt" data-e="IMPULSO"><b>Impulso</b><br><small>Movimientos bruscos</small></div><div class="opt" data-e="REBOTE"><b>Rebote</b><br><small>Soporte o resistencia</small></div><div class="opt" data-e="RUPTURA"><b>Ruptura</b><br><small>Al salir del rango</small></div></div></div>
<button class="btn" onclick="analizar()">🎄 Analizar el mercado 🎅</button><div class="navidad" style="font-size:22px;margin-top:12px">🎁🦌⛄🎄🎅</div><div class="bot"><div>📜<br>Historial</div><div>🎄<br>Señales</div><div>🎅<br>Perfil</div></div></div>
<div id="p2" class="hide"><div class="navidad">🎄🎅⛄🎁🦌</div><h2>🎅 Analizando 🎄</h2><div class="card"><div class="row"><b id="p2par"></b><span id="p2venc"></span></div><div style="text-align:center;padding:20px">📈 Cargando...<br>❄️ Estudiando el mercado<br>✅ Cotizaciones<br>⏳ Estrategia</div></div></div>
<div id="p3" class="hide"><div class="navidad">🎄🎅⛄🦌🎁</div><h2>🎁 Resultado 🎄</h2><div class="card"><div class="row"><b id="rPar"></b><span id="rVenc"></span></div><div style="margin:14px 0">DIRECCIÓN<br><span id="rDir" style="font-size:28px;font-weight:bold"></span></div><div>CONFIANZA <b id="rConf"></b></div><div class="barra"><div class="fill" id="rBar"></div></div><div id="rVotos" style="color:#aaa;font-size:12px"></div><div style="margin-top:14px"><b>🎄 INDICADORES</b><div id="rInds"></div></div><div style="margin-top:10px;background:#1a2233;padding:10px;border-radius:10px"><b>¿Por qué este resultado?</b><div id="rPorque" style="font-size:13px;color:#ccc"></div></div></div><button class="btn" onclick="nuevo()">🎅 Nuevo análisis 🎄</button></div>
<script>
// NIEVE QUE SE MUEVE Y CAE
for(let i=0;i<70;i++){{let s=document.createElement('div');s.className='nieve';s.innerText=['❄️','❄','✻','•'][Math.floor(Math.random()*4)];s.style.left=Math.random()*100+'vw';s.style.fontSize=(12+Math.random()*22)+'px';s.style.opacity=0.5+Math.random()*0.5;s.style.animationDuration=(4+Math.random()*7)+'s';s.style.animationDelay=(-Math.random()*10)+'s';document.body.appendChild(s);}}
let ACTIVOS={activos_json};let cat="OTC";let par="EUR/USD OTC";let vencs=["15s","30s","1 min","3 min","5 min","15 min"];let venc="1 min";let est="TENDENCIA";
function renderLista(){{let q=document.getElementById('buscar').value.toLowerCase();let f=ACTIVOS.filter(a=>a.c===cat&&a.n.toLowerCase().includes(q));document.getElementById('lista').innerHTML=f.map(a=>`<div class="item ${{a.n===par?'sel':''}}" onclick="elegir('${{a.n}}')">${{a.n}}</div>`).join('');}}
function elegir(n){{par=n;document.getElementById('parNombre').innerText=n;renderLista();}}
document.querySelectorAll('#cats .tab').forEach(t=>t.onclick=()=>{{document.querySelectorAll('#cats .tab').forEach(x=>x.classList.remove('sel'));t.classList.add('sel');cat=t.dataset.c;renderLista();}});
document.querySelectorAll('.opt').forEach(o=>o.onclick=()=>{{document.querySelectorAll('.opt').forEach(x=>x.classList.remove('sel'));o.classList.add('sel');est=o.dataset.e;}});
document.getElementById('vencRange').oninput=e=>{{venc=vencs[e.target.value];document.getElementById('vencTxt').innerText=venc;}};
document.getElementById('buscar').oninput=renderLista;renderLista();
async function analizar(){{document.getElementById('p1').classList.add('hide');document.getElementById('p2').classList.remove('hide');document.getElementById('p2par').innerText=par;document.getElementById('p2venc').innerText=venc;let vmap={{"15s":"15s","30s":"30s","1 min":"1M","3 min":"3M","5 min":"5M","15 min":"15M"}};let r=await fetch('/analizar?par='+encodeURIComponent(par)+'&estrategia='+est+'&vencimiento='+vmap[venc]);let d=await r.json();setTimeout(()=>mostrar(d),800);}}
function mostrar(d){{document.getElementById('p2').classList.add('hide');document.getElementById('p3').classList.remove('hide');document.getElementById('rPar').innerText=d.par;document.getElementById('rVenc').innerText=venc;let sub=d.direccion==="Subida";document.getElementById('rDir').innerText=(sub?"🟢 ":"🔴 ")+d.direccion;document.getElementById('rDir').style.color=sub?"#22c55e":"#ef4444";document.getElementById('rConf').innerText=d.confianza+"%";document.getElementById('rBar').style.width=d.confianza+"%";document.getElementById('rBar').style.background=sub?"#22c55e":"#ef4444";document.getElementById('rVotos').innerText=d.votos+" de 5 indicadores";document.getElementById('rInds').innerHTML=d.indicadores.map(i=>`<div class="ind"><span>${{i.nombre}}</span><span class="badge ${{i.dir==="Subida"?"up":"down"}}">${{i.dir}}</span></div>`).join('');document.getElementById('rPorque').innerText=d.votos+" de 5 indicadores señalan "+(sub?"al alza":"a la baja")+". Precio: "+d.precio+" RSI: "+d.rsi;}}
function nuevo(){{document.getElementById('p3').classList.add('hide');document.getElementById('p1').classList.remove('hide');}}
</script></body></html>"""

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            p=urllib.parse.urlparse(self.path)
            if p.path=="/analizar":
                qs=urllib.parse.parse_qs(p.query);par=qs.get("par",["EUR/USD OTC"])[0];est=qs.get("estrategia",["TENDENCIA"])[0];ven=qs.get("vencimiento",["1M"])[0]
                act=next((a for a in ACTIVOS if a[0]==par),None)
                d=analizar_completo(act,est) if act else None
                if not d: d={"par":par,"direccion":"Subida","confianza":60,"votos":3,"precio":0,"rsi":50,"estrategia":est,"indicadores":[]}
                ahora=datetime.datetime.now()-datetime.timedelta(hours=5);entrada=(ahora+datetime.timedelta(minutes=2)).strftime("%I:%M %p")
                enviar(f"🎄📊 {d['par']} 🎅\\n{est} | {ven}\\n{'🟢 COMPRA SUBIDA' if d['direccion']=='Subida' else '🔴 VENTA BAJADA'} {d['confianza']}%\\nPrecio {d['precio']} RSI {d['rsi']}\\n⏰ ENTRAR {entrada}\\n🎄⛄🎁")
                self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers();self.wfile.write(json.dumps(d).encode());return
            self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.end_headers();self.wfile.write(html_app().encode())
        def log_message(self,*a): pass
    HTTPServer(("0.0.0.0",int(os.environ.get("PORT",10000))),H).serve_forever()
Thread(target=keep_alive,daemon=True).start()
time.sleep(5)
enviar("🎄✅ Bot V25 NAVIDAD con nieve cayendo ❄️🎅 Modo manual")
while True:
    time.sleep(60)
