"""Build juego_awi.html with embedded GeoJSON."""

with open('../mapa/barrios_full.js', 'r', encoding='utf-8') as f:
    geojson_js = f.read()

html = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>AWI — Alicante Water Intelligence</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;600;700;800;900&display=swap');
*{margin:0;padding:0;box-sizing:border-box;}
html,body{font-family:'Poppins',sans-serif;background:#020810;color:#fff;height:100%;overflow:hidden;-webkit-tap-highlight-color:transparent;}
.game{width:100%;height:100%;display:flex;flex-direction:column;background:#030d1a;position:relative;}
.bg{position:fixed;inset:0;z-index:0;pointer-events:none;
  background:radial-gradient(ellipse 60% 40% at 25% 20%,rgba(0,80,200,.1),transparent),
  radial-gradient(ellipse 50% 50% at 75% 75%,rgba(0,160,255,.06),transparent);}
.p{position:fixed;border-radius:50%;background:rgba(100,200,255,.4);pointer-events:none;z-index:0;animation:fl var(--d,6s) ease-in-out infinite var(--dl,0s);}
@keyframes fl{0%,100%{transform:translateY(0) scale(1);opacity:.25;}50%{transform:translateY(-20px) scale(1.6);opacity:.7;}}

.hdr{display:flex;justify-content:space-between;align-items:center;padding:6px 14px;height:44px;flex-shrink:0;z-index:20;
  background:linear-gradient(180deg,rgba(0,20,50,.96),rgba(0,10,30,.88));border-bottom:1px solid rgba(0,150,255,.15);}
.hdr-logo{font-family:'Orbitron',sans-serif;font-size:13px;font-weight:700;
  background:linear-gradient(135deg,#00d4ff,#0080ff);-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.hdr-logo small{font-size:8px;font-weight:400;-webkit-text-fill-color:rgba(255,255,255,.3);display:block;font-family:'Poppins';}
.hdr-stats{display:flex;align-items:center;gap:14px;}
.hdr-s{text-align:center;}.hdr-s-v{font-family:'Orbitron',sans-serif;font-size:14px;font-weight:700;}
.hdr-s-l{font-size:7px;color:rgba(255,255,255,.3);text-transform:uppercase;letter-spacing:1px;}
.c-pts{color:#fcd34d;text-shadow:0 0 8px rgba(252,211,77,.3);}
.c-str{color:#f472b6;text-shadow:0 0 8px rgba(244,114,182,.3);}
.c-trn{color:#60a5fa;}

.prog{padding:0 14px;height:22px;display:flex;align-items:center;gap:8px;flex-shrink:0;z-index:10;background:rgba(0,10,20,.5);}
.prog-l{font-size:9px;color:rgba(255,255,255,.25);min-width:44px;}
.prog-bar{flex:1;height:4px;background:rgba(255,255,255,.06);border-radius:2px;overflow:hidden;}
.prog-fill{height:100%;border-radius:2px;transition:width .5s;background:linear-gradient(90deg,#0080ff,#00d4ff);width:0%;}

.map-wrap{flex:1;position:relative;z-index:5;min-height:0;}
#map{width:100%;height:100%;background:#0a2018;}.leaflet-container{background:#0a2018!important;}
.map-info{position:absolute;top:8px;left:8px;z-index:1000;background:rgba(0,20,45,.92);border:1px solid rgba(0,150,255,.18);
  border-radius:10px;padding:10px 14px;backdrop-filter:blur(8px);max-width:230px;}
.map-info-t{font-family:'Orbitron',sans-serif;font-size:11px;font-weight:700;color:#00d4ff;margin-bottom:3px;}
.map-info-d{font-size:10px;line-height:1.4;color:rgba(255,255,255,.45);}
.map-legend{position:absolute;bottom:6px;left:8px;z-index:1000;background:rgba(0,15,35,.9);border:1px solid rgba(0,150,255,.1);
  border-radius:8px;padding:5px 10px;display:flex;gap:10px;font-size:8px;backdrop-filter:blur(6px);color:rgba(255,255,255,.4);}
.lg-i{display:flex;align-items:center;gap:3px;}.lg-d{width:8px;height:8px;border-radius:2px;}
.mascot{position:absolute;bottom:8px;right:8px;z-index:1000;display:flex;align-items:flex-end;gap:6px;}
.mascot-b{background:rgba(0,20,45,.92);border:1px solid rgba(0,150,255,.2);border-radius:10px 10px 0 10px;
  padding:7px 10px;font-size:10px;line-height:1.3;max-width:190px;color:rgba(255,255,255,.55);backdrop-filter:blur(6px);}
.mascot-s{width:42px;height:42px;flex-shrink:0;}

.interact{flex:1.15;display:flex;flex-direction:column;z-index:10;min-height:0;
  background:linear-gradient(0deg,rgba(0,12,30,.98),rgba(0,8,22,.92));border-top:1px solid rgba(0,150,255,.12);}
.q-scroll{flex:1;overflow-y:auto;padding:12px 14px 6px;min-height:0;}
.scenario-header{display:flex;align-items:center;gap:8px;margin-bottom:6px;}
.scenario-icon{font-size:22px;}
.scenario-title{font-family:'Orbitron',sans-serif;font-size:12px;font-weight:700;
  background:linear-gradient(135deg,#fff,#a0d0ff);-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.scenario-story{font-size:12px;line-height:1.4;margin-bottom:8px;color:rgba(255,255,255,.6);font-style:italic;}
.scenario-ask{font-size:13px;font-weight:600;line-height:1.35;margin-bottom:8px;}
.opts{display:flex;flex-direction:column;gap:6px;}
.opt{background:linear-gradient(160deg,rgba(0,35,70,.3),rgba(0,18,45,.2));border:1px solid rgba(0,120,200,.12);
  border-radius:11px;padding:10px 14px;cursor:pointer;transition:all .25s;font-size:12px;line-height:1.3;
  -webkit-user-select:none;user-select:none;position:relative;overflow:hidden;}
.opt::before{content:'';position:absolute;left:0;top:0;width:3px;height:100%;
  background:linear-gradient(180deg,rgba(0,180,255,.4),rgba(0,100,200,.2));transition:opacity .2s;opacity:.3;}
.opt:hover{border-color:rgba(0,180,255,.3);background:linear-gradient(160deg,rgba(0,50,100,.35),rgba(0,25,60,.25));}
.opt:hover::before{opacity:1;}
.opt:active{transform:scale(.97);}
.opt.picked{border-color:rgba(0,220,200,.45);background:rgba(0,120,140,.12);pointer-events:none;}
.opt.picked::before{background:linear-gradient(180deg,#4ade80,#16a34a);opacity:1;}
.opt.faded{opacity:.3;pointer-events:none;}

.bot-bar{display:flex;align-items:center;justify-content:space-between;padding:6px 14px;flex-shrink:0;
  background:rgba(0,10,25,.7);border-top:1px solid rgba(0,150,255,.08);}
.bot-l{font-size:10px;color:rgba(255,255,255,.3);}
.bot-l strong{color:#00d4ff;font-family:'Orbitron',sans-serif;font-size:12px;}
.btn-next{padding:9px 20px;border:none;border-radius:8px;background:linear-gradient(135deg,#0080ff,#00d4ff);color:#fff;
  font-family:'Orbitron',sans-serif;font-size:11px;font-weight:700;cursor:pointer;transition:all .25s;
  opacity:0;pointer-events:none;transform:translateX(10px);}
.btn-next.show{opacity:1;pointer-events:auto;transform:translateX(0);}
.btn-next:hover{box-shadow:0 4px 14px rgba(0,128,255,.3);}

/* ===== FEEDBACK OVERLAY ===== */
.fb-ov{position:fixed;inset:0;z-index:200;display:none;background:rgba(0,0,0,.65);backdrop-filter:blur(5px);
  align-items:center;justify-content:center;padding:16px;}
.fb-ov.show{display:flex;}
.fb-card{background:linear-gradient(160deg,rgba(0,40,80,.95),rgba(0,20,50,.92));
  border:1px solid rgba(0,180,220,.3);border-radius:18px;padding:24px;text-align:center;
  max-width:380px;width:100%;animation:popIn .35s cubic-bezier(.175,.885,.32,1.275);}
@keyframes popIn{from{transform:scale(.8);opacity:0;}to{transform:scale(1);opacity:1;}}
.fb-icon{font-size:40px;margin-bottom:8px;}
.fb-liters{font-family:'Orbitron',sans-serif;font-size:28px;font-weight:800;margin:4px 0;}
.fb-liters.good{color:#4ade80;text-shadow:0 0 15px rgba(74,222,128,.4);}
.fb-liters.mid{color:#fbbf24;text-shadow:0 0 15px rgba(251,191,36,.4);}
.fb-liters.bad{color:#f87171;text-shadow:0 0 15px rgba(248,113,113,.4);}
.fb-label{font-size:10px;color:rgba(255,255,255,.35);text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;}
.fb-msg{font-size:12px;line-height:1.45;color:rgba(255,255,255,.6);margin-bottom:14px;}
.fb-pts{font-family:'Orbitron',sans-serif;font-size:16px;font-weight:700;color:#fcd34d;margin-bottom:14px;
  text-shadow:0 0 10px rgba(252,211,77,.3);}
.fb-btn{padding:10px 28px;border:none;border-radius:9px;background:linear-gradient(135deg,#0080ff,#00d4ff);color:#fff;
  font-family:'Orbitron',sans-serif;font-size:11px;font-weight:700;cursor:pointer;transition:all .2s;}
.fb-btn:hover{box-shadow:0 4px 14px rgba(0,128,255,.3);transform:translateY(-1px);}

.pts-fly{position:fixed;z-index:300;font-family:'Orbitron',sans-serif;font-weight:800;pointer-events:none;animation:ptsFly 1.2s ease-out forwards;}
@keyframes ptsFly{0%{opacity:1;transform:translateY(0) scale(1);}60%{opacity:1;transform:translateY(-40px) scale(1.3);}100%{opacity:0;transform:translateY(-70px) scale(.8);}}
.streak-flash{position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:250;
  font-family:'Orbitron',sans-serif;font-size:28px;font-weight:900;color:#f472b6;
  text-shadow:0 0 30px rgba(244,114,182,.6),0 0 60px rgba(244,114,182,.2);
  pointer-events:none;opacity:0;transition:all .4s cubic-bezier(.175,.885,.32,1.275);}
.streak-flash.show{opacity:1;transform:translate(-50%,-50%) scale(1.3);}

.ov{position:fixed;inset:0;z-index:100;display:none;background:rgba(2,8,16,.96);backdrop-filter:blur(8px);
  align-items:center;justify-content:center;flex-direction:column;padding:16px;overflow-y:auto;}
.ov.active{display:flex;}
.card{background:linear-gradient(160deg,rgba(0,40,80,.45),rgba(0,20,50,.3));border:1px solid rgba(0,150,255,.12);
  border-radius:18px;padding:24px;backdrop-filter:blur(8px);text-align:center;max-width:440px;width:100%;}
.card+.card{margin-top:12px;}
.t-big{font-family:'Orbitron',sans-serif;font-size:22px;font-weight:800;
  background:linear-gradient(135deg,#00d4ff,#0080ff);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:4px;}
.t-sub{font-size:11px;color:rgba(255,255,255,.35);margin-bottom:18px;}
.fg{margin-bottom:12px;text-align:left;}
.fg label{font-size:10px;font-weight:600;color:rgba(255,255,255,.4);display:block;margin-bottom:4px;}
.fg input,.fg select{width:100%;padding:10px 12px;background:rgba(0,20,50,.6);border:1px solid rgba(0,150,255,.15);
  border-radius:9px;color:#fff;font-size:12px;font-family:'Poppins';outline:none;transition:border .3s;}
.fg input:focus,.fg select:focus{border-color:rgba(0,200,255,.4);}
.fg select option{background:#0a1929;}
.consent{display:flex;align-items:flex-start;gap:7px;margin:14px 0;font-size:9px;color:rgba(255,255,255,.3);line-height:1.45;text-align:left;}
.consent input{margin-top:2px;accent-color:#00d4ff;flex-shrink:0;}
.btn-go{width:100%;padding:12px;border:none;border-radius:10px;background:linear-gradient(135deg,#0080ff,#00d4ff);color:#fff;
  font-family:'Orbitron',sans-serif;font-size:13px;font-weight:700;cursor:pointer;transition:all .3s;}
.btn-go:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(0,128,255,.3);}
.btn-go:disabled{opacity:.3;cursor:not-allowed;transform:none;}
.r-wrap{max-width:900px;width:100%;display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start;}
@media(max-width:700px){.r-wrap{grid-template-columns:1fr;max-width:440px;}}
.score-huge{font-family:'Orbitron',sans-serif;font-size:58px;font-weight:900;line-height:1;
  animation:glow 2s ease-in-out infinite alternate;}
@keyframes glow{0%{text-shadow:0 0 20px rgba(252,211,77,.3);}100%{text-shadow:0 0 40px rgba(252,211,77,.6),0 0 80px rgba(252,211,77,.15);}}
.score-l{font-size:10px;color:rgba(255,255,255,.3);margin-top:2px;}
.pf-n{font-family:'Orbitron',sans-serif;font-size:15px;font-weight:700;margin:8px 0 3px;color:#00d4ff;}
.pf-b{display:inline-block;padding:3px 14px;border-radius:12px;font-size:10px;font-weight:600;}
.tip{text-align:left;padding:9px 12px;background:rgba(0,60,120,.08);border-left:3px solid rgba(0,180,220,.3);
  border-radius:0 8px 8px 0;margin-bottom:6px;font-size:11px;line-height:1.4;color:rgba(255,255,255,.5);}
.tip b{color:#00d4ff;font-weight:600;}
.data-box{margin-top:8px;padding:8px;background:rgba(0,0,0,.3);border-radius:6px;font-size:8px;color:rgba(255,255,255,.2);
  text-align:left;overflow:auto;max-height:80px;font-family:monospace;word-break:break-all;}
.btn-re{margin-top:12px;padding:9px 20px;border:1px solid rgba(0,150,255,.2);background:transparent;color:#60a5fa;
  border-radius:7px;font-size:11px;font-weight:600;cursor:pointer;font-family:'Poppins';transition:all .3s;}
.btn-re:hover{background:rgba(0,100,255,.08);}
@media(max-width:500px){.scenario-story{font-size:11px;}.scenario-ask{font-size:12px;}.opt{font-size:11px;padding:9px 12px;}}
</style>
</head>
<body>
<div class="game">
<div class="bg"></div>
<div class="p" style="width:3px;height:3px;top:8%;left:12%;--d:7s;"></div>
<div class="p" style="width:2px;height:2px;top:18%;left:55%;--d:5s;--dl:1s;"></div>
<div class="p" style="width:2px;height:2px;top:60%;left:7%;--d:8s;--dl:2s;"></div>
<div class="p" style="width:3px;height:3px;top:72%;left:78%;--d:6s;--dl:.5s;"></div>
<div class="p" style="width:2px;height:2px;top:28%;left:90%;--d:7s;--dl:3s;"></div>

<div class="hdr">
  <div class="hdr-logo">AWI<small>Alicante Water Intelligence</small></div>
  <div class="hdr-stats">
    <div class="hdr-s"><div class="hdr-s-v c-trn" id="hT">1/15</div><div class="hdr-s-l">Día</div></div>
    <div class="hdr-s"><div class="hdr-s-v c-str" id="hS">x1</div><div class="hdr-s-l">Racha</div></div>
    <div class="hdr-s"><div class="hdr-s-v c-pts" id="hP">0</div><div class="hdr-s-l">Puntos</div></div>
  </div>
</div>
<div class="prog"><div class="prog-l" id="pL">1/15</div><div class="prog-bar"><div class="prog-fill" id="pF"></div></div></div>

<div class="map-wrap">
  <div id="map"></div>
  <div class="map-info"><div class="map-info-t" id="mT">🗺️ Mapa de Alicante</div><div class="map-info-d" id="mD">Tus decisiones se reflejan en tu barrio.</div></div>
  <div class="map-legend">
    <div class="lg-i"><div class="lg-d" style="background:#4ade80;"></div>Eficiente</div>
    <div class="lg-i"><div class="lg-d" style="background:#fbbf24;"></div>Moderado</div>
    <div class="lg-i"><div class="lg-d" style="background:#f87171;"></div>Alto consumo</div>
    <div class="lg-i"><div class="lg-d" style="background:#c084fc;box-shadow:0 0 6px #c084fc;"></div>Tu barrio</div>
  </div>
  <div class="mascot">
    <div class="mascot-b" id="mascot">¡Bienvenido!</div>
    <svg class="mascot-s" viewBox="0 0 100 100">
      <defs><linearGradient id="gm" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#60d5ff"/><stop offset="100%" stop-color="#0080ff"/></linearGradient></defs>
      <ellipse cx="50" cy="58" rx="24" ry="26" fill="url(#gm)"/>
      <path d="M50 22 C50 22 32 46 32 58" fill="url(#gm)"/><path d="M50 22 C50 22 68 46 68 58" fill="url(#gm)"/>
      <circle cx="42" cy="52" r="3.5" fill="#fff"/><circle cx="58" cy="52" r="3.5" fill="#fff"/>
      <circle cx="43" cy="51" r="1.8" fill="#1a1a2e"/><circle cx="59" cy="51" r="1.8" fill="#1a1a2e"/>
      <path d="M43 63 Q50 68 57 63" fill="none" stroke="#fff" stroke-width="1.5"/>
    </svg>
  </div>
</div>

<div class="interact">
  <div class="q-scroll" id="qa"></div>
  <div class="bot-bar">
    <div class="bot-l">💧 <strong id="litros">—</strong> litros/día</div>
    <span id="btnN" style="font-size:10px;color:rgba(255,255,255,.2);"></span>
  </div>
</div>

<div class="streak-flash" id="sf"></div>

<!-- FEEDBACK OVERLAY -->
<div class="fb-ov" id="fbOv">
  <div class="fb-card">
    <div class="fb-icon" id="fbIcon">💧</div>
    <div class="fb-label" id="fbLabel">Impacto de tu decisión</div>
    <div class="fb-liters" id="fbLiters">~80 L/día</div>
    <div class="fb-msg" id="fbMsg">Dato de impacto</div>
    <div class="fb-pts" id="fbPts">+65 puntos</div>
    <button class="fb-btn" onclick="closeFb()">Continuar →</button>
  </div>
</div>

<!-- WELCOME -->
<div class="ov active" id="ovW">
  <div class="card">
    <svg width="56" height="56" viewBox="0 0 100 100" style="margin-bottom:8px;">
      <ellipse cx="50" cy="58" rx="26" ry="28" fill="url(#gm)"/>
      <path d="M50 18 C50 18 30 46 30 58" fill="url(#gm)"/><path d="M50 18 C50 18 70 46 70 58" fill="url(#gm)"/>
      <circle cx="42" cy="52" r="4" fill="#fff"/><circle cx="58" cy="52" r="4" fill="#fff"/>
      <circle cx="43" cy="51" r="2" fill="#1a1a2e"/><circle cx="59" cy="51" r="2" fill="#1a1a2e"/>
      <ellipse cx="50" cy="64" rx="6" ry="3" fill="none" stroke="#fff" stroke-width="1.5" opacity=".8"/>
    </svg>
    <div class="t-big">Alicante Water Intelligence</div>
    <div class="t-sub">Simula una semana gestionando el agua de tu hogar. Toma decisiones y descubre tu perfil.</div>
    <div class="fg"><label>Tu nombre</label><input type="text" id="fn" placeholder="Nombre"></div>
    <div class="fg"><label>Tu barrio</label><select id="fb"><option value="">Selecciona...</option></select></div>
    <div class="consent"><input type="checkbox" id="fc"><span>Acepto que mis respuestas se usen de forma agregada para mejorar la gestión del agua en Alicante.</span></div>
    <button class="btn-go" id="bg" disabled>🚀 Comenzar</button>
  </div>
</div>

<!-- RESULTS -->
<div class="ov" id="ovR">
  <div class="r-wrap">
    <div style="display:flex;flex-direction:column;gap:12px;">
      <div class="card">
        <div class="score-huge" id="rS" style="background:linear-gradient(135deg,#fcd34d,#f59e0b);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">0</div>
        <div class="score-l">Eco Score</div>
        <div class="pf-n" id="rP"></div><div class="pf-b" id="rB"></div>
        <div style="margin-top:10px;font-size:11px;color:rgba(255,255,255,.3);">
          Consumo: <strong id="rL" style="color:#00d4ff;"></strong> L/día · Racha: <strong id="rM" style="color:#f472b6;"></strong></div>
      </div>
      <div class="card" style="text-align:left;">
        <div style="font-family:'Orbitron';font-size:9px;font-weight:700;color:rgba(255,255,255,.2);text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">📦 Datos capturados</div>
        <div class="data-box" id="rD"></div>
      </div>
      <div style="text-align:center;"><button class="btn-re" onclick="location.reload()">🔄 Jugar de nuevo</button></div>
    </div>
    <div class="card" style="text-align:left;">
      <div style="font-family:'Orbitron';font-size:9px;font-weight:700;color:#00d4ff;text-transform:uppercase;letter-spacing:1.5px;margin-bottom:8px;">📊 Tu análisis completo</div>
      <div id="rT"></div>
    </div>
  </div>
</div>
</div>

<script>
''' + geojson_js + r'''

const BARRIOS=["Albufereta","Alipark","Altozano","Benalúa","Cabo de las Huertas","Campoamor","Carolinas Altas","Carolinas Bajas","Casco Antiguo","Centro","Ciudad de Asís","Ciudad Jardín","Colonia Requena","Condomina","Divina Pastora","El Palmeral","Florida Alta","Florida Baja","Garbinet","Juan XXIII","Lo Morant","Los Ángeles","Mercado","PAU 1","PAU 2","Playa San Juan","Polígono Babel","Polígono San Blas","Rabasa","Rabal Roig","Rebolledo","San Agustín","San Antón","San Blas","San Fernando","San Gabriel","Serra Grossa","Sidi Ifni","Tabarca","Tómbola","Verdegás","Villafranqueza","Virgen del Carmen","Virgen del Remedio","Vistahermosa"].sort();

/*
 ANÁLISIS PSICOLÓGICO DE CADA PREGUNTA:
 - Preguntas directas (1-3): necesarias para datos duros, integradas como "setup" narrativo
 - Preguntas indirectas (4-15): escenarios ficticios donde la decisión revela el hábito real
 - Cada pregunta tiene un "impact" con litros concretos para el feedback popup
 - Se eliminaron preguntas redundantes (ej: edad aporta poco al modelo de consumo)
 - Se añadió pregunta de mascotas (alto impacto predictivo: +5-15L/día)
 - Se mejoró la de climatización (más matices, menos sesgo social)
*/
const QS=[
// BLOQUE 1: SETUP (directas, necesarias)
{id:1,icon:"🏠",title:"Mudanza a Alicante",
 story:"Te acaban de trasladar a Alicante por trabajo. El agente inmobiliario te enseña opciones. Tu pareja opina, tus hijos (si los tienes) también.",
 ask:"¿Qué vivienda se parece más a la tuya?",
 mascot:"Tu tipo de hogar define el consumo base.",
 impact:{icon:"🏠",label:"Consumo base del hogar",good:"~100 L/día",mid:"~200 L/día",bad:"~350 L/día"},
 opts:[
   {t:"🏢 Apartamento",v:{n_hab:1.5,tipo:"piso",jardin:false,piscina:"no"},p:60,imp:"good",litros:"~100 L/día base",msg:"Hogar compacto = consumo base bajo. Buen punto de partida."},
   {t:"🏡 Adosado",v:{n_hab:3.5,tipo:"adosado",jardin:true,piscina:"no"},p:45,imp:"mid",litros:"~200 L/día base",msg:"Más personas + terraza con plantas. El riego puede sumar bastante."},
   {t:"🏊 Chalet",v:{n_hab:5,tipo:"chalet",jardin:true,piscina:"comunitaria"},p:28,imp:"bad",litros:"~350 L/día base",msg:"Jardín grande + piscina + familia. Es el perfil de mayor consumo exterior."}
 ]},

{id:2,icon:"👨‍👩‍👧‍👦",title:"La mudanza continúa",
 story:"Ya estás instalándote. El fontanero te pregunta cuántos baños necesitas preparar y tu pareja está contando cuántas toallas comprar.",
 ask:"¿Cuántas personas vivís en la casa?",
 mascot:"Cada persona suma ~50L/día de consumo.",
 impact:{icon:"👥",label:"Personas en el hogar"},
 opts:[
   {t:"Solo yo — una toalla basta",v:{n_hab:1},p:50,imp:"good",litros:"~50 L/persona",msg:"Vivir solo minimiza el consumo total del hogar."},
   {t:"Somos 2 — pareja o compañero/a",v:{n_hab:2},p:50,imp:"good",litros:"~100 L total",msg:"Dos personas con buenos hábitos es muy eficiente."},
   {t:"Familia de 3 o 4",v:{n_hab:3.5},p:50,imp:"mid",litros:"~175 L total",msg:"Familia media alicantina. Cada hábito se multiplica."},
   {t:"5 o más — familia numerosa",v:{n_hab:5.5},p:50,imp:"mid",litros:"~275 L total",msg:"Familia grande: las lavadoras y duchas se acumulan rápido."}
 ]},

// BLOQUE 2: RUTINAS (indirectas, alta relevancia predictiva)
{id:3,icon:"⏰",title:"Lunes: alarma a las 6:45",
 story:"Primer lunes del mes. Suena la alarma. Hoy tienes una reunión importante a las 8:30 y el tráfico de la Vía Parque es impredecible. Tu compañero/a aún duerme.",
 ask:"¿Cómo empieza tu mañana?",
 mascot:"La ducha matutina es el 34% del consumo doméstico.",
 impact:{icon:"🚿",label:"Gasto en ducha matutina"},
 opts:[
   {t:"🏃 Ducha relámpago de 3 min, café de pie, salgo corriendo",v:{ducha_dur:"corta",ritmo:"rapido"},p:70,imp:"good",litros:"~25 L",msg:"Solo 25 litros. Eso son 9.000L al año de ahorro vs una ducha de 10 min."},
   {t:"☕ Ducha tranquila de 8-10 min y desayuno con calma",v:{ducha_dur:"media",ritmo:"normal"},p:42,imp:"mid",litros:"~80 L",msg:"80 litros cada mañana. Al mes son 2.400 litros solo en duchas."},
   {t:"🛁 Madrugo extra para baño largo. Lo necesito para funcionar",v:{ducha_dur:"larga",ritmo:"pausado"},p:18,imp:"bad",litros:"~180 L",msg:"Un baño completo gasta 150-200 litros. Como 7 duchas rápidas."},
   {t:"🚶 No me ducho por la mañana",v:{ducha_dur:"ninguna",ritmo:"sin_ducha"},p:30,imp:"mid",litros:"0 L",msg:"Sin ducha matutina. Ahorras agua, pero recuerda hidratarte y refrescarte de otra forma."}
  ]},

{id:4,icon:"🌙",title:"Miércoles: llegas reventado/a",
 story:"20:30. Llegas oliendo a metro y a oficina. Tu serie favorita empieza en 15 min. El sofá te llama con su canto de sirena.",
 ask:"¿Qué haces antes de tirarte al sofá?",
 mascot:"¿Una ducha o dos al día? La diferencia son 25.000L al año.",
 impact:{icon:"🌙",label:"Ducha nocturna"},
 opts:[
   {t:"🛋️ Directo al sofá. Ya me duché esta mañana",v:{duchas_dia:1},p:60,imp:"good",litros:"+0 L extra",msg:"Cero litros extra. Tu ducha matutina es suficiente."},
   {t:"🚿 Ducha exprés de 3 min y a la serie",v:{duchas_dia:2,noche_dur:"corta"},p:44,imp:"mid",litros:"+25 L extra",msg:"25L extra al día. Al año son 9.000L más en duchas."},
   {t:"✨ Baño con velas. Es mi momento zen del día",v:{duchas_dia:2,noche_dur:"larga"},p:12,imp:"bad",litros:"+180 L extra",msg:"180L extra cada noche. Al año son 65.000L solo en baños nocturnos."}
 ]},

{id:5,icon:"👕",title:"Sábado: el cesto explota",
 story:"Abres el cesto de la ropa y desborda. Tu pareja grita desde el baño: '¡No quedan toallas limpias!'. La lavadora te mira fijamente desde la galería.",
 ask:"¿Cuál es tu estrategia con la colada?",
 mascot:"Cada ciclo de lavadora gasta ~50 litros de agua.",
 impact:{icon:"👕",label:"Consumo semanal en lavadoras"},
 opts:[
   {t:"📦 Lleno a tope y pongo 1-2 cargas esta semana",v:{lav_freq:"baja",lav_carga:"llena"},p:68,imp:"good",litros:"~75 L/semana",msg:"75L a la semana en lavadoras. Máxima eficiencia por litro."},
   {t:"🔄 Pongo 3-4 lavadoras, intento que vayan bastante llenas",v:{lav_freq:"media",lav_carga:"media"},p:42,imp:"mid",litros:"~175 L/semana",msg:"175L semanales. Si llenas más cada carga podrías bajar a 100L."},
   {t:"✨ Lavadora casi a diario con poca ropa. Todo siempre impecable",v:{lav_freq:"alta",lav_carga:"parcial"},p:15,imp:"bad",litros:"~350 L/semana",msg:"350L a la semana. Las cargas parciales gastan casi lo mismo que las llenas."}
 ]},

{id:6,icon:"🍳",title:"Viernes noche: cena improvisada",
 story:"Cuatro amigos aparecen sin avisar con cervezas y ganas de pasta. Cocinas para seis. Al terminar la cocina parece un campo de batalla: sartenes, ollas, 12 platos, vasos por todas partes.",
 ask:"¿Cómo atacas el desastre de la cocina?",
 mascot:"¿Sabías que el grifo abierto gasta 12 litros por minuto?",
 impact:{icon:"🍽️",label:"Agua para fregar"},
 opts:[
   {t:"🍽️ Todo al lavavajillas. Para eso existe",v:{lavav:true,fregar:"eficiente"},p:62,imp:"good",litros:"~12 L",msg:"El lavavajillas lleno gasta solo 12L. Más eficiente que cualquier friegue a mano."},
   {t:"🫧 Enjabono todo junto en un barreño y aclaro de golpe",v:{lavav:false,fregar:"cuidadoso"},p:54,imp:"mid",litros:"~25 L",msg:"25L con técnica de barreño. Mucho mejor que grifo corriendo."},
   {t:"💨 Friego rápido con el grifo abierto. Quiero volver con mis amigos",v:{lavav:false,fregar:"grifo_abierto"},p:10,imp:"bad",litros:"~180 L",msg:"15 min de grifo abierto = 180 litros. Casi una bañera entera."},
   {t:"😴 Lo dejo en remojo y mañana ya veremos",v:{lavav:false,fregar:"remojo"},p:30,imp:"mid",litros:"~40 L (remojo)",msg:"El remojo usa agua, pero al menos ablanda la grasa para fregar menos después."}
 ]},

// BLOQUE 3: CLIMA Y ESTACIONALIDAD (alto valor predictivo para Alicante)
{id:7,icon:"🔥",title:"Ola de calor: 39°C",
 story:"Julio. AEMET activa alerta naranja. Sales a por pan y el asfalto derrite las chanclas. Tu vecino riega el césped a las 14h bajo un sol criminal. Vuelves sudando.",
 ask:"¿Cómo sobrevives dentro de casa?",
 mascot:"En verano el consumo de agua en Alicante sube un 35%.",
 impact:{icon:"🌡️",label:"Impacto energético + agua"},
 opts:[
   {t:"🌀 Persianas, ventilador y barreño de agua fría para los pies",v:{ac:"ninguno",tolerancia:"alta"},p:64,imp:"good",litros:"+5 L/día",msg:"Sin AC y con trucos caseros. Gasto de agua mínimo."},
   {t:"❄️ AC a 25°C solo en el salón, de 14h a 19h",v:{ac:"moderado",tolerancia:"media"},p:48,imp:"mid",litros:"+8 L/día",msg:"AC moderado: consume energía pero el impacto en agua es indirecto."},
   {t:"🥶 AC central a 22°C todo el día en toda la casa",v:{ac:"intensivo",tolerancia:"baja"},p:15,imp:"bad",litros:"+15 L/día",msg:"AC a tope todo el día. Las centrales eléctricas necesitan agua para generar esa energía."}
 ]},

{id:8,icon:"☀️",title:"Domingo perfecto de agosto",
 story:"34°C. Tu amigo llama: '¿playa o piscina?'. Tu pareja vota sofá con AC. El gato te mira con cara de calor desde la ventana.",
 ask:"¿Plan ideal para el domingo?",
 mascot:"El ocio de verano marca la diferencia en consumo estacional.",
 impact:{icon:"☀️",label:"Impacto del ocio"},
 opts:[
   {t:"🏖️ Playa del Postiguet desde primera hora. El mar es gratis",v:{ocio:"playa",piscina_uso:false},p:58,imp:"good",litros:"+0 L extra",msg:"La playa no gasta agua potable. Tu piscina infinita y gratuita."},
   {t:"🏊 Piscina de la urbanización toda la mañana",v:{ocio:"piscina",piscina_uso:true},p:32,imp:"mid",litros:"+20 L (evaporación)",msg:"La piscina evapora 3-5mm al día en verano. Son cientos de litros diarios."},
   {t:"🎬 Sofá, AC y maratón de series. Fuera quema",v:{ocio:"interior",piscina_uso:false},p:44,imp:"mid",litros:"+8 L (AC indirecto)",msg:"Poco gasto de agua directo, pero el AC consume energía."},
   {t:"🏔️ Escapada a la Sierra de Aitana. Aire fresco natural",v:{ocio:"montaña",piscina_uso:false},p:52,imp:"good",litros:"+0 L extra",msg:"Fuera de casa todo el día = consumo cero en tu hogar. Y naturaleza gratis."}
 ]},

// BLOQUE 4: MANTENIMIENTO (crucial para predicción de fugas)
{id:9,icon:"⚠️",title:"¡Alerta! Mancha en la pared",
 story:"Martes por la mañana. Al entrar al baño ves una mancha oscura de humedad en la pared que AYER no estaba. El grifo del lavabo hace un ruidito raro. Tu pareja dice 'no será nada'.",
 ask:"¿Cómo reaccionas?",
 mascot:"⚠️ Las fugas ocultas pierden hasta 100 litros al día.",
 impact:{icon:"⚠️",label:"Impacto de la fuga"},
 opts:[
   {t:"🔧 Llamo al fontanero HOY. Corto el agua de paso si puedo",v:{fuga_reac:"rapida",mant:"alto"},p:75,imp:"good",litros:"0 L perdidos",msg:"Reacción inmediata. Has evitado perder 30-100 litros al día."},
   {t:"📸 Le hago foto y la vigilo. Si crece en 3 días, actúo",v:{fuga_reac:"observar",mant:"medio"},p:32,imp:"mid",litros:"~90-300 L perdidos",msg:"3 días de espera × 30-100L/día = hasta 300L desperdiciados."},
   {t:"🤷 Pinto encima. Seguro que es condensación",v:{fuga_reac:"ignorar",mant:"bajo"},p:5,imp:"bad",litros:"~11.000 L/año",msg:"Una fuga ignorada pierde 30L/día. Al año: 11.000 litros. Como 55 bañeras."}
 ]},

{id:10,icon:"📱",title:"La factura sospechosa",
 story:"Notificación en el móvil: 'Tu factura de agua: 67€'. El mes pasado fueron 45€. No has cambiado nada. Tu pareja dice 'será un error de la compañía'.",
 ask:"¿Qué haces?",
 mascot:"Una subida del 30% sin cambiar rutina = probable fuga oculta.",
 impact:{icon:"📱",label:"Reacción a anomalía"},
 opts:[
   {t:"🔍 Reviso grifos, cisterna y contador para descartar fuga",v:{factura_reac:"investigar",fugas_aw:"alta"},p:62,imp:"good",litros:"Posible ahorro: 30 L/día",msg:"Investigar pronto puede detectar una fuga que pierde 30+ L/día."},
   {t:"🤔 Será cosa del verano. Si el mes que viene baja, genial",v:{factura_reac:"esperar",fugas_aw:"media"},p:28,imp:"mid",litros:"Riesgo: 900 L/mes",msg:"Un mes de espera con fuga = 900L perdidos. Y la factura seguirá subiendo."},
   {t:"💸 Ni la abro. Pago por domiciliación y me olvido",v:{factura_reac:"no_mira",fugas_aw:"baja"},p:8,imp:"bad",litros:"Riesgo: miles de L/año",msg:"Sin vigilar la factura, una fuga puede pasar meses sin detectarse."}
 ]},

// BLOQUE 5: MICROHÁBITOS (predictores sutiles pero valiosos)
{id:11,icon:"🪥",title:"El debate del grifo",
 story:"Noche. Te cepillas los dientes junto a tu pareja. Al acabar, te dice: '¿llevas todo este rato con el grifo abierto? Son 2 minutos'. Tú miras el grifo y piensas...",
 ask:"La verdad: ¿qué haces normalmente?",
 mascot:"Este pequeño gesto revela mucho de tus hábitos.",
 impact:{icon:"🪥",label:"Agua al cepillarte"},
 opts:[
   {t:"Siempre lo cierro. Solo abro para enjuagar",v:{grifo_dientes:"cierra"},p:64,imp:"good",litros:"~0.5 L",msg:"Medio litro por cepillado. Al año ahorras 17.000L vs dejarlo abierto."},
   {t:"Lo dejo abierto... nunca lo había pensado la verdad",v:{grifo_dientes:"abierto"},p:12,imp:"bad",litros:"~24 L",msg:"24 litros cada vez que te cepillas. Son 17.500 litros al año."},
   {t:"Uso un vaso de agua. Truco de mi abuela",v:{grifo_dientes:"vaso"},p:68,imp:"good",litros:"~0.2 L",msg:"Solo un vaso. La técnica más eficiente que existe. Tu abuela era sabia."}
 ]},

{id:12,icon:"🥗",title:"Hora de cocinar",
 story:"Estás preparando una ensalada. Sacas lechuga, tomates y pimientos de la nevera. Todo tiene que lavarse bien antes de cortar.",
 ask:"¿Cómo lavas la verdura?",
 mascot:"Un gesto diario que se acumula: 365 veces al año.",
 impact:{icon:"🥗",label:"Agua para lavar alimentos"},
 opts:[
   {t:"🌱 En un bol con agua. Luego uso esa agua para las plantas",v:{lavar_fruta:"bol_reutil",reutiliza:true},p:68,imp:"good",litros:"~3 L (reutilizados)",msg:"3 litros que luego riegan las plantas. Doble uso, cero desperdicio."},
   {t:"🥣 En un bol con agua limpia",v:{lavar_fruta:"bol"},p:52,imp:"mid",litros:"~5 L",msg:"5 litros por lavado. Mejor que el grifo, pero el agua se tira."},
   {t:"🚰 Bajo el grifo directo. Es más rápido",v:{lavar_fruta:"grifo"},p:18,imp:"bad",litros:"~20 L",msg:"20 litros solo lavando verdura. 4 veces más que con un bol."}
 ]},

// BLOQUE 6: EXTERIOR Y MASCOTAS (variables con alto poder predictivo que faltaban)
{id:13,icon:"🌱",title:"La terraza moribunda",
 story:"Llevas 10 días sin regar. Las plantas de la terraza están entre la vida y la muerte. Tu vecina (con un jardín de revista) te mira con compasión mientras riega las suyas con manguera a las 14h.",
 ask:"¿Cuál es tu situación real con las plantas?",
 mascot:"Un jardín puede gastar más agua que todas las duchas del hogar.",
 impact:{icon:"🌱",label:"Consumo en riego"},
 opts:[
   {t:"🏙️ No tengo plantas. Ni cactus. Cero complicaciones",v:{plantas:"no",riego:"no"},p:52,imp:"good",litros:"+0 L",msg:"Sin plantas = cero consumo exterior. Práctico."},
   {t:"🪴 Pocas macetas de interior. Las riego cuando se acuerdan de mí",v:{plantas:"pocas",riego:"bajo"},p:50,imp:"good",litros:"+5 L/semana",msg:"Macetas de interior: consumo mínimo. Bien gestionado."},
   {t:"🌺 Terraza llena. Riego de noche con regadera, gota a gota",v:{plantas:"terraza",riego:"moderado"},p:42,imp:"mid",litros:"+50 L/semana",msg:"50L/semana en riego. Regar de noche reduce la evaporación un 30%."},
   {t:"🏡 Jardín con césped y huerto. Riego automático cada día",v:{plantas:"jardin",riego:"alto"},p:20,imp:"bad",litros:"+300 L/semana",msg:"300L/semana solo en riego. El césped en clima mediterráneo es muy intensivo."}
 ]},

{id:14,icon:"🐕",title:"El nuevo miembro de la familia",
 story:"Tu hija lleva meses pidiendo un perro. Al final habéis adoptado a un labrador de 2 años que se llama Nube. Es adorable... y le encanta el barro.",
 ask:"¿Tienes mascotas en casa?",
 mascot:"Las mascotas suman agua: bebida, baños, limpieza.",
 impact:{icon:"🐕",label:"Consumo por mascotas"},
 opts:[
   {t:"🚫 No tenemos mascotas",v:{mascotas:"no"},p:50,imp:"good",litros:"+0 L",msg:"Sin mascotas, sin consumo extra. Neutral."},
   {t:"🐱 Un gato (o animal pequeño). Bajo mantenimiento",v:{mascotas:"gato"},p:50,imp:"good",litros:"+2 L/día",msg:"Los gatos gastan muy poca agua. Apenas 2L al día con bebida y limpieza."},
   {t:"🐕 Un perro mediano-grande. Necesita paseos y baños",v:{mascotas:"perro"},p:42,imp:"mid",litros:"+10 L/día",msg:"Bebida (1-3L) + baño quincenal (40L) + limpieza = ~10L/día de media."},
   {t:"🐕🐕 Varios animales: perros, gatos...",v:{mascotas:"varios"},p:34,imp:"mid",litros:"+20 L/día",msg:"Varios animales pueden sumar 20+ litros diarios entre bebida, baños y limpieza."}
 ]},

// BLOQUE 7: COMPROMISO (perfil motivacional)
{id:15,icon:"🌍",title:"El futuro del agua",
 story:"2027. El Ayuntamiento lanza un programa piloto. Como ciudadano, puedes elegir una innovación para tu barrio. Tu voto cuenta.",
 ask:"¿Qué innovación te gustaría?",
 mascot:"¡Última misión! Tu elección cierra tu perfil.",
 impact:{icon:"🌍",label:"Tu visión del futuro"},
 opts:[
   {t:"📱 App con consumo en tiempo real y alertas de fugas",v:{motiv:"tech",tech:"alto"},p:55,imp:"good",litros:"Ahorro potencial: -15%",msg:"Los usuarios con monitor reducen su consumo un 15% de media."},
   {t:"💰 Descuento automático si reduzco un 10%",v:{motiv:"economica",tech:"medio"},p:55,imp:"good",litros:"Ahorro potencial: -10%",msg:"El incentivo económico funciona. Ahorro directo en tu factura."},
   {t:"🏘️ Ranking entre barrios con premios mensuales",v:{motiv:"social",tech:"medio"},p:55,imp:"good",litros:"Ahorro potencial: -12%",msg:"La competición sana entre barrios genera cambios colectivos."},
   {t:"🌿 Asesor de agua gratuito que visite mi casa",v:{motiv:"presencial",tech:"bajo"},p:55,imp:"good",litros:"Ahorro potencial: -20%",msg:"Las visitas personalizadas son las que más ahorro generan: hasta un 20%."}
 ]}
];

let S={name:"",barrio:"",turn:0,pts:0,streak:1,maxS:1,vars:{},ans:[],litros:120};
let map,geoLayer,userLayer;

(function(){
  const s=document.getElementById('fb');
  BARRIOS.forEach(b=>{const o=document.createElement('option');o.value=b;o.textContent=b;s.appendChild(o);});
  const chk=()=>document.getElementById('bg').disabled=!(document.getElementById('fn').value.trim()&&document.getElementById('fb').value&&document.getElementById('fc').checked);
  document.getElementById('fn').oninput=chk;document.getElementById('fb').onchange=chk;document.getElementById('fc').onchange=chk;
  document.getElementById('bg').onclick=start;
  initMap();
})();

function initMap(){
  map=L.map('map',{zoomControl:false,attributionControl:false,center:[38.3452,-0.4815],zoom:12,minZoom:11,maxZoom:15,dragging:true,scrollWheelZoom:false});
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',{subdomains:'abcd'}).addTo(map);
  geoLayer=L.geoJSON(GJ,{
    style:function(){return{fillColor:'#22735a',fillOpacity:.4,color:'rgba(60,200,120,.35)',weight:1.5};},
    onEachFeature:function(f,l){}
  }).addTo(map);
}

function highlightBarrio(){
  if(!geoLayer)return;
  const target=S.barrio.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  geoLayer.eachLayer(function(l){
    const bn=(l.feature.properties.b||'').toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
    if(bn.includes(target)||target.includes(bn.split(' - ')[0])||target.includes(bn.split(' ')[0])){
      l._usr=true;userLayer=l;
      l.setStyle({fillColor:'#c084fc',fillOpacity:.55,color:'#c084fc',weight:3});
      map.fitBounds(l.getBounds(),{padding:[30,30],maxZoom:14});
    }
  });
}

function updateMap(){
  if(!userLayer)return;
  const maxSoFar=QS.slice(0,S.turn+1).reduce((s,q)=>s+Math.max(...q.opts.map(o=>o.p)),0);
  const ratio=maxSoFar>0?S.pts/maxSoFar:1;
  let col;
  if(ratio>.78)col='#4ade80';
  else if(ratio>.6)col='#a3e635';
  else if(ratio>.45)col='#fbbf24';
  else if(ratio>.3)col='#fb923c';
  else col='#f87171';
  userLayer.setStyle({fillColor:col,fillOpacity:.55,color:col,weight:3});
}

function start(){
  S.name=document.getElementById('fn').value.trim();
  S.barrio=document.getElementById('fb').value;
  S.ts=new Date().toISOString();
  document.getElementById('ovW').classList.remove('active');
  highlightBarrio();
  render();
}

function render(){
  const q=QS[S.turn];
  document.getElementById('hT').textContent=`${S.turn+1}/${QS.length}`;
  document.getElementById('hS').textContent=`x${S.streak}`;
  document.getElementById('hP').textContent=S.pts;
  document.getElementById('pL').textContent=`${S.turn+1}/${QS.length}`;
  document.getElementById('pF').style.width=`${S.turn/QS.length*100}%`;
  document.getElementById('mascot').textContent=q.mascot;
  document.getElementById('mT').textContent=`📍 ${S.barrio}`;
  document.getElementById('mD').textContent=`Día ${S.turn+1} — ${q.title}`;
  updLitros();

  let h=`<div class="scenario-header"><div class="scenario-icon">${q.icon}</div><div class="scenario-title">${q.title}</div></div>`;
  h+=`<div class="scenario-story">${q.story}</div>`;
  h+=`<div class="scenario-ask">${q.ask}</div><div class="opts">`;
  q.opts.forEach((o,i)=>{h+=`<div class="opt" onclick="pick(${i})">${o.t}</div>`;});
  h+=`</div>`;
  document.getElementById('qa').innerHTML=h;
  document.getElementById('qa').scrollTop=0;
}

function pick(i){
  const q=QS[S.turn],o=q.opts[i];
  document.querySelectorAll('.opt').forEach((el,j)=>{if(j===i)el.classList.add('picked');else el.classList.add('faded');});

  const maxP=Math.max(...q.opts.map(x=>x.p));
  const minP=Math.min(...q.opts.map(x=>x.p));
  const isGood=o.p>=(maxP+minP)/2;// above median = streak up
  if(isGood){S.streak=Math.min(S.streak+1,5);}else{S.streak=1;}
  if(S.streak>S.maxS)S.maxS=S.streak;
  const bonus=S.streak>=2?S.streak*8:0;
  const earned=o.p+bonus;
  S.pts+=earned;
  Object.assign(S.vars,o.v);
  S.ans.push({id:q.id,tag:q.title,chosen:i,pts:earned,raw:o.p});

  // Show feedback overlay with impact
  setTimeout(()=>showFeedback(q,o,earned),350);
}

function showFeedback(q,o,earned){
  document.getElementById('fbIcon').textContent=q.impact.icon;
  document.getElementById('fbLabel').textContent=q.impact.label;
  const lEl=document.getElementById('fbLiters');
  lEl.textContent=o.litros;
  lEl.className='fb-liters '+o.imp;
  document.getElementById('fbMsg').textContent=o.msg;
  document.getElementById('fbPts').textContent=`+${earned} puntos`;
  if(S.streak>=3)document.getElementById('fbPts').textContent+=` 🔥 Racha x${S.streak}!`;
  document.getElementById('fbOv').classList.add('show');
}

function closeFb(){
  document.getElementById('fbOv').classList.remove('show');
  document.getElementById('hP').textContent=S.pts;
  document.getElementById('hS').textContent=S.streak>=2?`x${S.streak}`:'';
  updLitros();
  updateMap();
  if(S.streak>=3){
    var el=document.getElementById('sf');
    el.textContent='x'+S.streak+' RACHA!';
    el.classList.add('show');setTimeout(()=>el.classList.remove('show'),1200);
  }
  // Auto-advance to next turn
  setTimeout(()=>{S.turn++;if(S.turn<QS.length)render();else results();},S.streak>=3?1300:300);
}

function updLitros(){
  const v=S.vars;let L=50;
  if(v.n_hab)L=50*v.n_hab;
  if(v.ducha_dur==='corta')L+=15*(v.n_hab||1);
  else if(v.ducha_dur==='larga')L+=50*(v.n_hab||1);
  else if(v.ducha_dur==='media')L+=30*(v.n_hab||1);
  if(v.duchas_dia>=2)L+=25;if(v.lav_freq==='alta')L+=30;else if(v.lav_freq==='media')L+=15;
  if(v.ac==='intensivo')L+=15;if(v.riego==='alto')L+=45;else if(v.riego==='moderado')L+=15;
  if(v.grifo_dientes==='abierto')L+=5*(v.n_hab||1);if(v.fregar==='grifo_abierto')L+=20;
  if(v.piscina==='comunitaria')L+=10;if(v.piscina==='privada')L+=30;
  if(v.mascotas==='perro')L+=10;else if(v.mascotas==='varios')L+=20;
  S.litros=Math.round(L);
  if(S.turn>0)document.getElementById('litros').textContent=S.litros;
}

function results(){
  document.getElementById('pF').style.width='100%';
  const rawMax=QS.reduce((s,q)=>s+Math.max(...q.opts.map(o=>o.p)),0);
  const myRaw=S.ans.reduce((s,a)=>s+a.raw,0);
  const score=Math.min(100,Math.round(myRaw/rawMax*100));
  let pf,bd,bg,cl;
  if(score>=75){pf="Guardián del Agua 🛡️";bd="Eficiente";bg="rgba(0,200,100,.12)";cl="#4ade80";}
  else if(score>=45){pf="Ciudadano Consciente 💧";bd="Moderado";bg="rgba(0,100,255,.12)";cl="#60a5fa";}
  else{pf="Consumidor Intensivo 🌊";bd="Margen de mejora";bg="rgba(255,180,0,.12)";cl="#fbbf24";}
  document.getElementById('ovR').classList.add('active');
  document.getElementById('rP').textContent=pf;
  const b=document.getElementById('rB');b.textContent=bd;b.style.background=bg;b.style.color=cl;
  document.getElementById('rL').textContent=S.litros;document.getElementById('rM').textContent='x'+S.maxS;
  let c=0;const si=setInterval(()=>{c++;document.getElementById('rS').textContent=c;if(c>=score)clearInterval(si);},22);

  // === ANÁLISIS DETALLADO ===
  const v=S.vars;

  // Lo que haces BIEN
  const goods=[];
  if(v.ducha_dur==='corta')goods.push({i:"🚿",t:"Ducha express",d:"Solo ~25L por ducha. Ahorras 20.000L al año vs duchas largas."});
  if(v.duchas_dia===1)goods.push({i:"🌙",t:"Una ducha al día",d:"Evitas 9.000L extra al año."});
  if(v.lav_freq==='baja')goods.push({i:"👕",t:"Lavadoras llenas",d:"Máxima eficiencia: ~75L/semana en coladas."});
  if(v.lavav===true)goods.push({i:"🍽️",t:"Usas lavavajillas",d:"Solo 12L por ciclo vs 180L fregando con grifo abierto."});
  if(v.fregar==='cuidadoso')goods.push({i:"🫧",t:"Friegas con barreño",d:"Ahorras 150L por friegue vs grifo corriendo."});
  if(v.fuga_reac==='rapida')goods.push({i:"🔧",t:"Reacción rápida a fugas",d:"Evitas perder 11.000L al año por una fuga ignorada."});
  if(v.fugas_aw==='alta')goods.push({i:"📱",t:"Vigilas la factura",d:"Detectas anomalías antes de que se conviertan en problemas."});
  if(v.grifo_dientes==='cierra'||v.grifo_dientes==='vaso')goods.push({i:"🪥",t:"Grifo cerrado al cepillarte",d:"Ahorras 17.500L al año con este simple gesto."});
  if(v.reutiliza===true)goods.push({i:"♻️",t:"Reutilizas agua",d:"El agua de lavar verdura sirve para regar. Doble uso."});
  if(v.ac==='ninguno')goods.push({i:"🌀",t:"Sin aire acondicionado",d:"Menos consumo energético y menor huella hídrica indirecta."});

  // Lo que puedes MEJORAR (con litros concretos ahorrables)
  const bads=[];let ahorro_potencial=0;
  if(v.ducha_dur==='larga'){bads.push({i:"🚿",t:"Duchas demasiado largas",d:"Pasar de baño (180L) a ducha de 5 min (40L) ahorraría <b>140L/día → 51.000L/año</b>.",save:140});ahorro_potencial+=140;}
  else if(v.ducha_dur==='media'){bads.push({i:"🚿",t:"Podrías acortar la ducha",d:"Reducir de 10 a 5 min ahorraría <b>40L/día → 14.600L/año</b>.",save:40});ahorro_potencial+=40;}
  if(v.duchas_dia>=2&&v.noche_dur==='larga'){bads.push({i:"🌙",t:"Baño nocturno",d:"Cambiar el baño nocturno por ducha rápida ahorraría <b>155L/día → 56.500L/año</b>.",save:155});ahorro_potencial+=155;}
  else if(v.duchas_dia>=2){bads.push({i:"🌙",t:"Dos duchas al día",d:"Eliminar la segunda ducha ahorraría <b>25L/día → 9.000L/año</b>.",save:25});ahorro_potencial+=25;}
  if(v.lav_freq==='alta'){bads.push({i:"👕",t:"Lavadoras con poca carga",d:"Pasar a cargas completas ahorraría <b>275L/semana → 14.300L/año</b>.",save:39});ahorro_potencial+=39;}
  if(v.fregar==='grifo_abierto'){bads.push({i:"🍽️",t:"Friegas con grifo abierto",d:"Usar barreño o lavavajillas ahorraría <b>150L/friegue → 54.000L/año</b>.",save:150});ahorro_potencial+=20;}
  if(v.ac==='intensivo'){bads.push({i:"❄️",t:"AC a 22°C todo el día",d:"Subir a 25°C y usar ventilador reduciría un 20% el gasto energético.",save:7});ahorro_potencial+=7;}
  if(v.fuga_reac==='ignorar'){bads.push({i:"⚠️",t:"Ignoras posibles fugas",d:"Una fuga sin reparar pierde <b>30-100L/día → 11.000-36.000L/año</b>.",save:50});ahorro_potencial+=50;}
  if(v.fugas_aw==='baja'){bads.push({i:"📱",t:"No vigilas la factura",d:"Sin control, una fuga puede pasar meses oculta. Revísala cada mes.",save:20});ahorro_potencial+=20;}
  if(v.grifo_dientes==='abierto'){bads.push({i:"🪥",t:"Grifo abierto al cepillarte",d:"Cerrar el grifo ahorraría <b>24L/vez → 17.500L/año</b>.",save:24});ahorro_potencial+=24;}
  if(v.riego==='alto'){bads.push({i:"🌱",t:"Riego excesivo",d:"Regar de noche y con goteo ahorraría <b>150L/semana → 7.800L/año</b>.",save:21});ahorro_potencial+=21;}
  if(v.lavar_fruta==='grifo'){bads.push({i:"🥗",t:"Lavas verdura bajo el grifo",d:"Usar un bol ahorraría <b>15L/vez → 5.400L/año</b>.",save:15});ahorro_potencial+=15;}

  // Media española: ~133L/persona/día
  const media_esp=133*(v.n_hab||2);
  const diff=S.litros-media_esp;

  // Build results HTML
  let rHTML='';

  // Sección: Comparativa
  rHTML+=`<div style="display:flex;gap:10px;margin-bottom:14px;">
    <div style="flex:1;background:rgba(0,60,120,.1);border-radius:10px;padding:10px;text-align:center;">
      <div style="font-size:9px;color:rgba(255,255,255,.3);text-transform:uppercase;letter-spacing:1px;">Tu consumo</div>
      <div style="font-family:'Orbitron';font-size:22px;font-weight:800;color:#00d4ff;">${S.litros}L</div>
      <div style="font-size:9px;color:rgba(255,255,255,.25);">litros/día</div>
    </div>
    <div style="flex:1;background:rgba(0,60,120,.1);border-radius:10px;padding:10px;text-align:center;">
      <div style="font-size:9px;color:rgba(255,255,255,.3);text-transform:uppercase;letter-spacing:1px;">Media española</div>
      <div style="font-family:'Orbitron';font-size:22px;font-weight:800;color:rgba(255,255,255,.4);">${media_esp}L</div>
      <div style="font-size:9px;color:rgba(255,255,255,.25);">litros/día (${v.n_hab||2} pers.)</div>
    </div>
    <div style="flex:1;background:rgba(${diff>0?'255,100,100':'0,200,100'},.08);border-radius:10px;padding:10px;text-align:center;">
      <div style="font-size:9px;color:rgba(255,255,255,.3);text-transform:uppercase;letter-spacing:1px;">Diferencia</div>
      <div style="font-family:'Orbitron';font-size:22px;font-weight:800;color:${diff>0?'#f87171':'#4ade80'};">${diff>0?'+':''}${diff}L</div>
      <div style="font-size:9px;color:rgba(255,255,255,.25);">${diff>0?'por encima':'por debajo'}</div>
    </div>
  </div>`;

  // Sección: Lo que haces bien
  if(goods.length>0){
    rHTML+=`<div style="font-family:'Orbitron';font-size:9px;font-weight:700;color:#4ade80;text-transform:uppercase;letter-spacing:1.5px;margin:12px 0 6px;">✅ Lo que haces bien</div>`;
    rHTML+=goods.slice(0,4).map(g=>`<div class="tip" style="border-left-color:#4ade80;"><span style="font-size:13px;margin-right:4px;">${g.i}</span><b>${g.t}</b> — ${g.d}</div>`).join('');
  }

  // Sección: Donde puedes mejorar
  if(bads.length>0){
    rHTML+=`<div style="font-family:'Orbitron';font-size:9px;font-weight:700;color:#fbbf24;text-transform:uppercase;letter-spacing:1.5px;margin:12px 0 6px;">⚡ Donde puedes mejorar</div>`;
    rHTML+=bads.slice(0,4).map(b=>`<div class="tip" style="border-left-color:#fbbf24;"><span style="font-size:13px;margin-right:4px;">${b.i}</span><b>${b.t}</b><br>${b.d}</div>`).join('');
  }

  // Sección: Ahorro potencial
  if(ahorro_potencial>0){
    const ahorro_anual=Math.round(ahorro_potencial*365);
    const ahorro_euros=Math.round(ahorro_anual*0.0025*100)/100;// ~2.5€/m³
    rHTML+=`<div style="background:linear-gradient(135deg,rgba(0,200,150,.08),rgba(0,100,200,.06));border:1px solid rgba(0,200,150,.15);border-radius:12px;padding:14px;margin-top:12px;text-align:center;">
      <div style="font-size:10px;color:rgba(255,255,255,.35);text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">💰 Si mejoras todo esto podrías ahorrar</div>
      <div style="display:flex;justify-content:center;gap:20px;">
        <div><div style="font-family:'Orbitron';font-size:20px;font-weight:800;color:#4ade80;">${ahorro_potencial}L</div><div style="font-size:9px;color:rgba(255,255,255,.3);">al día</div></div>
        <div><div style="font-family:'Orbitron';font-size:20px;font-weight:800;color:#4ade80;">${(ahorro_anual/1000).toFixed(1)}m³</div><div style="font-size:9px;color:rgba(255,255,255,.3);">al año</div></div>
        <div><div style="font-family:'Orbitron';font-size:20px;font-weight:800;color:#fcd34d;">~${ahorro_euros}€</div><div style="font-size:9px;color:rgba(255,255,255,.3);">ahorro/año</div></div>
      </div>
    </div>`;
  }else{
    rHTML+=`<div style="background:rgba(0,200,100,.06);border:1px solid rgba(0,200,100,.12);border-radius:12px;padding:14px;margin-top:12px;text-align:center;">
      <div style="font-family:'Orbitron';font-size:12px;font-weight:700;color:#4ade80;">🎉 ¡Excelente! Tus hábitos son muy eficientes</div>
      <div style="font-size:11px;color:rgba(255,255,255,.4);margin-top:4px;">Sigue así y comparte tus trucos con tu barrio.</div>
    </div>`;
  }

  document.getElementById('rT').innerHTML=rHTML;

  const data={timestamp:S.ts,nombre:S.name,barrio:S.barrio,eco_score:score,perfil:pf,
    puntos:S.pts,racha_max:S.maxS,litros_dia:S.litros,ahorro_potencial_dia:ahorro_potencial,
    variables:S.vars,respuestas:S.ans.map(a=>({id:a.id,opcion:a.chosen,pts:a.raw}))};
  document.getElementById('rD').textContent=JSON.stringify(data,null,2);

  // Google Sheets via GET redirect (evita CORS completamente)
  var GS_URL='https://script.google.com/macros/s/AKfycbwa46bmnl2UwLWd2KWeQYLGJVGb4WWnVfE43PXfIHcxvl5ITFC1IYLp9vzJU66zsi7k/exec';
  var encoded=encodeURIComponent(JSON.stringify(data));
  var img=new Image();
  img.src=GS_URL+'?data='+encoded;
  console.log('Datos enviados a Google Sheets (GET)');
  // Local server (solo si se usa servidor.py)
  if(location.hostname==='localhost'||location.hostname==='127.0.0.1'){
    fetch('/api/guardar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}).catch(()=>{});
  }

  if(userLayer){
    const col=score>=75?'#4ade80':score>=45?'#fbbf24':'#f87171';
    userLayer.setStyle({fillColor:col,fillOpacity:.6,color:col,weight:3});
  }
}
</script>
</body>
</html>'''

with open('juego_awi.html', 'w', encoding='utf-8') as f:
    f.write(html)

import os
print(f"OK: juego_awi.html ({os.path.getsize('juego_awi.html')//1024}KB)")
