import os,time,json,urllib.parse,datetime,requests
from threading import Thread
from http.server import BaseHTTPRequestHandler,HTTPServer
TOKEN=os.environ.get("TOKEN");CHAT_ID=os.environ.get("CHAT_ID")
ACTIVOS=[("EUR/USD OTC","EURUSD=X","","OTC"),("GBP/USD OTC","GBPUSD=X","","OTC"),("USD/JPY OTC","JPY=X","","OTC"),("AUD/USD OTC","AUDUSD=X","","OTC"),("USD/CAD OTC","CAD=X","","OTC"),("EUR/GBP OTC","EURGBP=X","","OTC"),("EUR/JPY OTC","EURJPY=X","","OTC"),("GBP/JPY OTC","GBPJPY=X","","OTC"),("BTC/USD","BTC-USD","","Cripto"),("ETH/USD","ETH-USD","","Cripto"),("SOL/USD","SOL-USD","","Cripto"),("XRP/USD","XRP-USD","","Cripto"),("S&P 500","^GSPC","","Indices"),("NASDAQ","^IXIC","","Indices"),("Dow Jones","^DJI","","Indices"),("DAX","^GDAXI","","Indices"),("Oro","GC=F","","Materias"),("Plata","SI=F","","Materias"),("Petróleo","CL=F","","Materias"),("Gas Natural","NG=F","","Materias")]
def enviar(m):
    try: requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",json={"chat_id":CHAT_ID,"text":m},timeout=10)
    except Exception as e: print(e)
def precios(sim):
    try:
        r=requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sim)}?interval=1m&range=1d",headers={"User-Agent":"Mozilla/5.0"},timeout=10).json()
        c=r["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        return [x for x in c if x]
    except Exception as e:
        print(e);return []
def rsi_calc(p,n=14):
    if len(p)<=n: return 50
    g=[max(p[i]-p[i-1],0) for i in range(-n,0)];l=[max(p[i-1]-p[i],0) for i in range(-n,0)]
    if sum(l)==0: return 70
    rs=(sum(g)/n)/(sum(l)/n);return round(100-(100/(1+rs)),1)
def analizar_completo(act,est="TENDENCIA"):
    p=precios(act[1])
    if len(p)<30: return None
    precio=round(p[-1],5);rsi=rsi_calc(p)
    sma5=sum(p[-5:])/5;sma20=sum(p[-20:])/20
    ema=lambda n: sum(p[-n:])/n
    macd=ema(12)-ema(26)
    media=sma20;desv=(sum((x-media)**2 for x in p[-20:])/20)**0.5
    ind=[]
    ind.append({"nombre":"RSI","dir":"Subida" if rsi<50 else "Bajada"})
    ind.append({"nombre":"Tendencia SMA","dir":"Subida" if sma5>sma20 else "Bajada"})
    ind.append({"nombre":"MACD","dir":"Subida" if macd>0 else "Bajada"})
    ind.append({"nombre":"Bollinger","dir":"Subida" if precio<media else "Bajada"})
    ind.append({"nombre":"Precio","dir":"Subida" if p[-1]>p[-5] else "Bajada"})
    sub=sum(1 for i in ind if i["dir"]=="Subida");baj=5-sub
    direccion="Subida" if sub>=baj else "Bajada";votos=max(sub,baj)
    confianza={5:92,4:84,3:68}.get(votos,60)
    if est=="REBOTE" and (rsi<30 or rsi>70): confianza=min(confianza+6,96)
    if est=="IMPULSO" and abs(p[-1]-p[-5])/p[-5]>0.001: confianza=min(confianza+4,95)
    return {"par":act[0],"direccion":direccion,"confianza":confianza,"votos":votos,"precio":precio,"rsi":rsi,"estrategia":est,"indicadores":ind,"entrar":confianza>=80}
def senales_automaticas():
    time.sleep(10);enviar("🎄🤖 Señales automáticas ACTIVADAS\nCada 5 minutos te mando la mejor 🎅")
    while True:
        try:
            mejor=None
            for act in ACTIVOS[:8]:
                d=analizar_completo(act)
                if d and (not mejor or d["confianza"]>mejor["confianza"]): mejor=d
            if mejor:
                ahora=datetime.datetime.now()-datetime.timedelta(hours=5);entrada=(ahora+datetime.timedelta(minutes=2)).strftime("%I:%M %p")
                aviso="✅ ENTRAR - Señal fuerte" if mejor["confianza"]>=80 else "⛔ NO ENTRAR - Señal débil"
                enviar(f"🎄🤖 SEÑAL AUTOMÁTICA 🎅\n📊 {mejor['par']}\n{aviso}\n{'🟢 COMPRA SUBIDA' if mejor['direccion']=='Subida' else '🔴 VENTA BAJADA'} {mejor['confianza']}%\nPrecio {mejor['precio']} RSI {mejor['rsi']}\n⏰ ENTRAR {entrada} | Vencimiento 1M")
        except Exception as e: print(e)
        time.sleep(300)
def html_app():
    activos_json=json.dumps([{"n":a[0],"c":a[3]} for a in ACTIVOS])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>🎄 Mi Trade IA 🎅</title>
<style>@keyframes caer{{0%{{transform:translateY(-10vh) translateX(0) rotate(0deg)}}100%{{transform:translateY(110vh) translateX(40px) rotate(360deg)}}}}.nieve{{position:fixed;top:-10vh;z-index:9999;pointer-events:none;animation:caer linear infinite}}body{{background:#0b0f1a;color:#fff;font-family:Arial;margin:0;padding:14px;overflow-x:hidden}}h2{{text-align:center;margin:6px}}.top{{text-align:center;color:#aaa;font-size:12px}}.navidad{{text-align:center;font-size:28px}}.tabs{{display:flex;gap:6px;margin:12px 0}}.tab{{flex:1;padding:10px;text-align:center;background:#1a2233;border-radius:20px;cursor:pointer;font-size:13px}}.tab.sel{{background:#fff;color:#000;font-weight:bold}}.card{{background:#131a2a;padding:14px;border-radius:14px;margin:10px 0}}.row{{display:flex;justify-content:space-between;align-items:center}}input[type=range]{{width:100%}}.labels{{display:flex;justify-content:space-between;font-size:11px;color:#aaa}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}.opt{{background:#1a2233;padding:12px;border-radius:12px;cursor:pointer}}.opt.sel{{border:1px solid #ef4444;background:#2a1620}}.opt small{{color:#aaa}}.btn{{width:100%;background:#ef4444;color:#fff;border:none;padding:16px;border-radius:12px;font-size:16px;font-weight:bold;margin-top:10px}}.btn2{{flex:1;padding:14px;border:none;border-radius:12px;font-size:15px;font-weight:bold;color:#fff;cursor:pointer}}#buscar{{width:100%;padding:12px;border-radius:10px;border:none;background:#1a2233;color:#fff;margin:8px 0;box-sizing:border-box}}.lista{{max-height:300px;overflow:auto}}.item{{padding:12px;border-bottom:1px solid #222;cursor:pointer}}.item.sel{{background:#2563eb}}.badge{{padding:5px 10px;border-radius:20px;font-size:12px;font-weight:bold}}.up{{background:#22c55e;color:#000}}.down{{background:#ef4444}}.barra{{height:10px;background:#222;border-radius:10px;overflow:hidden}}.fill{{height:100%}}.ind{{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #222}}.bot{{display:flex;justify-content:space-around;margin-top:14px;color:#aaa;font-size:12px;text-align:center}}.bot div{{cursor:pointer;padding:8px}}.hide{{display:none}}.stats{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;text-align:center}}.stat{{background:#1a2233;padding:12px;border-radius:12px}}.stat b{{font-size:24px;display:block}}.aviso{{padding:16px;border-radius:12px;text-align:center;font-size:20px;font-weight:bold;margin:12px 0}}</style></head><body>
<div id="p1"><div class="navidad">🎄🎅⛄🦌🎁</div><h2>🎅 Mi Trade IA 🎄</h2><div class="top">🤖 Señales automáticas cada 5 min a Telegram</div>
<div class="card"><div class="stats"><div class="stat"><b id="sPos" style="color:#22c55e">0</b>✅ Positivas</div><div class="stat"><b id="sNeg" style="color:#ef4444">0</b>❌ Negativas</div><div class="stat"><b id="sPct">0%</b>📊 Acierto</div></div></div>
<div class="tabs" id="cats"><div class="tab sel" data-c="OTC">OTC</div><div class="tab" data-c="Cripto">Cripto</div><div class="tab" data-c="Indices">Indices</div><div class="tab" data-c="Materias">Materias</div></div>
<div class="card"><div style="color:#aaa;font-size:12px">🎄 Mercado</div><b id="parNombre">EUR/USD OTC</b><input id="buscar" placeholder="Buscar un activo... Ej: Eur"><div class="lista" id="lista"></div></div>
<div class="card"><div class="row"><span>🎅 Vencimiento</span><b id="vencTxt">1 min</b></div><input type="range" id="vencRange" min="0" max="5" value="2"><div class="labels"><span>15s</span><span>30s</span><span>1 min</span><span>3 min</span><span>5 min</span><span>15 min</span></div></div>
<div class="card"><div>⛄ Estrategia</div><div class="grid" style="margin-top:8px"><div class="opt sel" data-e="TENDENCIA"><b>Tendencia</b><br><small>Sigue la dirección</small></div><div class="opt" data-e="IMPULSO"><b>Impulso</b><br><small>Movimientos bruscos</small></div><div class="opt" data-e="REBOTE"><b>Rebote</b><br><small>Soporte o resistencia</small></div><div class="opt" data-e="RUPTURA"><b>Ruptura</b><br><small>Al salir del rango</small></div></div></div>
<button class="btn" onclick="analizar()">🎄 Analizar el mercado 🎅</button>
<div class="bot"><div onclick="verHistorial()">📜<br>Historial</div><div onclick="volver()">🎄<br>Señales</div><div>🎅<br>Perfil</div></div></div>
<div id="p2" class="hide"><div class="navidad">🎄🎅⛄🎁🦌</div><h2>🎅 Analizando 🎄</h2><div class="card"><div class="row"><b id="p2par"></b><span id="p2venc"></span></div><div style="text-align:center;padding:20px">📈 Cargando...<br>❄️ Estudiando el mercado</div></div></div>
<div id="p3" class="hide"><div class="navidad">🎄🎅⛄🦌🎁</div><h2>🎁 Resultado 🎄</h2><div class="card"><div class="row"><b id="rPar"></b><span id="rVenc"></span></div><div id="rAviso" class="aviso"></div><div style="margin:14px 0">DIRECCIÓN<br><span id="rDir" style="font-size:28px;font-weight:bold"></span></div><div>CONFIANZA <b id="rConf"></b></div><div class="barra"><div class="fill" id="rBar"></div></div><div id="rVotos" style="color:#aaa;font-size:12px"></div><div style="margin-top:14px"><b>🎄 INDICADORES</b><div id="rInds"></div></div><div style="margin-top:10px;background:#1a2233;padding:10px;border-radius:10px"><b>¿Por qué este resultado?</b><div id="rPorque" style="font-size:13px;color:#ccc"></div></div>
<div style="margin-top:16px"><b>¿Cómo te fue en esta?</b><div style="display:flex;gap:8px;margin-top:8px"><button class="btn2" style="background:#22c55e" onclick="guardar('positiva')">✅ Positiva</button><button class="btn2" style="background:#ef4444" onclick="guardar('negativa')">❌ Negativa</button></div><div id="guardado" style="text-align:center;color:#22c55e;margin-top:8px"></div></div></div>
<button class="btn" onclick="nuevo()">🎅 Nuevo análisis 🎄</button><button class="btn" style="background:#2563eb" onclick="verHistorial()">📜 Ver historial</button></div>
<div id="p4" class="hide"><div class="navidad">🎄🎅⛄🦌🎁</div><h2>📜 Historial 🎄</h2><div class="card"><div class="stats"><div class="stat"><b id="hPos" style="color:#22c55e">0</b>✅ Positivas</div><div class="stat"><b id="hNeg" style="color:#ef4444">0</b>❌ Negativas</div><div class="stat"><b id="hPct">0%</b>📊 Acierto</div></div><div style="text-align:center;color:#aaa;margin-top:8px" id="hTotal"></div></div><div class="card" id="hLista"></div><button class="btn" style="background:#374151" onclick="borrarHistorial()">🗑️ Borrar historial</button><button class="btn" onclick="volver()">🎄 Volver a Señales</button></div>
<script>
for(let i=0;i<70;i++){{let s=document.createElement('div');s.className='nieve';s.innerText=['❄️','❄','✻','•'][Math.floor(Math.random()*4)];s.style.left=Math.random()*100+'vw';s.style.fontSize=(12+Math.random()*22)+'px';s.style.opacity=0.5+Math.random()*0.5;s.style.animationDuration=(4+Math.random()*7)+'s';s.style.animationDelay=(-Math.random()*10)+'s';document.body.appendChild(s);}}
let ACTIVOS={activos_json};let cat="OTC";let par="EUR/USD OTC";let vencs=["15s","30s","1 min","3 min","5 min","15 min"];let venc="1 min";let est="TENDENCIA";let ultimo=null;let yaGuardo=false;
function historial(){{try{{return JSON.parse(localStorage.getItem('historial')||'[]')}}catch(e){{return[]}}}}
function stats(){{let h=historial();let pos=h.filter(x=>x.resultado==='positiva').length;let neg=h.filter(x=>x.resultado==='negativa').length;let tot=pos+neg;let pct=tot?Math.round(pos/tot*100):0;document.getElementById('sPos').innerText=pos;document.getElementById('sNeg').innerText=neg;document.getElementById('sPct').innerText=pct+'%';document.getElementById('hPos').innerText=pos;document.getElementById('hNeg').innerText=neg;document.getElementById('hPct').innerText=pct+'%';document.getElementById('hTotal').innerText='Total: '+tot+' operaciones';return h;}}
function guardar(res){{if(!ultimo||yaGuardo)return;yaGuardo=true;let h=historial();h.unshift({{par:ultimo.par,direccion:ultimo.direccion,confianza:ultimo.confianza,vencimiento:venc,estrategia:est,resultado:res,fecha:new Date().toLocaleString()}});localStorage.setItem('historial',JSON.stringify(h));stats();document.getElementById('guardado').innerText=res==='positiva'?'✅ Guardada como POSITIVA':'❌ Guardada como NEGATIVA';}}
function verHistorial(){{['p1','p2','p3'].forEach(id=>document.getElementById(id).classList.add('hide'));document.getElementById('p4').classList.remove('hide');let h=stats();document.getElementById('hLista').innerHTML=h.length?h.map(x=>`<div class="ind"><span>${{x.resultado==='positiva'?'✅':'❌'}} <b>${{x.par}}</b><br><small style="color:#aaa">${{x.fecha}} - ${{x.direccion}} ${{x.confianza}}% - ${{x.vencimiento}}</small></span><span class="badge ${{x.resultado==='positiva'?'up':'down'}}">${{x.resultado}}</span></div>`).join(''):'<div style="text-align:center;color:#aaa">Todavía no tienes operaciones 🎄</div>';}}
function borrarHistorial(){{if(confirm('¿Borrar todo el historial?')){{localStorage.removeItem('historial');stats();verHistorial();}}}}
function volver(){{['p2','p3','p4'].forEach(id=>document.getElementById(id).classList.add('hide'));document.getElementById('p1').classList.remove('hide');stats();}}
function renderLista(){{let q=document.getElementById('buscar').value.toLowerCase();let f=ACTIVOS.filter(a=>a.c===cat&&a.n.toLowerCase().includes(q));document.getElementById('lista').innerHTML=f.map(a=>`<div class="item ${{a.n===par?'sel':''}}" onclick="elegir('${{a.n}}')">${{a.n}}</div>`).join('');}}
function elegir(n){{par=n;document.getElementById('parNombre').innerText=n;renderLista();}}
document.querySelectorAll('#cats .tab').forEach(t=>t.onclick=()=>{{document.querySelectorAll('#cats .tab').forEach(x=>x.classList.remove('sel'));t.classList.add('sel');cat=t.dataset.c;renderLista();}});
document.querySelectorAll('.opt').forEach(o=>o.onclick=()=>{{document.querySelectorAll('.opt').forEach(x=>x.classList.remove('sel'));o.classList.add('sel');est=o.dataset.e;}});
document.getElementById('vencRange').oninput=e=>{{venc=vencs[e.target.value];document.getElementById('vencTxt').innerText=venc;}};
document.getElementById('buscar').oninput=renderLista;renderLista();stats();
async function analizar(){{yaGuardo=false;document.getElementById('guardado').innerText='';document.getElementById('p1').classList.add('hide');document.getElementById('p4').classList.add('hide');document.getElementById('p2').classList.remove('hide');document.getElementById('p2par').innerText=par;document.getElementById('p2venc').innerText=venc;let vmap={{"15s":"15s","30s":"30s","1 min":"1M","3 min":"3M","5 min":"5M","15 min":"15M"}};let r=await fetch('/analizar?par='+encodeURIComponent(par)+'&estrategia='+est+'&vencimiento='+vmap[venc]);let d=await r.json();ultimo=d;setTimeout(()=>mostrar(d),800);}}
function mostrar(d){{document.getElementById('p2').classList.add('hide');document.getElementById('p3').classList.remove('hide');document.getElementById('rPar').innerText=d.par;document.getElementById('rVenc').innerText=venc;let sub=d.direccion==="Subida";let entrar=d.confianza>=80;let aviso=document.getElementById('rAviso');if(entrar){{aviso.innerText='✅ ENTRAR - Señal fuerte';aviso.style.background='#14532d';aviso.style.color='#22c55e';aviso.style.border='2px solid #22c55e';}}else{{aviso.innerText='⛔ NO ENTRAR - Señal débil';aviso.style.background='#450a0a';aviso.style.color='#ef4444';aviso.style.border='2px solid #ef4444';}}document.getElementById('rDir').innerText=(sub?"🟢 ":"🔴 ")+d.direccion;document.getElementById('rDir').style.color=sub?"#22c55e":"#ef4444";document.getElementById('rConf').innerText=d.confianza+"%";document.getElementById('rBar').style.width=d.confianza+"%";document.getElementById('rBar').style.background=entrar?"#22c55e":"#ef4444";document.getElementById('rVotos').innerText=d.votos+" de 5 indicadores";document.getElementById('rInds').innerHTML=d.indicadores.map(i=>`<div class="ind"><span>${{i.nombre}}</span><span class="badge ${{i.dir==="Subida"?"up":"down"}}">${{i.dir}}</span></div>`).join('');document.getElementById('rPorque').innerText=(entrar?'Señal fuerte. ':'Confianza bajita, mejor espera otra. ')+'Precio: '+d.precio+' RSI: '+d.rsi;}}
function nuevo(){{volver();}}
</script></body></html>"""

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            p=urllib.parse.urlparse(self.path)
            if p.path=="/analizar":
                qs=urllib.parse.parse_qs(p.query);par=qs.get("par",["EUR/USD OTC"])[0];est=qs.get("estrategia",["TENDENCIA"])[0];ven=qs.get("vencimiento",["1M"])[0]
                act=next((a for a in ACTIVOS if a[0]==par),None);d=analizar_completo(act,est) if act else None
                if not d: d={"par":par,"direccion":"Subida","confianza":60,"votos":3,"precio":0,"rsi":50,"estrategia":est,"indicadores":[],"entrar":False}
                ahora=datetime.datetime.now()-datetime.timedelta(hours=5);entrada=(ahora+datetime.timedelta(minutes=2)).strftime("%I:%M %p")
                aviso="✅ ENTRAR - Señal fuerte" if d["confianza"]>=80 else "⛔ NO ENTRAR - Señal débil"
                enviar(f"🎄📊 {d['par']} 🎅\n{aviso}\n{est} | {ven}\n{'🟢 COMPRA SUBIDA' if d['direccion']=='Subida' else '🔴 VENTA BAJADA'} {d['confianza']}%\nPrecio {d['precio']} RSI {d['rsi']}\n⏰ ENTRAR {entrada}")
                self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers();self.wfile.write(json.dumps(d).encode());return
            self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.end_headers();self.wfile.write(html_app().encode())
        def log_message(self,*a): pass
    HTTPServer(("0.0.0.0",int(os.environ.get("PORT",10000))),H).serve_forever()
Thread(target=keep_alive,daemon=True).start()
Thread(target=senales_automaticas,daemon=True).start()
time.sleep(5);enviar("🎄✅ Bot V28 - Señales automáticas cada 5 minutos 🤖")
while True: time.sleep(60)
