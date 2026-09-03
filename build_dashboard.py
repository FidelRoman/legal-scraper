#!/usr/bin/env python3
"""Genera el dashboard dinámico (dashboard.html autónomo + widget_core.html).
Carga dinámicamente el Consolidado de Google Sheets en el navegador al cargarse,
soportando los 5 rankings (Legal 500, Chambers, Leaders League, ITR World Tax
y Latin Lawyer 250). Los segmentos se normalizan con la hoja "Segments" del
mismo spreadsheet (fallback: PRACTICE_MAP de consolidate.py, luego el original).
"""
import json
import sys
import os

# Importar PRACTICE_MAP desde consolidate.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from consolidate import PRACTICE_MAP
except ImportError:
    PRACTICE_MAP = {}

PRACTICE_MAP_JSON = json.dumps(PRACTICE_MAP, ensure_ascii=False, indent=2)

CORE = r'''<h2 class="sr-only" id="sr-title" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Dashboard interactivo de rankings de estudios de abogados en Peru (Legal 500, Chambers, Leaders League, ITR World Tax y Latin Lawyer 250)</h2>
<style>
.lx{font-family:var(--font-sans);color:var(--text-primary);font-size:14px;line-height:1.5;padding:1rem 0}
.lx,#lx-loading{--lx-row-alt:#f7f6f1;--lx-shadow:0 1px 2px rgba(0,0,0,.04),0 10px 24px -20px rgba(0,0,0,.3)}
[data-mode=dark] .lx,[data-mode=dark] #lx-loading{--lx-row-alt:#30302c;--lx-shadow:none}
.lx-h{font-size:15px;font-weight:600;letter-spacing:-.01em;margin:1.7rem 0 .5rem;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.lx-h .ic{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:7px;background:var(--bg-accent);color:var(--text-accent);font-size:14px;flex:none}
.lx-sub{color:var(--text-secondary);font-size:12.5px;margin:0 0 .7rem}
.lx-card{background:var(--surface-2);border:.5px solid var(--border);border-radius:12px;padding:4px 16px 16px;margin:14px 0;box-shadow:var(--lx-shadow)}
.lx-card>.lx-h:first-child{margin-top:.6rem}
.lx-sticky{position:sticky;top:0;z-index:40;margin:6px 0 10px;padding:10px 14px}
.lx-k{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px}
.lx-kc{background:var(--surface-2);border:.5px solid var(--border);border-radius:12px;padding:.8rem 1rem;box-shadow:var(--lx-shadow)}
.lx-kc .l{font-size:12px;color:var(--text-secondary);display:flex;align-items:center;gap:5px}
.lx-kc .l i{color:var(--text-muted);font-size:13px}
.lx-kc .v{font-size:24px;font-weight:600;margin-top:2px;font-variant-numeric:tabular-nums}
.lx-delta{font-size:11px;font-weight:500;border-radius:999px;padding:1px 7px;margin-left:6px;vertical-align:3px}
.lx-delta.up{background:rgba(15,110,86,.12);color:var(--text-success)}
.lx-delta.dn{background:rgba(163,45,45,.10);color:var(--text-danger)}
.lx-c{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end;margin:.3rem 0}
.lx-f{display:flex;flex-direction:column;gap:5px;min-width:0;max-width:100%}
.lx-f>span{font-size:11.5px;color:var(--text-secondary)}
.lx-f select{min-width:280px;max-width:100%;height:34px;border:.5px solid var(--border-strong);border-radius:8px;background:var(--surface-2);color:var(--text-primary);padding:0 10px;font-size:13px}
.lx-s{display:inline-flex;border:.5px solid var(--border-strong);border-radius:var(--radius);overflow:hidden;background:var(--surface-2)}
.lx-s button{border:none;background:transparent;padding:7px 11px;font-size:12.5px;color:var(--text-secondary);cursor:pointer;border-right:.5px solid var(--border)}
.lx-s button:last-child{border-right:none}
.lx-s button:hover{background:var(--surface-1)}
.lx-s button.on{background:var(--bg-accent);color:var(--text-accent);font-weight:500}
.lx-tabs{display:flex;gap:2px;margin:2px 0 10px;border-bottom:.5px solid var(--border);overflow-x:auto}
.lx-tabs button{display:inline-flex;align-items:center;gap:6px;border:none;background:transparent;padding:8px 12px;font-size:13px;font-family:inherit;color:var(--text-secondary);cursor:pointer;border-bottom:2px solid transparent;white-space:nowrap;flex:0 0 auto}
.lx-tabs button i{font-size:14px}
.lx-tabs button:hover{color:var(--text-primary);background:var(--surface-1)}
.lx-tabs button.on{color:var(--text-accent);border-bottom-color:var(--text-accent);font-weight:600}
.lx-tabpanel{display:none}
.lx-tabpanel.on{display:block}
.lx-note{font-size:12px;color:var(--text-muted);margin-top:8px}
.lx-t{width:100%;border-collapse:collapse;font-size:12px;table-layout:fixed}
.lx-t th{color:var(--text-secondary);font-weight:400;padding:5px 4px;border-bottom:.5px solid var(--border)}
.lx-t td{padding:5px 6px;border-bottom:.5px solid var(--border);text-align:center}
.lx-t td.pa{text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lx-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.lx-scroll .lx-t{min-width:660px}
.lx-scroll .pa:first-child{position:sticky;left:0;z-index:1;background:var(--surface-2);box-shadow:2px 0 0 var(--border)}
.lx-t tbody tr:nth-child(even) td{background:var(--lx-row-alt)}
.lx-scroll tbody tr:nth-child(even) .pa:first-child{background:var(--lx-row-alt)}
.lx-t tbody tr:hover td{background:var(--surface-1)}
.lx-scroll tbody tr:hover .pa:first-child{background:var(--surface-1)}
.lx-t tbody tr.grp td{background:var(--surface-1);font-weight:600;text-align:left;border-bottom:.5px solid var(--border-strong)}
.lx-t tbody tr.grp td .gl{display:inline-block;position:sticky;left:8px}
.lx-b{display:inline-block;min-width:22px;padding:2px 6px;border-radius:6px;font-size:11px;font-weight:500;text-align:center;font-variant-numeric:tabular-nums}
.lx-sep{border-left:.5px solid var(--border-strong)}
.lx-legend{display:flex;flex-wrap:wrap;gap:14px;margin:2px 0 8px;font-size:12px;color:var(--text-secondary)}
.lx-legend .sw{width:11px;height:11px;border-radius:3px;display:inline-block;margin-right:5px;vertical-align:-1px}
.lx-empty{display:flex;flex-direction:column;align-items:center;gap:8px;padding:28px 16px;border:1px dashed var(--border-strong);border-radius:12px;color:var(--text-secondary);text-align:center;font-size:13px}
.lx-empty i{font-size:26px;color:var(--text-muted)}
.lx-sk{border-radius:10px;background:var(--surface-1);animation:lx-pulse 1.4s ease-in-out infinite}
@keyframes lx-pulse{0%,100%{opacity:.55}50%{opacity:1}}
.lx-q{height:32px;border:.5px solid var(--border-strong);border-radius:8px;background:var(--surface-2);color:var(--text-primary);padding:0 10px;font-size:12.5px;min-width:220px;max-width:100%;outline:none;box-sizing:border-box}
.lx-q:focus{border-color:var(--text-accent)}
@media(max-width:640px){
.lx-k{grid-template-columns:repeat(2,1fr)}
.lx-kc .v{font-size:19px}
.lx-card{padding:2px 12px 12px}
.lx-sticky{position:static}
.lx-c{gap:10px}
.lx-s{max-width:100%;overflow-x:auto}
.lx-s button{padding:6px 9px;font-size:12px;flex:0 0 auto;white-space:nowrap}
.lx-f select{min-width:0;width:100%}
.lx-tabs button{padding:7px 9px;font-size:12.5px}
.lx-q{min-width:0;width:100%}
}

/* CSS del Dropdown de Firmas */
.lx-dd{position:relative;display:inline-block}
.lx-dd-btn{display:inline-flex;align-items:center;gap:6px;height:32px;border:.5px solid var(--border-strong);border-radius:var(--radius);background:var(--surface-2);color:var(--text-primary);padding:0 10px;font-size:12.5px;cursor:pointer;outline:none;user-select:none}
.lx-dd-btn:hover{background:var(--surface-1)}
.lx-dd-btn[disabled]{opacity:.4;cursor:default}
.lx-pager{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12.5px;color:var(--text-secondary);margin-top:8px}
.lx-pager button{height:28px;min-width:28px;padding:0 6px}
.lx-dd-menu{display:none;position:absolute;right:0;top:100%;z-index:1000;width:250px;background:var(--surface-2);border:.5px solid var(--border-strong);border-radius:var(--radius);box-shadow:0 4px 20px rgba(0,0,0,0.15);padding:10px;margin-top:6px;box-sizing:border-box}
.lx-dd.left .lx-dd-menu{left:0;right:auto}
.lx-dd.open .lx-dd-menu{display:block}
.lx-dd-search{width:100%;height:30px;border:.5px solid var(--border);border-radius:4px;padding:0 8px;font-size:12px;background:var(--surface-1);color:var(--text-primary);outline:none;box-sizing:border-box}
.lx-dd-actions{display:flex;justify-content:space-between;margin-top:6px;padding:2px 4px;font-size:11px;border-bottom:.5px solid var(--border);padding-bottom:6px}
.lx-dd-action-btn{color:var(--text-accent);cursor:pointer;font-weight:500}
.lx-dd-action-btn:hover{text-decoration:underline}
.lx-dd-list{max-height:180px;overflow-y:auto;margin-top:6px;display:flex;flex-direction:column;gap:2px}
.lx-dd-item{display:flex;align-items:center;gap:8px;font-size:12px;padding:4px 6px;border-radius:4px;cursor:pointer;color:var(--text-primary);user-select:none;text-align:left}
.lx-dd-item:hover{background:var(--surface-1)}
.lx-dd-item input{margin:0;cursor:pointer}
.lx-dd-item span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
</style>

<!-- Skeleton de Carga -->
<div id="lx-loading" aria-busy="true" style="font-family:var(--font-sans);color:var(--text-secondary);padding:1rem 0;">
  <div class="lx-k">
    <div class="lx-sk" style="height:68px"></div>
    <div class="lx-sk" style="height:68px"></div>
    <div class="lx-sk" style="height:68px"></div>
    <div class="lx-sk" style="height:68px"></div>
  </div>
  <div class="lx-sk" style="height:46px;margin-top:14px"></div>
  <div class="lx-sk" style="height:280px;margin-top:14px"></div>
  <div style="text-align:center;color:var(--text-muted);font-size:12.5px;margin-top:16px">Cargando rankings consolidados desde Google Sheets&hellip;</div>
</div>

<div class="lx" id="lx-content" style="display:none;">
  <div class="lx-k" id="kp"></div>
  <div class="lx-card lx-sticky">
    <div class="lx-tabs" id="lx-tabs" role="tablist" aria-label="Secciones del dashboard">
      <button data-tab="resumen" role="tab" aria-selected="true" class="on"><i class="ti ti-layout-dashboard" aria-hidden="true"></i>Resumen</button>
      <button data-tab="comp" role="tab" aria-selected="false"><i class="ti ti-table-options" aria-hidden="true"></i>Comparación</button>
      <button data-tab="topfirms" role="tab" aria-selected="false"><i class="ti ti-award" aria-hidden="true"></i>Top Firms</button>
      <button data-tab="toplawyers" role="tab" aria-selected="false"><i class="ti ti-user-star" aria-hidden="true"></i>Top Lawyers</button>
      <button data-tab="detalle" role="tab" aria-selected="false"><i class="ti ti-table" aria-hidden="true"></i>Detalle</button>
    </div>
    <div class="lx-c">
      <div class="lx-f" id="sc-wrap" style="display:none"><span>País</span><div class="lx-s" id="sc"></div></div>
      <div class="lx-f"><span>Año</span><div class="lx-s" id="sy"></div></div>
      <div class="lx-f"><span>Fuente</span><div class="lx-s" id="ss"></div></div>
    </div>
  </div>

  <div class="lx-tabpanel on" id="lx-tab-resumen" role="tabpanel">
  <div class="lx-card">
  <div class="lx-h" style="justify-content:space-between;">
    <span style="display:inline-flex; align-items:center; gap:8px"><span class="ic"><i class="ti ti-users" aria-hidden="true"></i></span>Comparación de firmas por practice area</span>
    <button class="lx-dd-btn" id="lx-csv-matp" type="button"><i class="ti ti-download" aria-hidden="true"></i><span>Descargar CSV</span></button>
  </div>
  <div class="lx-c" style="margin:0 0 6px">
    <div class="lx-f"><span>Practice area</span><div class="lx-dd left" id="lx-dd-prac-r"></div></div>
    <div class="lx-f"><span>Firmas</span><div class="lx-dd left" id="lx-dd-firms"></div></div>
  </div>
  <div class="lx-sub" id="mps"></div>
  <div id="matp" class="lx-scroll"></div>
  </div>

  <div class="lx-card">
  <div class="lx-h"><span class="ic"><i class="ti ti-chart-line" aria-hidden="true"></i></span>Evolución de una firma</div>
  <div class="lx-f" style="margin-bottom:.3rem"><span>Firma</span><select id="sf"></select></div>
  <div class="lx-sub" id="evs"></div>
  <div class="lx-legend" id="lx-legend"></div>
  <div style="position:relative;width:100%;height:250px"><canvas id="cE" role="img" aria-label="Lineas de evolucion de la firma por año"></canvas></div>
  </div>

  <div class="lx-card">
  <div class="lx-h"><span class="ic"><i class="ti ti-layout-grid" aria-hidden="true"></i></span>Evolucion por practice area</div>
  <div class="lx-f" style="margin-bottom:.3rem"><span>Firma</span><div class="lx-dd left" id="lx-dd-firm-h"></div></div>
  <div class="lx-sub" id="hms">Tier/Band por año en cada practica. Mas oscuro = mejor posicion. · = no rankeada.</div>
  <div id="heat" class="lx-scroll"></div>
  </div>

  </div>

  <div class="lx-tabpanel" id="lx-tab-comp" role="tabpanel">
  <div class="lx-card">
  <div class="lx-h" style="justify-content:space-between;">
    <span style="display:inline-flex; align-items:center; gap:8px"><span class="ic"><i class="ti ti-table-options" aria-hidden="true"></i></span>Comparación por practice area</span>
    <button class="lx-dd-btn" id="lx-csv-comp" type="button"><i class="ti ti-download" aria-hidden="true"></i><span>Descargar CSV</span></button>
  </div>
  <div class="lx-c" style="margin:0 0 6px">
    <div class="lx-f"><span>Practice areas</span><div class="lx-dd left" id="lx-dd-pracs"></div></div>
    <div class="lx-f"><span>Firmas</span><div class="lx-dd left" id="lx-dd-firms-c"></div></div>
  </div>
  <div class="lx-sub" id="cps"></div>
  <div id="matc" class="lx-scroll"></div>
  </div>
  </div>

  <div class="lx-tabpanel" id="lx-tab-topfirms" role="tabpanel">
  <div class="lx-card">
  <div class="lx-h" style="justify-content:space-between;">
    <span style="display:inline-flex; align-items:center; gap:8px"><span class="ic"><i class="ti ti-star" aria-hidden="true"></i></span>Top Firms &mdash; Puntaje Ponderado</span>
    <button class="lx-dd-btn" id="lx-csv-topw" type="button"><i class="ti ti-download" aria-hidden="true"></i><span>Descargar CSV</span></button>
  </div>
  <div class="lx-sub" id="tfws"></div>
  <div id="topfw" class="lx-scroll"></div>
  <div class="lx-note" id="tfwn"></div>
  </div>

  <div class="lx-card">
  <div class="lx-h" style="justify-content:space-between;">
    <span style="display:inline-flex; align-items:center; gap:8px"><span class="ic"><i class="ti ti-award" aria-hidden="true"></i></span>Top Firms &mdash; por prácticas</span>
    <button class="lx-dd-btn" id="lx-csv-top" type="button"><i class="ti ti-download" aria-hidden="true"></i><span>Descargar CSV</span></button>
  </div>
  <div class="lx-sub" id="tfs"></div>
  <div id="topf" class="lx-scroll"></div>
  <div class="lx-note" id="tfn"></div>
  </div>

  <div class="lx-card">
  <div class="lx-h" style="justify-content:space-between;">
    <span style="display:inline-flex; align-items:center; gap:8px"><span class="ic"><i class="ti ti-gavel" aria-hidden="true"></i></span>Top Firms por abogados rankeados (Chambers)</span>
    <button class="lx-dd-btn" id="lx-csv-topl" type="button"><i class="ti ti-download" aria-hidden="true"></i><span>Descargar CSV</span></button>
  </div>
  <div class="lx-sub" id="tfls"></div>
  <div id="topfl" class="lx-scroll"></div>
  <div class="lx-note" id="tfln"></div>
  </div>
  </div>

  <div class="lx-tabpanel" id="lx-tab-toplawyers" role="tabpanel">
  <div class="lx-card">
  <div class="lx-h" style="justify-content:space-between;">
    <span style="display:inline-flex; align-items:center; gap:8px"><span class="ic"><i class="ti ti-user-star" aria-hidden="true"></i></span>Top Lawyers &mdash; Puntaje</span>
    <button class="lx-dd-btn" id="lx-csv-tl" type="button"><i class="ti ti-download" aria-hidden="true"></i><span>Descargar CSV</span></button>
  </div>
  <div class="lx-sub" id="tl-sub"></div>
  <div id="tl-tbl" class="lx-scroll"></div>
  <div class="lx-note" id="tl-note"></div>
  </div>

  <div class="lx-card">
  <div class="lx-h" style="justify-content:space-between;">
    <span style="display:inline-flex; align-items:center; gap:8px"><span class="ic"><i class="ti ti-list-details" aria-hidden="true"></i></span>Detalle de abogados</span>
    <button class="lx-dd-btn" id="lx-csv-tld" type="button"><i class="ti ti-download" aria-hidden="true"></i><span>Descargar CSV</span></button>
  </div>
  <div class="lx-c" style="margin:0 0 6px">
    <div class="lx-f"><span>Practice areas</span><div class="lx-dd left" id="lx-dd-tl-prac"></div></div>
  </div>
  <div class="lx-sub" id="tld-sub"></div>
  <div id="tld-tbl" class="lx-scroll"></div>
  <div class="lx-note" id="tld-note"></div>
  </div>
  </div>

  <div class="lx-tabpanel" id="lx-tab-detalle" role="tabpanel">
  <div class="lx-card">
  <div class="lx-h" style="justify-content:space-between;">
    <span style="display:inline-flex; align-items:center; gap:8px"><span class="ic"><i class="ti ti-table" aria-hidden="true"></i></span>Detalle</span>
    <button class="lx-dd-btn" id="lx-csv" type="button"><i class="ti ti-download" aria-hidden="true"></i><span>Descargar CSV</span></button>
  </div>
  <div class="lx-sub" id="dts"></div>
  <div class="lx-scroll">
  <table class="lx-t" style="font-size:12.5px"><thead><tr>
    <th style="width:44px">Año</th><th style="width:100px">Fuente</th><th class="pa" style="text-align:left">Firma</th><th class="pa" style="text-align:left">Practice area</th><th style="width:40px">Tier</th>
  </tr></thead><tbody id="dtb"></tbody></table>
  </div>
  <div class="lx-note" id="dtn"></div>
  </div>
  </div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<script>
(function(){
(function(){
  var pref=localStorage.getItem('lx-theme');
  var dark=pref?pref==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
  if(dark)document.documentElement.setAttribute('data-mode','dark');
  var btn=document.getElementById('lx-theme-toggle');
  if(!btn)return;
  function paint(){
    var isDark=document.documentElement.getAttribute('data-mode')==='dark';
    btn.querySelector('i').className='ti ti-'+(isDark?'sun':'moon');
    btn.setAttribute('aria-label',isDark?'Cambiar a modo claro':'Cambiar a modo oscuro');
  }
  paint();
  btn.onclick=function(){
    var isDark=document.documentElement.getAttribute('data-mode')==='dark';
    if(isDark){document.documentElement.removeAttribute('data-mode');localStorage.setItem('lx-theme','light');}
    else{document.documentElement.setAttribute('data-mode','dark');localStorage.setItem('lx-theme','dark');}
    paint();
    if(window.lxRefreshTheme)window.lxRefreshTheme();
  };
})();
var CSV_URL = "https://docs.google.com/spreadsheets/d/1vEVRL3jUO2ZFT0Dx_2ha15BYCoUGmgOHeMneacu0Vhg/gviz/tq?tqx=out:csv&sheet=Consolidado";
var SEG_URL = "https://docs.google.com/spreadsheets/d/1vEVRL3jUO2ZFT0Dx_2ha15BYCoUGmgOHeMneacu0Vhg/gviz/tq?tqx=out:csv&sheet=Segments";
var NORM_URL = "https://docs.google.com/spreadsheets/d/1vEVRL3jUO2ZFT0Dx_2ha15BYCoUGmgOHeMneacu0Vhg/gviz/tq?tqx=out:csv&sheet=Normalizar";
var LWR_URL = "https://docs.google.com/spreadsheets/d/1vEVRL3jUO2ZFT0Dx_2ha15BYCoUGmgOHeMneacu0Vhg/gviz/tq?tqx=out:csv&sheet=Consolidado%20Lawyer";
var PM = __PRACTICE_MAP__;
var S = ['Legal 500', 'Chambers', 'Leaders League', 'ITR World Tax', 'Latin Lawyer 250'];
var SC = ['#2a78d6', '#1baf7a', '#e2a100', '#d0563c', '#8a5cd6'];
var SEGMAP = {};
var FIRMMAP = {};
var lastPractice = null; // nombre de la practice elegida por el usuario; null = auto-seleccionar
var lastTab = 'resumen'; // pestaña activa; sobrevive re-inits por cambio de pais
var lastCountry = 'todos'; // etiqueta del filtro de pais activo (para el nombre del CSV)
var selCountries = []; // paises seleccionados; vacio = todos

function parseCSV(text) {
  var lines = [];
  var row = [""];
  var inQuotes = false;
  for (var i = 0; i < text.length; i++) {
    var c = text[i];
    var next = text[i+1];
    if (c === '"') {
      if (inQuotes && next === '"') { row[row.length - 1] += '"'; i++; }
      else { inQuotes = !inQuotes; }
    } else if (c === ',' && !inQuotes) {
      row.push('');
    } else if ((c === '\r' || c === '\n') && !inQuotes) {
      if (c === '\r' && next === '\n') { i++; }
      lines.push(row);
      row = [''];
    } else {
      row[row.length - 1] += c;
    }
  }
  if (row.length > 1 || row[0] !== '') lines.push(row);
  return lines;
}

function canonPractice(seg) {
  if (!seg) return "";
  var key = seg.replace(/\s+/g, ' ').trim().toLowerCase();
  if (SEGMAP[key]) return SEGMAP[key];
  // Fallback para segmentos combinados (firma | segmento) que aun no esten en la hoja Segments
  if (key.indexOf("most in demand arbitrators") !== -1) {
    return "Dispute Resolution: Most in Demand Arbitrators";
  }
  return PM[key] || seg.trim();
}

function canonFirm(title) {
  if (!title) return "";
  var key = title.replace(/\s+/g, ' ').trim().toLowerCase();
  return FIRMMAP[key] || title.trim();
}

Promise.all([
  fetch(CSV_URL).then(function(res) { return res.text(); }),
  fetch(SEG_URL).then(function(res) { return res.text(); }).catch(function() { return ''; }),
  fetch(NORM_URL).then(function(res) { return res.text(); }).catch(function() { return ''; }),
  fetch(LWR_URL).then(function(res) { return res.text(); }).catch(function() { return ''; })
])
  .then(function(texts) {
    // Hoja "Segments": mapa Segment -> Segment Normalized (si falla, quedan PM/original)
    parseCSV(texts[1]).slice(1).forEach(function(r) {
      if (r.length >= 2 && r[0] && r[1]) {
        SEGMAP[r[0].replace(/\s+/g, ' ').trim().toLowerCase()] = r[1].trim();
      }
    });
    // Hoja "Normalizar": mapa Title -> Firm normalized (si falla, queda el original)
    parseCSV(texts[2]).slice(1).forEach(function(r) {
      if (r.length >= 2 && r[0] && r[1]) {
        FIRMMAP[r[0].replace(/\s+/g, ' ').trim().toLowerCase()] = r[1].trim();
      }
    });
    var csvRows = parseCSV(texts[0]);

    // Encontrar índices de cabeceras
    var headers = csvRows[0].map(function(h) { return h.trim(); });
    var yIdx = headers.indexOf('Año');
    var tIdx = headers.indexOf('Tier');
    var sIdx = headers.indexOf('Segment');
    var titleIdx = headers.indexOf('Title');
    var rIdx = headers.indexOf('Ranking');
    var cIdx = headers.indexOf('Pais');
    if (cIdx === -1) cIdx = headers.indexOf('País');

    // Fallback por si acaso
    if (yIdx === -1) yIdx = 0;
    if (tIdx === -1) tIdx = 1;
    if (sIdx === -1) sIdx = 2;
    if (titleIdx === -1) titleIdx = 3;
    if (rIdx === -1) rIdx = 9;
    
    var yearsSet = new Set();
    for (var i = 1; i < csvRows.length; i++) {
      var row = csvRows[i];
      if (row.length <= yIdx) continue;
      var year = parseInt(row[yIdx]);
      if (year) yearsSet.add(year);
    }
    var Y = Array.from(yearsSet).sort();
    if (Y.length === 0) Y = [2024, 2025, 2026];
    
    var rawCells = [];
    var countriesSet = new Set();

    for (var i = 1; i < csvRows.length; i++) {
      var row = csvRows[i];
      if (row.length <= Math.max(yIdx, tIdx, sIdx, titleIdx, rIdx)) continue;

      var year = parseInt(row[yIdx]);
      var tierVal = parseInt(row[tIdx]) || 0;
      var segment = row[sIdx];
      var title = row[titleIdx];
      var ranking = row[rIdx];

      if (!year || !title) continue;

      var rankingClean = ranking.trim();
      if (rankingClean === 'Leaders League' || rankingClean === 'LeadersLeague') {
        rankingClean = 'Leaders League';
      }
      if (/^itr/i.test(rankingClean)) rankingClean = 'ITR World Tax';
      if (/^latin\s*lawyer/i.test(rankingClean)) rankingClean = 'Latin Lawyer 250';

      var firm = canonFirm(title);
      var practice = canonPractice(segment);
      var sourceIdx = S.indexOf(rankingClean);
      if (sourceIdx === -1) continue;

      var country = (cIdx !== -1 && row.length > cIdx) ? (row[cIdx] || '').trim() : '';
      if (country) countriesSet.add(country);
      rawCells.push({firm: firm, practice: practice, source: sourceIdx, year: year, tier: tierVal, country: country});
    }

    // Unificar firmas que solo difieren en mayusculas/minusculas (ej. FERRERE vs Ferrere):
    // se agrupan por nombre en minusculas y se muestra la mejor variante
    // (primero la que no esta toda en mayusculas, luego la mas frecuente).
    var firmVariants = {};
    rawCells.forEach(function(c) {
      var k = c.firm.toLowerCase();
      if (!firmVariants[k]) firmVariants[k] = {};
      firmVariants[k][c.firm] = (firmVariants[k][c.firm] || 0) + 1;
    });
    var firmCanonical = {};
    Object.keys(firmVariants).forEach(function(k) {
      var names = Object.keys(firmVariants[k]);
      names.sort(function(a, b) {
        var aU = a === a.toUpperCase(), bU = b === b.toUpperCase();
        if (aU !== bU) return aU ? 1 : -1;
        return firmVariants[k][b] - firmVariants[k][a] || a.localeCompare(b);
      });
      firmCanonical[k] = names[0];
    });
    rawCells.forEach(function(c) { c.firm = firmCanonical[c.firm.toLowerCase()]; });

    // Hoja "Consolidado Lawyer": abogados rankeados (solo Chambers). El estudio va en Title.
    var rawLawyers = [];
    (function() {
      var lr = parseCSV(texts[3] || '');
      if (lr.length < 2) return;
      var h = lr[0].map(function(x) { return x.trim(); });
      var iy = h.indexOf('Año'); if (iy === -1) iy = 0;
      var ip = h.indexOf('Pais'); if (ip === -1) ip = h.indexOf('País');
      var it = h.indexOf('Tier_Lawyer'); if (it === -1) it = h.indexOf('Tier');
      var itl = h.indexOf('Title'); if (itl === -1) itl = 4;
      var is = h.indexOf('Segment');
      var ilw = h.indexOf('Lawyer');
      for (var i = 1; i < lr.length; i++) {
        var row = lr[i];
        if (row.length <= Math.max(iy, it, itl)) continue;
        var yr = parseInt(row[iy]); if (!yr) continue;
        var tv = parseInt(row[it]) || 0;   // categorías no numéricas -> 0 (fuera de columnas/puntaje)
        var firm = canonFirm(row[itl]);
        if (!firm) continue;
        var country = (ip !== -1 && row.length > ip) ? (row[ip] || '').trim() : '';
        var lawyer = (ilw !== -1 && row.length > ilw) ? (row[ilw] || '').trim() : '';
        var practice = (is !== -1 && row.length > is) ? canonPractice(row[is] || '') : '';
        rawLawyers.push({ firm: firm, tier: tv, year: yr, country: country, lawyer: lawyer, practice: practice });
      }
    })();

    // Arma F/P/CE para el país elegido y (re)monta el dashboard
    function buildAndInit(countries) {
      lastCountry = countries.length === 0 ? 'todos' : (countries.length === 1 ? countries[0] : 'varios');
      var cells = countries.length === 0 ? rawCells : rawCells.filter(function(c){ return countries.indexOf(c.country) !== -1; });
      var firmsSet = new Set();
      var practsSet = new Set();
      cells.forEach(function(c){ firmsSet.add(c.firm); practsSet.add(c.practice); });

      var F = Array.from(firmsSet).sort();
      var P = Array.from(practsSet).sort();

      var fi = {}; F.forEach(function(f, idx){ fi[f] = idx; });
      var pi = {}; P.forEach(function(p, idx){ pi[p] = idx; });

      // Paises por firma (una firma puede rankear en varios paises)
      var fcSets = F.map(function(){ return new Set(); });
      cells.forEach(function(c){ if (c.country) fcSets[fi[c.firm]].add(c.country); });
      var FC = fcSets.map(function(s){ return Array.from(s).sort().join(', '); });

      var cellMap = {};
      cells.forEach(function(c){
        var k = fi[c.firm] + "_" + pi[c.practice] + "_" + c.source;
        if (!cellMap[k]) cellMap[k] = Y.map(function(){ return 0; });
        var yrIdx = Y.indexOf(c.year);
        if (yrIdx !== -1) {
          cellMap[k][yrIdx] = c.tier;
        }
      });

      var CE = [];
      Object.keys(cellMap).forEach(function(k){
        var parts = k.split("_");
        CE.push([parseInt(parts[0]), parseInt(parts[1]), parseInt(parts[2])].concat(cellMap[k]));
      });

      // Abogados del país elegido; unifica el nombre del estudio con las firmas rankeadas
      var lwCountry = countries.length === 0 ? rawLawyers : rawLawyers.filter(function(c){ return countries.indexOf(c.country) !== -1; });
      var LW = [];
      lwCountry.forEach(function(c){
        var yi = Y.indexOf(c.year); if (yi === -1) return;
        var f = firmCanonical[c.firm.toLowerCase()] || c.firm;
        LW.push({ f: f, t: c.tier, yi: yi, lw: c.lawyer, p: c.practice });
      });

      initDashboard(F, P, CE, Y, S, FC, LW);
    }

    // Filtro de país: se construye con los valores presentes en la columna Pais al cargar,
    // así que países nuevos en el sheet aparecen solos, sin regenerar el dashboard.
    var COUNTRIES = Array.from(countriesSet).sort();
    // Por defecto arranca filtrado en Perú (si existe en los datos); si no, en Todos.
    if (selCountries.length === 0 && COUNTRIES.indexOf('Perú') !== -1) selCountries = ['Perú'];
    if (COUNTRIES.length) {
      document.getElementById('sc-wrap').style.display = '';
      var scEl = document.getElementById('sc');
      var renderCountry = function() {
        scEl.innerHTML = '';
        [{l:'Todos', v:'all'}].concat(COUNTRIES.map(function(c){ return {l:c, v:c}; })).forEach(function(o){
          var b = document.createElement('button');
          b.textContent = o.l;
          var on = o.v === 'all' ? selCountries.length === 0 : selCountries.indexOf(o.v) !== -1;
          if (on) b.className = 'on';
          b.onclick = function(){
            if (o.v === 'all') selCountries = [];
            else {
              var ix = selCountries.indexOf(o.v);
              if (ix === -1) selCountries.push(o.v); else selCountries.splice(ix, 1);
              if (selCountries.length === COUNTRIES.length) selCountries = [];
            }
            renderCountry(); buildAndInit(selCountries);
          };
          scEl.appendChild(b);
        });
      };
      renderCountry();
    }

    // Ocultar spinner y mostrar panel
    document.getElementById('lx-loading').style.display = 'none';
    document.getElementById('lx-content').style.display = 'block';

    buildAndInit(selCountries);
  })
  .catch(function(err) {
    document.getElementById('lx-loading').innerHTML = 
      '<div style="color:var(--text-danger);font-weight:500;padding:40px 0;">' +
      '<i class="ti ti-alert-triangle" style="font-size:32px;display:block;margin-bottom:8px;"></i>' +
      'Error cargando los datos desde Google Sheets: ' + err.message + '</div>';
  });

function initDashboard(F, P, CE, Y, S, FC, LW) {
  FC = FC || [];
  LW = LW || [];
  var TC={1:['#0C447C','#fff'],2:['#185FA5','#fff'],3:['#378ADD','#fff'],4:['#85B7EB','#042C53'],5:['#B5D4F4','#042C53'],6:['#CFCDBF','#2C2C2A'],7:['#B4B2A9','#2C2C2A']};
  var st={ys:new Set([Y.length-1]), ss:new Set(), p:'all', f:0, fh:0};
  var cs=getComputedStyle(document.documentElement);function tk(n,d){var v=cs.getPropertyValue(n).trim();return v||d;}
  var dm=document.documentElement.getAttribute('data-mode');
  var dk=dm?dm==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
  var ink=tk('--text-primary',dk?'#fff':'#111'),grid=tk('--border',dk?'#2c2c2a':'#e1e0d9');
  Chart.defaults.font.family=tk('--font-sans','sans-serif');Chart.defaults.color=tk('--text-secondary','#888');
  window.lxRefreshTheme=function(){
    dm=document.documentElement.getAttribute('data-mode');
    dk=dm?dm==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
    ink=tk('--text-primary',dk?'#fff':'#111');grid=tk('--border',dk?'#2c2c2a':'#e1e0d9');
    Chart.defaults.color=tk('--text-secondary','#888');
    evo();
  };
  function f2(n){return n.toLocaleString('es-PE');}
  function tier(c,y){return c[3+y];}
  function tbadge(t){if(!t)return '<span style="color:var(--text-muted)">·</span>';var c=TC[t]||TC[7];return '<span class="lx-b" style="background:'+c[0]+';color:'+c[1]+'">'+t+'</span>';}
  
  function yh(sep){
    var w="width:34px;font-size:11px";
    return Y.map(function(y, idx){
      var yrShort = String(y).slice(-2);
      return "<th style='"+w+"'"+(idx===0 && sep ? " class='lx-sep'" : "")+">'"+yrShort+"</th>";
    }).join('');
  }
  function yhFor(years, sep){
    var w="width:34px;font-size:11px";
    return years.map(function(yi, idx){
      var yrShort = String(Y[yi]).slice(-2);
      return "<th style='"+w+"'"+(idx===0 && sep ? " class='lx-sep'" : "")+">'"+yrShort+"</th>";
    }).join('');
  }

  // Actualizar descripciones de accesibilidad y títulos dinámicamente con fuentes y años disponibles
  var srcList = S.slice(0, -1).join(', ') + ' y ' + S[S.length-1];
  var srTitle = document.getElementById('sr-title');
  if (srTitle) {
    srTitle.textContent = 'Dashboard interactivo de rankings de estudios de abogados en Peru (' + srcList + ', ' + Y[0] + ' a ' + Y[Y.length-1] + '): filtra por año, fuente, practice area y firma, y revisa la evolucion de cada marca por practica.';
  }
  var tagTitle = document.getElementById('lx-tag-title');
  if (tagTitle) {
    tagTitle.textContent = srcList + ' · ' + Y[0] + '–' + Y[Y.length-1];
  }

  // Leyenda del grafico generada desde S/SC para no desincronizarse al cambiar fuentes
  var lg = document.getElementById('lx-legend');
  if (lg) {
    lg.innerHTML = S.map(function(n,i){return '<span><span class="sw" style="background:'+SC[i]+'"></span>'+n+'</span>';}).join('')
      + '<span style="color:var(--text-muted)">sólido = total · punteado = Tier/Band/Mención 1</span>';
  }

  function seg(id,opts,isOn,cb){var e=document.getElementById(id);e.innerHTML='';opts.forEach(function(o){var b=document.createElement('button');b.textContent=o.l;if(isOn(o.v))b.className='on';b.onclick=function(){cb(o.v);};e.appendChild(b);});}
  function srcOk(c){return st.ss.size===0||st.ss.has(c[2]);}
  function yrs(){return st.ys.size?Array.from(st.ys).sort(function(a,b){return a-b;}):Y.map(function(_, idx){ return idx; });}
  function srcsSel(){return st.ss.size?Array.from(st.ss).sort(function(a,b){return a-b;}):S.map(function(_,i){return i;});}
  function srcLabel(){return st.ss.size===0?'':(st.ss.size===1?' · '+S[Array.from(st.ss)[0]]:' · '+st.ss.size+' fuentes');}
  function yrLabel(){if(st.ys.size===0)return Y[0]+'–'+Y[Y.length-1];return Array.from(st.ys).sort(function(a,b){return a-b;}).map(function(y){return Y[y];}).join('/');}

  function countAt(yy){var t=0,t1=0,uf={};CE.forEach(function(c){if(srcOk(c)){var v=tier(c,yy);if(v){t++;if(v===1)t1++;uf[c[0]]=1;}}});return {t:t,t1:t1,u:Object.keys(uf).length};}
  function kpis(){var t=0,t1=0,uf={};CE.forEach(function(c){if(srcOk(c))yrs().forEach(function(y){var v=tier(c,y);if(v){t++;if(v===1)t1++;uf[c[0]]=1;}});});
    var pct=t?Math.round(t1/t*100):0;
    function chip(d){return d?'<span class="lx-delta '+(d>0?'up':'dn')+'" title="vs. año anterior">'+(d>0?'+':'')+f2(d)+'</span>':'';}
    var dT='',dT1='';
    if(st.ys.size===1){var yv=Array.from(st.ys)[0];if(yv>0){var pv=countAt(yv-1);if(pv.t){dT=chip(t-pv.t);dT1=chip(t1-pv.t1);}}}
    var k=[['Total rankings',f2(t),'ti-list-check',dT],['Marcas unicas',f2(Object.keys(uf).length),'ti-building-bank',''],['Rankings Tier 1',f2(t1),'ti-trophy',dT1],['Comparten Tier 1',''+pct+'%','ti-percentage','']];
    document.getElementById('kp').innerHTML=k.map(function(x){return '<div class="lx-kc"><div class="l"><i class="ti '+x[2]+'" aria-hidden="true"></i>'+x[0]+'</div><div class="v">'+x[1]+x[3]+'</div></div>';}).join('');}



  function series(f,s,t1){
    var o = Y.map(function(){ return 0; });
    CE.forEach(function(c){
      if(c[0]===f&&c[2]===s){
        Y.forEach(function(_, y){
          var v=tier(c,y);
          if(v&&(!t1||v===1)) o[y]++;
        });
      }
    });
    return o;
  }
  
  function evo(){var f=st.f;
    var chE=Chart.getChart(document.getElementById('cE'));
    var ds=S.map(function(name,s){
      return {label:name,data:series(f,s,0),borderColor:SC[s],backgroundColor:SC[s],tension:.25,borderWidth:2,pointRadius:3,pointHoverRadius:5};
    }).concat(S.map(function(name,s){
      return {label:name+' · '+(s===1?'Band 1':'Tier 1'),data:series(f,s,1),borderColor:SC[s],borderDash:[4,3],borderWidth:1.5,pointRadius:2,pointHoverRadius:4,backgroundColor:SC[s]};
    }));
    var currIdx = Y.length - 1;
    var t=0, t1=0;
    S.forEach(function(_, sIdx){
      t += ds[sIdx].data[currIdx] || 0;
      t1 += ds[sIdx + S.length].data[currIdx] || 0;
    });
    document.getElementById('evs').innerHTML='En '+Y[currIdx]+', <b style="font-weight:500;color:var(--text-primary)">'+F[f]+'</b> suma '+t+' ranking'+(t===1?'':'s')+' ('+t1+' en Tier/Band/Mención 1)';
    if(chE)chE.destroy();
    new Chart(document.getElementById('cE'),{type:'line',data:{labels:Y,datasets:ds},
      options:{responsive:true,maintainAspectRatio:false,interaction:{mode:'index',intersect:false},
        plugins:{legend:{display:false},tooltip:{backgroundColor:tk('--surface-2','#fff'),titleColor:ink,bodyColor:tk('--text-secondary','#666'),borderColor:grid,borderWidth:1,padding:10,cornerRadius:8,usePointStyle:true,boxWidth:8,boxHeight:8}},
        scales:{x:{grid:{display:false},ticks:{color:ink},border:{display:false}},y:{grid:{color:grid},ticks:{precision:0},border:{display:false},beginAtZero:true}}
      }});}

  function heat(){var f=st.fh;var byp={};
    CE.forEach(function(c){if(c[0]===f){var k=c[1];if(!byp[k])byp[k]=S.map(function(){return Y.map(function(){return 0;});});byp[k][c[2]]=Y.map(function(_, y){return tier(c,y);});}});
    var ks=Object.keys(byp).map(Number).sort(function(a,b){return P[a].localeCompare(P[b]);});
    if(!ks.length){document.getElementById('heat').innerHTML='<div class="lx-note">Sin rankings para esta firma.</div>';return;}
    var head='<table class="lx-t"><thead><tr><th class="pa" style="text-align:left;width:130px">Practice area</th>'+S.map(function(name,s){return '<th colspan="'+Y.length+'"'+(s>0?' class="lx-sep"':'')+' style="color:'+SC[s]+'">'+name+'</th>';}).join('')+'</tr><tr><th></th>'+S.map(function(_,s){return yh(s>0);}).join('')+'</tr></thead><tbody>';
    var body=ks.map(function(k){
      var cells=S.map(function(_,s){var arr=byp[k][s];return arr.map(function(t,i){return '<td'+(i===0&&s>0?' class="lx-sep"':'')+'>'+tbadge(t)+'</td>';}).join('');}).join('');
      return '<tr><td class="pa" title="'+P[k]+'">'+P[k]+'</td>'+cells+'</tr>';
    }).join('');
    document.getElementById('heat').innerHTML=head+body+'</tbody></table>';
    document.getElementById('hms').innerHTML='Tier/Band de <b style="font-weight:500;color:var(--text-primary)">'+F[f]+'</b> por año y practica. Mas oscuro = mejor posicion · = no rankeada.';}

  // Datos filtrados de la matriz de Resumen (respeta practice, fuente, año y firmas seleccionadas);
  // compartido entre el render (matp) y la descarga CSV (downloadMatpCSV).
  function matpData(){
    if (st.p === 'all') return null;
    var p=st.p,srcs=srcsSel(),years=yrs(),byf={};
    function emptyRow(){return S.map(function(){return years.map(function(){return 0;});});}
    CE.forEach(function(c){
      if(c[1]!==p||!srcOk(c))return;
      var vals=years.map(function(yi){return tier(c,yi);});
      var has=false;for(var i=0;i<vals.length;i++){if(vals[i]){has=true;break;}}
      if(!has)return;
      var k=c[0];if(!byf[k])byf[k]=emptyRow();byf[k][c[2]]=vals;
    });

    // Inyectar las firmas seleccionadas a la comparación, incluso si no tienen rankings en esta práctica
    if (typeof selectedFirms !== 'undefined' && selectedFirms.size > 0) {
      selectedFirms.forEach(function(k){
        if (!byf[k]) {
          byf[k] = emptyRow();
        }
      });
    }

    var ks=Object.keys(byf).map(Number);

    // Filtrar a mostrar sólo las seleccionadas
    if (typeof selectedFirms !== 'undefined' && selectedFirms.size > 0) {
      ks = ks.filter(function(k){ return selectedFirms.has(k); });
    }

    var sortIdx=years.length-1;
    function bestAt(k){var vals=srcs.map(function(s){return (byf[k][s]||years.map(function(){return 0;}))[sortIdx];}).filter(function(v){return v>0;});return vals.length?Math.min.apply(null,vals):99;}
    ks.sort(function(a,b){var d=bestAt(a)-bestAt(b);return d||F[a].localeCompare(F[b]);});
    var hasCountry=ks.some(function(k){return FC[k];});
    return {p:p,srcs:srcs,years:years,byf:byf,ks:ks,hasCountry:hasCountry};
  }

  function matp(){var host=document.getElementById('matp');
    var d=matpData();
    if(!d){document.getElementById('mps').textContent='';host.innerHTML='';return;}
    if(!d.ks.length){document.getElementById('mps').textContent='';host.innerHTML='<div class="lx-empty"><i class="ti ti-database-search" aria-hidden="true"></i>Sin firmas rankeadas en esta practica con el filtro actual.</div>';return;}
    var srcs=d.srcs,years=d.years,byf=d.byf;
    var CAP=40,shown=d.ks.slice(0,CAP);
    var perSrc=years.length;
    var cTop=d.hasCountry?'<th class="pa" style="text-align:left;width:90px">País</th>':'';
    var top='<th class="pa" style="text-align:left;width:150px">Firma</th>'+cTop+srcs.map(function(s,i){return '<th'+(perSrc>1?' colspan="'+perSrc+'"':'')+' '+(i>0?'class="lx-sep" ':'')+'style="color:'+SC[s]+'">'+S[s]+'</th>';}).join('');
    var sub=perSrc>1?'<tr><th></th>'+(d.hasCountry?'<th></th>':'')+srcs.map(function(s,i){return yhFor(years,i>0);}).join('')+'</tr>':'';
    var head='<table class="lx-t"><thead><tr>'+top+'</tr>'+sub+'</thead><tbody>';
    var body=shown.map(function(k){
      var cells=srcs.map(function(s,i){var arr=byf[k][s]||years.map(function(){return 0;});return arr.map(function(t,j){return '<td'+(j===0&&i>0?' class="lx-sep"':'')+'>'+tbadge(t)+'</td>';}).join('');}).join('');
      var cCell=d.hasCountry?'<td class="pa" style="text-align:left;color:var(--text-secondary)" title="'+(FC[k]||'')+'">'+(FC[k]||'·')+'</td>':'';
      return '<tr><td class="pa" title="'+F[k]+'">'+F[k]+'</td>'+cCell+cells+'</tr>';
    }).join('');
    host.innerHTML=head+body+'</tbody></table>';
    document.getElementById('mps').innerHTML='Firmas rankeadas en <b style="font-weight:500;color:var(--text-primary)">'+P[d.p]+'</b>'+srcLabel()+' · ordenadas por posicion '+Y[years[years.length-1]]+(d.ks.length>CAP?' · mostrando '+CAP+' de '+d.ks.length:'');}

  // Pestaña Comparacion: matriz agrupada por practice area (firmas en filas, fuentes en columnas).
  // matcompData comparte los datos filtrados entre el render (matcomp) y la descarga (downloadMatcompCSV).
  function matcompData(){
    var srcs=srcsSel(),years=yrs(),byp={};
    CE.forEach(function(c){
      if(!srcOk(c))return;
      if(selPracsC.size&&!selPracsC.has(c[1]))return;
      if(selFirmsC.size&&!selFirmsC.has(c[0]))return;
      var has=false;for(var i=0;i<years.length;i++){if(tier(c,years[i])){has=true;break;}}
      if(!has)return;
      var p=c[1],f=c[0];
      if(!byp[p])byp[p]={};
      if(!byp[p][f])byp[p][f]=S.map(function(){return Y.map(function(){return 0;});});
      byp[p][f][c[2]]=Y.map(function(_,y){return tier(c,y);});
    });
    var sortY=years[years.length-1];
    var pks=Object.keys(byp).map(Number).sort(function(a,b){return P[a].localeCompare(P[b]);});
    var groups=[];
    pks.forEach(function(p){
      var fs=Object.keys(byp[p]).map(Number);
      if(!fs.length)return;
      function bestAt(f){var vals=srcs.map(function(s){return byp[p][f][s][sortY];}).filter(function(v){return v>0;});return vals.length?Math.min.apply(null,vals):99;}
      fs.sort(function(a,b){var d=bestAt(a)-bestAt(b);return d||F[a].localeCompare(F[b]);});
      groups.push([p,fs]);
    });
    var totalRows=0;groups.forEach(function(g){totalRows+=g[1].length;});
    return {srcs:srcs,years:years,byp:byp,groups:groups,totalRows:totalRows};
  }

  function matcomp(){
    var host=document.getElementById('matc');
    var d=matcompData();
    var srcs=d.srcs,years=d.years,byp=d.byp,groups=d.groups,totalRows=d.totalRows;
    var perSrc=years.length;
    var totalCols=1+srcs.length*perSrc;
    if(!groups.length){
      document.getElementById('cps').textContent='';
      host.innerHTML='<div class="lx-empty"><i class="ti ti-database-search" aria-hidden="true"></i>Sin resultados con el filtro actual.</div>';
      return;
    }
    function yhSel(sep){return years.map(function(yi,idx){var yr=String(Y[yi]).slice(-2);return "<th style='width:34px;font-size:11px'"+(idx===0&&sep?" class='lx-sep'":"")+">'"+yr+"</th>";}).join('');}
    var head='<table class="lx-t"><thead><tr><th class="pa" style="text-align:left;width:170px">Practice area / Firma</th>'+srcs.map(function(s,i){return '<th'+(perSrc>1?' colspan="'+perSrc+'"':'')+' '+(i>0?'class="lx-sep" ':'')+'style="color:'+SC[s]+'">'+S[s]+'</th>';}).join('')+'</tr>'+(perSrc>1?'<tr><th></th>'+srcs.map(function(s,i){return yhSel(i>0);}).join('')+'</tr>':'')+'</thead><tbody>';
    var CAPC=400,out=[],used=0;
    for(var gi=0;gi<groups.length&&used<CAPC;gi++){
      var p=groups[gi][0],fs=groups[gi][1];
      var take=fs.length>CAPC-used?fs.slice(0,CAPC-used):fs;
      out.push('<tr class="grp"><td colspan="'+totalCols+'"><span class="gl">'+P[p]+' <span style="font-weight:400;color:var(--text-muted)">· '+fs.length+' firma'+(fs.length===1?'':'s')+'</span></span></td></tr>');
      take.forEach(function(f){
        var cells=srcs.map(function(s,i){return years.map(function(yi,j){return '<td'+(j===0&&i>0?' class="lx-sep"':'')+'>'+tbadge(byp[p][f][s][yi])+'</td>';}).join('');}).join('');
        out.push('<tr><td class="pa" title="'+F[f]+'">'+F[f]+'</td>'+cells+'</tr>');
      });
      used+=take.length;
    }
    host.innerHTML=head+out.join('')+'</tbody></table>';
    var sub=groups.length+' practice area'+(groups.length===1?'':'s')+' · '+f2(totalRows)+' firma'+(totalRows===1?' rankeada':'s rankeadas')+srcLabel()+' · '+yrLabel();
    if(used<totalRows)sub+=' · mostrando '+used+' — afina los filtros';
    document.getElementById('cps').textContent=sub;
  }

  function detailRows(){var rs=[];CE.forEach(function(c){if(srcOk(c))yrs().forEach(function(y){var v=tier(c,y);if(v)rs.push([Y[y],c[2],c[0],c[1],v]);});});
    rs.sort(function(a,b){return a[4]-b[4]||F[a[2]].localeCompare(F[b[2]]);});return rs;}

  function csvEsc(v){return '"'+String(v).replace(/"/g,'""')+'"';}
  function slug(s){return String(s).toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'')||'todos';}
  function dlBlob(out,name){
    var blob=new Blob(['\ufeff'+out.join('\r\n')],{type:'text/csv;charset=utf-8;'});
    var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;
    document.body.appendChild(a);a.click();document.body.removeChild(a);
    setTimeout(function(){URL.revokeObjectURL(a.href);},1000);
  }
  function yPartName(){return st.ys.size===0?'todos':(st.ys.size===1?String(Y[Array.from(st.ys)[0]]):'varios');}
  function sPartName(){return st.ss.size===0?'todas':(st.ss.size===1?slug(S[Array.from(st.ss)[0]]):'varias');}
  function downloadCSV(){
    var rs=detailRows();
    var out=[['Año','Fuente','Firma','Practice area','Tier'].map(csvEsc).join(',')];
    rs.forEach(function(r){out.push([r[0],S[r[1]],F[r[2]],P[r[3]],r[4]].map(csvEsc).join(','));});
    dlBlob(out,'rankings_'+slug(lastCountry)+'_'+yPartName()+'_'+sPartName()+'.csv');
  }
  // Exporta la matriz "Comparación de firmas por practice area" con los filtros activos
  // (mismas columnas visibles, sin el tope de 40 filas del render).
  function downloadMatpCSV(){
    var d=matpData();
    if(!d||!d.ks.length)return;
    var hdr=['Firma'].concat(d.hasCountry?['País']:[]);
    d.srcs.forEach(function(s){d.years.forEach(function(yi){hdr.push(S[s]+" "+Y[yi]);});});
    var out=[hdr.map(csvEsc).join(',')];
    d.ks.forEach(function(k){
      var row=[F[k]].concat(d.hasCountry?[FC[k]||'']:[]);
      d.srcs.forEach(function(s){var arr=d.byf[k][s]||d.years.map(function(){return 0;});arr.forEach(function(t){row.push(t||'');});});
      out.push(row.map(csvEsc).join(','));
    });
    dlBlob(out,'comparacion_'+slug(P[d.p])+'_'+slug(lastCountry)+'_'+yPartName()+'_'+sPartName()+'.csv');
  }
  // Exporta la matriz de la pestaña Comparación con los filtros activos (sin el tope de filas del render).
  function downloadMatcompCSV(){
    var d=matcompData();
    if(!d.groups.length)return;
    var hdr=['Practice area','Firma'];
    d.srcs.forEach(function(s){d.years.forEach(function(yi){hdr.push(S[s]+' '+Y[yi]);});});
    var out=[hdr.map(csvEsc).join(',')];
    d.groups.forEach(function(g){
      var p=g[0];
      g[1].forEach(function(f){
        var row=[P[p],F[f]];
        d.srcs.forEach(function(s){d.years.forEach(function(yi){var t=d.byp[p][f][s][yi];row.push(t||'');});});
        out.push(row.map(csvEsc).join(','));
      });
    });
    dlBlob(out,'comparacion_areas_'+slug(lastCountry)+'_'+yPartName()+'_'+sPartName()+'.csv');
  }
  // Exporta la tabla Top Firms con los filtros activos (todas las firmas, sin el tope de 50 filas).
  function downloadTopfirmsCSV(){
    var d=topfirmsData();
    if(!d.ks.length)return;
    var tiers=[];for(var t=1;t<=TF_MAXTIER;t++)tiers.push(t);
    var hdr=['Firma'].concat(tiers.map(function(t){return 'Tier '+t;})).concat(['Total','Puntaje']);
    var out=[hdr.map(csvEsc).join(',')];
    d.ks.forEach(function(k){
      var arr=d.byf[k],total=0;
      var row=[F[k]].concat(tiers.map(function(t){var n=arr[t]||0;total+=n;return n;}));
      row.push(total);
      row.push(d.sc[k]||0);
      out.push(row.map(csvEsc).join(','));
    });
    dlBlob(out,'top_firms_'+slug(lastCountry)+'_'+yPartName()+'_'+sPartName()+'.csv');
  }
  // Exporta la tabla Top Firms por abogados rankeados (Chambers) con el filtro de año activo.
  function downloadTopfirmsLawyersCSV(){
    if(!LW.length)return;
    var d=tflData();
    if(!d.ks.length)return;
    var tiers=[];for(var t=1;t<=LW_MAXTIER;t++)tiers.push(t);
    var hdr=['Firma'].concat(tiers.map(function(t){return 'Tier '+t;})).concat(['Total','Puntaje']);
    var out=[hdr.map(csvEsc).join(',')];
    d.ks.forEach(function(f){
      var arr=d.byf[f],total=0;
      var row=[f].concat(tiers.map(function(t){var n=arr[t]||0;total+=n;return n;}));
      row.push(total);
      row.push(d.sc[f]||0);
      out.push(row.map(csvEsc).join(','));
    });
    dlBlob(out,'top_firms_abogados_'+slug(lastCountry)+'_'+yPartName()+'.csv');
  }
  // Exporta la tabla Top Firms ponderado con los filtros activos (todas las firmas).
  function downloadTopfirmsWeightedCSV(){
    var rows=tfwData();
    if(!rows.length)return;
    var out=[['Firma','Puntaje de practicas','Rankings individuales','Puntaje ponderado'].map(csvEsc).join(',')];
    rows.forEach(function(r){ out.push([r.firm, r.ps, r.ri, Math.round(r.w*10)/10].map(csvEsc).join(',')); });
    dlBlob(out,'top_firms_ponderado_'+slug(lastCountry)+'_'+yPartName()+'_'+sPartName()+'.csv');
  }

  function table(){var rs=detailRows();
    document.getElementById('dts').textContent=f2(rs.length)+' registros con el filtro actual';
    document.getElementById('dtb').innerHTML=rs.slice(0,60).map(function(r){return '<tr><td>'+r[0]+'</td><td>'+S[r[1]]+'</td><td class="pa" style="text-align:left" title="'+F[r[2]]+'">'+F[r[2]]+'</td><td class="pa" style="text-align:left" title="'+P[r[3]]+'">'+P[r[3]]+'</td><td>'+tbadge(r[4])+'</td></tr>';}).join('');
    document.getElementById('dtn').textContent=rs.length>60?('Mostrando 60 de '+f2(rs.length)+'. Afina los filtros de año o fuente.'):'';}

  // Top Firms: por firma, cuenta en cuantos (practice area x fuente x año del filtro)
  // esta en cada Tier. Respeta los filtros de año y fuente. Con una sola fuente
  // seleccionada equivale a "en cuantas practice areas es Tier N".
  // Paginación (20 por página) para las tablas Top Firms por prácticas y por abogados.
  var TF_PER = 20, TFW_PER = 30, tfPage = 0, tflPage = 0, tfwPage = 0, tlPage = 0, tldPage = 0;
  function pager(noteId, page, total, per, cb){
    var el = document.getElementById(noteId);
    var pages = Math.ceil(total / per) || 1;
    if (pages <= 1) { el.textContent = total ? (f2(total) + ' firma' + (total === 1 ? '' : 's')) : ''; return; }
    var from = page * per + 1, to = Math.min((page + 1) * per, total);
    el.innerHTML = '<div class="lx-pager">'
      + '<button class="lx-dd-btn" type="button" data-d="-1"' + (page <= 0 ? ' disabled' : '') + ' aria-label="Anterior"><i class="ti ti-chevron-left" aria-hidden="true"></i></button>'
      + '<span>' + from + '&ndash;' + to + ' de ' + f2(total) + ' · pág. ' + (page + 1) + '/' + pages + '</span>'
      + '<button class="lx-dd-btn" type="button" data-d="1"' + (page >= pages - 1 ? ' disabled' : '') + ' aria-label="Siguiente"><i class="ti ti-chevron-right" aria-hidden="true"></i></button>'
      + '</div>';
    el.querySelectorAll('button[data-d]').forEach(function(b){ b.onclick = function(){ if (b.disabled) return; cb(page + parseInt(b.getAttribute('data-d'))); }; });
  }

  var TF_MAXTIER = 1;
  CE.forEach(function(c){ Y.forEach(function(_, y){ var t = tier(c, y); if (t > TF_MAXTIER) TF_MAXTIER = t; }); });
  function tfPoints(t){ return (t >= 1 && t <= 5) ? (6 - t) : 0; }  // Tier 1=5, Tier 2=4, Tier 3=3, Tier 4=2, Tier 5=1, resto 0
  function topfirmsData(){
    var years = yrs(), byf = {}, sc = {};
    CE.forEach(function(c){
      if (!srcOk(c)) return;
      years.forEach(function(yi){ var t = tier(c, yi); if (t) { if (!byf[c[0]]) byf[c[0]] = []; byf[c[0]][t] = (byf[c[0]][t] || 0) + 1; sc[c[0]] = (sc[c[0]] || 0) + tfPoints(t); } });
    });
    var ks = Object.keys(byf).map(Number);
    ks.sort(function(a, b){
      var d = (sc[b] || 0) - (sc[a] || 0); if (d) return d;
      for (var t = 1; t <= TF_MAXTIER; t++) { var dd = (byf[b][t] || 0) - (byf[a][t] || 0); if (dd) return dd; }
      return F[a].localeCompare(F[b]);
    });
    return { ks: ks, byf: byf, years: years, sc: sc };
  }
  function topfirms(){
    var host = document.getElementById('topf');
    var d = topfirmsData();
    if (!d.ks.length) { document.getElementById('tfs').textContent = ''; host.innerHTML = '<div class="lx-empty"><i class="ti ti-database-search" aria-hidden="true"></i>Sin firmas con el filtro actual.</div>'; document.getElementById('tfn').textContent = ''; return; }
    var tiers = []; for (var t = 1; t <= TF_MAXTIER; t++) tiers.push(t);
    var pages = Math.ceil(d.ks.length / TF_PER) || 1;
    if (tfPage >= pages) tfPage = pages - 1; if (tfPage < 0) tfPage = 0;
    var shown = d.ks.slice(tfPage * TF_PER, tfPage * TF_PER + TF_PER);
    var head = '<table class="lx-t"><thead><tr><th class="pa" style="text-align:left;width:190px">Firma</th>'
      + tiers.map(function(t){ var c = TC[t] || TC[7]; return '<th style="width:48px"><span class="lx-b" style="background:' + c[0] + ';color:' + c[1] + '">' + t + '</span></th>'; }).join('')
      + '<th style="width:52px;color:var(--text-secondary)">Total</th><th style="width:66px">Puntaje</th></tr></thead><tbody>';
    var body = shown.map(function(k){
      var arr = d.byf[k], total = 0;
      var cells = tiers.map(function(t){ var n = arr[t] || 0; total += n; return '<td' + (n ? '' : ' style="color:var(--text-muted)"') + '>' + (n || '·') + '</td>'; }).join('');
      return '<tr><td class="pa" title="' + F[k] + '">' + F[k] + '</td>' + cells + '<td>' + total + '</td><td style="font-weight:600;color:var(--text-accent)">' + f2(d.sc[k] || 0) + '</td></tr>';
    }).join('');
    host.innerHTML = head + body + '</tbody></table>';
    document.getElementById('tfs').innerHTML = 'Firmas ordenadas por puntaje &mdash; Tier 1 = 5 puntos, Tier 2 = 4, hasta Tier 5 = 1 (cuenta cada fuente y año del filtro)' + srcLabel() + ' · ' + yrLabel();
    pager('tfn', tfPage, d.ks.length, TF_PER, function(np){ tfPage = np; topfirms(); });
  }

  // Top Firms por abogados: por estudio, cuenta cuantos abogados tiene en cada Tier
  // (datos de la hoja "Consolidado Lawyer", solo Chambers). Puntaje: Tier 1=5 ... Tier 5=1, Tier 6=0.
  var LW_MAXTIER = 0; LW.forEach(function(r){ if (r.t > LW_MAXTIER) LW_MAXTIER = r.t; });
  function tflData(){
    var years = {}; yrs().forEach(function(y){ years[y] = 1; });
    var byf = {}, sc = {};
    LW.forEach(function(r){
      if (!r.t) return;              // solo tiers numericos
      if (!years[r.yi]) return;      // respeta el filtro de año
      if (!byf[r.f]) byf[r.f] = [];
      byf[r.f][r.t] = (byf[r.f][r.t] || 0) + 1;
      sc[r.f] = (sc[r.f] || 0) + tfPoints(r.t);
    });
    var ks = Object.keys(byf);
    ks.sort(function(a, b){
      var d = (sc[b] || 0) - (sc[a] || 0); if (d) return d;
      for (var t = 1; t <= LW_MAXTIER; t++) { var dd = (byf[b][t] || 0) - (byf[a][t] || 0); if (dd) return dd; }
      return a.localeCompare(b);
    });
    return { ks: ks, byf: byf, sc: sc };
  }
  function topfirmsLawyers(){
    var host = document.getElementById('topfl');
    if (!host) return;
    function empty(msg){ document.getElementById('tfls').textContent = ''; host.innerHTML = '<div class="lx-empty"><i class="ti ti-gavel" aria-hidden="true"></i>' + msg + '</div>'; document.getElementById('tfln').textContent = ''; }
    var chOn = st.ss.size === 0 || st.ss.has(1);  // Chambers = indice 1; los abogados solo vienen de Chambers
    if (!chOn) return empty('Los abogados rankeados provienen solo de Chambers. Incluye Chambers en el filtro de Fuente para verlos.');
    if (!LW.length) return empty('Sin datos de abogados para este pais.');
    var d = tflData();
    if (!d.ks.length) return empty('Sin abogados con el filtro actual.');
    var tiers = []; for (var t = 1; t <= LW_MAXTIER; t++) tiers.push(t);
    var pages = Math.ceil(d.ks.length / TF_PER) || 1;
    if (tflPage >= pages) tflPage = pages - 1; if (tflPage < 0) tflPage = 0;
    var shown = d.ks.slice(tflPage * TF_PER, tflPage * TF_PER + TF_PER);
    var head = '<table class="lx-t"><thead><tr><th class="pa" style="text-align:left;width:190px">Firma</th>'
      + tiers.map(function(t){ var c = TC[t] || TC[7]; return '<th style="width:48px"><span class="lx-b" style="background:' + c[0] + ';color:' + c[1] + '">' + t + '</span></th>'; }).join('')
      + '<th style="width:52px;color:var(--text-secondary)">Total</th><th style="width:66px">Puntaje</th></tr></thead><tbody>';
    var body = shown.map(function(f){
      var arr = d.byf[f], total = 0;
      var cells = tiers.map(function(t){ var n = arr[t] || 0; total += n; return '<td' + (n ? '' : ' style="color:var(--text-muted)"') + '>' + (n || '·') + '</td>'; }).join('');
      return '<tr><td class="pa" title="' + f + '">' + f + '</td>' + cells + '<td>' + total + '</td><td style="font-weight:600;color:var(--text-accent)">' + f2(d.sc[f] || 0) + '</td></tr>';
    }).join('');
    host.innerHTML = head + body + '</tbody></table>';
    document.getElementById('tfls').innerHTML = 'Estudios ordenados por puntaje de sus abogados rankeados en Chambers &mdash; Tier 1 = 5 puntos, hasta Tier 5 = 1, Tier 6 = 0 · ' + yrLabel();
    pager('tfln', tflPage, d.ks.length, TF_PER, function(np){ tflPage = np; topfirmsLawyers(); });
  }

  // Top Firms ponderado: combina el puntaje de prácticas (topfirmsData, respeta año+fuente)
  // con los rankings individuales (# de abogados de la firma en Chambers, respeta año).
  // Puntaje ponderado = 0.7 * puntaje de prácticas + 0.3 * rankings individuales.
  function tfwData(){
    var fd = topfirmsData();
    var scByName = {};
    fd.ks.forEach(function(k){ scByName[F[k]] = fd.sc[k] || 0; });
    var years = {}; yrs().forEach(function(y){ years[y] = 1; });
    var lc = {};
    LW.forEach(function(r){ if (years[r.yi]) lc[r.f] = (lc[r.f] || 0) + 1; });  // sin importar tier
    var names = {};
    Object.keys(scByName).forEach(function(n){ names[n] = 1; });
    Object.keys(lc).forEach(function(n){ names[n] = 1; });
    var rows = Object.keys(names).map(function(n){
      var ps = scByName[n] || 0, ri = lc[n] || 0;
      return { firm: n, ps: ps, ri: ri, w: 0.7 * ps + 0.3 * ri };
    });
    rows.sort(function(a, b){ return b.w - a.w || b.ps - a.ps || a.firm.localeCompare(b.firm); });
    return rows;
  }
  function topfirmsWeighted(){
    var host = document.getElementById('topfw');
    if (!host) return;
    var rows = tfwData();
    if (!rows.length) { document.getElementById('tfws').textContent = ''; host.innerHTML = '<div class="lx-empty"><i class="ti ti-database-search" aria-hidden="true"></i>Sin firmas con el filtro actual.</div>'; document.getElementById('tfwn').textContent = ''; return; }
    var pages = Math.ceil(rows.length / TFW_PER) || 1;
    if (tfwPage >= pages) tfwPage = pages - 1; if (tfwPage < 0) tfwPage = 0;
    var shown = rows.slice(tfwPage * TFW_PER, tfwPage * TFW_PER + TFW_PER);
    var head = '<table class="lx-t"><thead><tr>'
      + '<th class="pa" style="text-align:left;width:210px">Firma</th>'
      + '<th style="width:110px;color:var(--text-secondary)">Puntaje prácticas</th>'
      + '<th style="width:110px;color:var(--text-secondary)">Rankings individuales</th>'
      + '<th style="width:120px">Puntaje ponderado</th></tr></thead><tbody>';
    var body = shown.map(function(r){
      return '<tr><td class="pa" title="' + r.firm + '">' + r.firm + '</td>'
        + '<td>' + f2(r.ps) + '</td>'
        + '<td>' + f2(r.ri) + '</td>'
        + '<td style="font-weight:600;color:var(--text-accent)">' + r.w.toFixed(1) + '</td></tr>';
    }).join('');
    host.innerHTML = head + body + '</tbody></table>';
    document.getElementById('tfws').innerHTML = 'Ordenadas por puntaje ponderado = 70% puntaje de prácticas + 30% rankings individuales (abogados en Chambers)' + srcLabel() + ' · ' + yrLabel();
    pager('tfwn', tfwPage, rows.length, TFW_PER, function(np){ tfwPage = np; topfirmsWeighted(); });
  }

  // ===== Top Lawyers (hoja "Consolidado Lawyer", solo Chambers) =====
  function chLwOk(){ return st.ss.size === 0 || st.ss.has(1); }  // Chambers = índice 1
  // Practice areas presentes en la data de abogados (para el filtro del detalle)
  var P_LW = (function(){ var s = {}; LW.forEach(function(r){ if (r.p) s[r.p] = 1; }); return Object.keys(s).sort(); })();
  var plwIdx = {}; P_LW.forEach(function(p, i){ plwIdx[p] = i; });
  var selTLPracs = new Set();

  // Ranking: por abogado, cuenta en cuántas practice areas está en cada Tier + puntaje.
  function topLawyersData(){
    var years = {}; yrs().forEach(function(y){ years[y] = 1; });
    var byl = {}, sc = {}, firmOf = {};
    LW.forEach(function(r){
      if (!r.lw || !r.t) return;      // necesita abogado y tier numérico
      if (!years[r.yi]) return;       // respeta filtro de año
      if (!byl[r.lw]) { byl[r.lw] = []; firmOf[r.lw] = r.f; }
      byl[r.lw][r.t] = (byl[r.lw][r.t] || 0) + 1;
      sc[r.lw] = (sc[r.lw] || 0) + tfPoints(r.t);
    });
    var ks = Object.keys(byl);
    ks.sort(function(a, b){
      var d = (sc[b] || 0) - (sc[a] || 0); if (d) return d;
      for (var t = 1; t <= LW_MAXTIER; t++) { var dd = (byl[b][t] || 0) - (byl[a][t] || 0); if (dd) return dd; }
      return a.localeCompare(b);
    });
    return { ks: ks, byl: byl, sc: sc, firmOf: firmOf };
  }
  function topLawyers(){
    var host = document.getElementById('tl-tbl');
    if (!host) return;
    function empty(msg){ document.getElementById('tl-sub').textContent = ''; host.innerHTML = '<div class="lx-empty"><i class="ti ti-user-star" aria-hidden="true"></i>' + msg + '</div>'; document.getElementById('tl-note').textContent = ''; }
    if (!chLwOk()) return empty('Los abogados rankeados provienen solo de Chambers. Incluye Chambers en el filtro de Fuente para verlos.');
    if (!LW.length) return empty('Sin datos de abogados para este país.');
    var d = topLawyersData();
    if (!d.ks.length) return empty('Sin abogados con el filtro actual.');
    var tiers = []; for (var t = 1; t <= LW_MAXTIER; t++) tiers.push(t);
    var pages = Math.ceil(d.ks.length / TF_PER) || 1;
    if (tlPage >= pages) tlPage = pages - 1; if (tlPage < 0) tlPage = 0;
    var shown = d.ks.slice(tlPage * TF_PER, tlPage * TF_PER + TF_PER);
    var head = '<table class="lx-t"><thead><tr><th class="pa" style="text-align:left;width:190px">Abogado</th><th class="pa" style="text-align:left;width:170px">Firma</th>'
      + tiers.map(function(t){ var c = TC[t] || TC[7]; return '<th style="width:44px"><span class="lx-b" style="background:' + c[0] + ';color:' + c[1] + '">' + t + '</span></th>'; }).join('')
      + '<th style="width:50px;color:var(--text-secondary)">Total</th><th style="width:64px">Puntaje</th></tr></thead><tbody>';
    var body = shown.map(function(lw){
      var arr = d.byl[lw], total = 0;
      var cells = tiers.map(function(t){ var n = arr[t] || 0; total += n; return '<td' + (n ? '' : ' style="color:var(--text-muted)"') + '>' + (n || '·') + '</td>'; }).join('');
      return '<tr><td class="pa" title="' + lw + '">' + lw + '</td><td class="pa" title="' + d.firmOf[lw] + '">' + d.firmOf[lw] + '</td>' + cells + '<td>' + total + '</td><td style="font-weight:600;color:var(--text-accent)">' + f2(d.sc[lw] || 0) + '</td></tr>';
    }).join('');
    host.innerHTML = head + body + '</tbody></table>';
    document.getElementById('tl-sub').innerHTML = 'Abogados ordenados por puntaje &mdash; Tier 1 = 5 puntos, hasta Tier 5 = 1, Tier 6 = 0 (cuenta cada practice area del año del filtro) · ' + yrLabel();
    pager('tl-note', tlPage, d.ks.length, TF_PER, function(np){ tlPage = np; topLawyers(); });
  }
  // Detalle: cada ranking individual, filtrable por practice area.
  function topLawyersDetailData(){
    var years = {}; yrs().forEach(function(y){ years[y] = 1; });
    var rs = [];
    LW.forEach(function(r){
      if (!r.lw || !r.t) return;
      if (!years[r.yi]) return;
      if (selTLPracs.size && !selTLPracs.has(plwIdx[r.p])) return;
      rs.push([r.lw, r.f, r.p, r.t]);
    });
    rs.sort(function(a, b){ return a[3] - b[3] || a[0].localeCompare(b[0]); });
    return rs;
  }
  function topLawyersDetail(){
    var host = document.getElementById('tld-tbl');
    if (!host) return;
    function empty(msg){ document.getElementById('tld-sub').textContent = ''; host.innerHTML = '<div class="lx-empty"><i class="ti ti-list-details" aria-hidden="true"></i>' + msg + '</div>'; document.getElementById('tld-note').textContent = ''; }
    if (!chLwOk()) return empty('Los abogados rankeados provienen solo de Chambers. Incluye Chambers en el filtro de Fuente para verlos.');
    if (!LW.length) return empty('Sin datos de abogados para este país.');
    var rs = topLawyersDetailData();
    if (!rs.length) return empty('Sin abogados con el filtro actual.');
    var PER = 30, pages = Math.ceil(rs.length / PER) || 1;
    if (tldPage >= pages) tldPage = pages - 1; if (tldPage < 0) tldPage = 0;
    var shown = rs.slice(tldPage * PER, tldPage * PER + PER);
    var head = '<table class="lx-t" style="font-size:12.5px"><thead><tr><th class="pa" style="text-align:left;width:190px">Abogado</th><th class="pa" style="text-align:left;width:170px">Firma</th><th class="pa" style="text-align:left">Practice area</th><th style="width:44px">Tier</th></tr></thead><tbody>';
    var body = shown.map(function(r){ return '<tr><td class="pa" title="' + r[0] + '">' + r[0] + '</td><td class="pa" title="' + r[1] + '">' + r[1] + '</td><td class="pa" title="' + r[2] + '">' + r[2] + '</td><td>' + tbadge(r[3]) + '</td></tr>'; }).join('');
    host.innerHTML = head + body + '</tbody></table>';
    document.getElementById('tld-sub').textContent = f2(rs.length) + ' rankings individuales con el filtro actual';
    pager('tld-note', tldPage, rs.length, PER, function(np){ tldPage = np; topLawyersDetail(); });
  }
  function downloadTopLawyersCSV(){
    if (!LW.length) return;
    var d = topLawyersData();
    if (!d.ks.length) return;
    var tiers = []; for (var t = 1; t <= LW_MAXTIER; t++) tiers.push(t);
    var hdr = ['Abogado', 'Firma'].concat(tiers.map(function(t){ return 'Tier ' + t; })).concat(['Total', 'Puntaje']);
    var out = [hdr.map(csvEsc).join(',')];
    d.ks.forEach(function(lw){
      var arr = d.byl[lw], total = 0;
      var row = [lw, d.firmOf[lw]].concat(tiers.map(function(t){ var n = arr[t] || 0; total += n; return n; }));
      row.push(total); row.push(d.sc[lw] || 0);
      out.push(row.map(csvEsc).join(','));
    });
    dlBlob(out, 'top_lawyers_' + slug(lastCountry) + '_' + yPartName() + '.csv');
  }
  function downloadTopLawyersDetailCSV(){
    var rs = topLawyersDetailData();
    if (!rs.length) return;
    var out = [['Abogado', 'Firma', 'Practice area', 'Tier'].map(csvEsc).join(',')];
    rs.forEach(function(r){ out.push([r[0], r[1], r[2], r[3]].map(csvEsc).join(',')); });
    dlBlob(out, 'detalle_abogados_' + slug(lastCountry) + '_' + yPartName() + '.csv');
  }

  function render(){tfPage=0;tflPage=0;tfwPage=0;tlPage=0;tldPage=0;kpis();table();matp();matcomp();topfirmsWeighted();topfirms();topfirmsLawyers();topLawyers();topLawyersDetail();
    var yrOpts = Y.map(function(yr, idx){
      return { l: String(yr), v: idx };
    }).concat([{ l: 'Todos', v: 'all' }]);
    seg('sy', yrOpts, function(v){return v==='all'?st.ys.size===0:st.ys.has(v);}, function(v){
      if(v==='all')st.ys=new Set();
      else{if(st.ys.has(v))st.ys.delete(v);else st.ys.add(v);if(st.ys.size===Y.length)st.ys=new Set();}
      render();});
    seg('ss', [{l:'Todas',v:'all'}].concat(S.map(function(name,i){return {l:name,v:i};})), function(v){return v==='all'?st.ss.size===0:st.ss.has(v);}, function(v){
      if(v==='all')st.ss=new Set();
      else{if(st.ss.has(v))st.ss.delete(v);else st.ss.add(v);if(st.ss.size===S.length)st.ss=new Set();}
      render();});}
  function renderFirm(){evo();heat();}

  // Auto-seleccion: conserva la practice elegida por el usuario si existe en este pais;
  // si no, elige la de mas rankings en el ultimo año (desempate alfabetico).
  (function(){
    if(lastPractice){var idx=P.indexOf(lastPractice);if(idx!==-1){st.p=idx;return;}}
    var pc={},ly=Y.length-1;
    CE.forEach(function(c){if(tier(c,ly))pc[c[1]]=(pc[c[1]]||0)+1;});
    var pks=Object.keys(pc);
    if(pks.length){pks.sort(function(a,b){return pc[b]-pc[a]||P[+a].localeCompare(P[+b]);});st.p=+pks[0];}
    else if(P.length){st.p=0;}
  })();
  makeDDSingle('lx-dd-prac-r', P, function(){return st.p==='all'?-1:st.p;}, function(idx){st.p=idx;lastPractice=P[idx];matp();});

  var sf=document.getElementById('sf');sf.innerHTML=F.map(function(f,i){return '<option value="'+i+'">'+f+'</option>';}).join('');
  sf.onchange=function(){st.f=+this.value;evo();};
  (function(){var c={};CE.forEach(function(x){Y.forEach(function(_, y){if(tier(x,y))c[x[0]]=(c[x[0]]||0)+1;});});st.f=+Object.keys(c).sort(function(a,b){return c[b]-c[a];})[0];sf.value=st.f;st.fh=st.f;})();
  makeDDSingle('lx-dd-firm-h', F, function(){return st.fh;}, function(idx){st.fh=idx;heat();});
  
  // DROPDOWNS MULTI-SELECT (buscador + seleccionar todas/limpiar + checkboxes)
  function makeDD(hostId, labelBase, items, sel, onApply) {
    var host = document.getElementById(hostId);
    if (!host) return;
    host.innerHTML = '<button class="lx-dd-btn" type="button"><span></span><i class="ti ti-chevron-down" style="font-size:11px;margin-left:4px" aria-hidden="true"></i></button>'
      + '<div class="lx-dd-menu"><input type="text" class="lx-dd-search" placeholder="Buscar...">'
      + '<div class="lx-dd-actions"><span class="lx-dd-action-btn" data-a="all">Seleccionar todas</span><span class="lx-dd-action-btn" data-a="none">Limpiar</span></div>'
      + '<div class="lx-dd-list"></div></div>';
    var btn = host.querySelector('.lx-dd-btn'), lbl = btn.querySelector('span');
    var list = host.querySelector('.lx-dd-list'), search = host.querySelector('.lx-dd-search');
    function updateLbl() { lbl.textContent = labelBase + ': ' + (sel.size === 0 ? 'Todas' : (sel.size === 1 ? items[Array.from(sel)[0]] : sel.size + ' seleccionadas')); }
    function rebuild() {
      list.innerHTML = '';
      items.forEach(function(name, idx) {
        var label = document.createElement('label');
        label.className = 'lx-dd-item';
        var chk = document.createElement('input');
        chk.type = 'checkbox';
        chk.checked = sel.has(idx);
        chk.onchange = function() { if (this.checked) sel.add(idx); else sel.delete(idx); updateLbl(); onApply(); };
        var span = document.createElement('span');
        span.textContent = name; span.title = name;
        label.appendChild(chk); label.appendChild(span); list.appendChild(label);
      });
      updateLbl();
    }
    btn.onclick = function(e) {
      e.stopPropagation();
      var open = host.classList.contains('open');
      document.querySelectorAll('.lx-dd.open').forEach(function(d){ d.classList.remove('open'); });
      if (!open) host.classList.add('open');
    };
    search.oninput = function() {
      var q = this.value.toLowerCase().trim();
      var its = list.children;
      for (var i = 0; i < its.length; i++) { its[i].style.display = its[i].textContent.toLowerCase().indexOf(q) !== -1 ? 'flex' : 'none'; }
    };
    host.querySelector('[data-a="all"]').onclick = function() { items.forEach(function(_, i){ sel.add(i); }); rebuild(); onApply(); };
    host.querySelector('[data-a="none"]').onclick = function() { sel.clear(); rebuild(); onApply(); };
    rebuild();
  }
  // DROPDOWN SINGLE-SELECT (buscador + una sola opcion elegida; mismo estilo que makeDD)
  function makeDDSingle(hostId, items, getIdx, onPick) {
    var host = document.getElementById(hostId);
    if (!host) return;
    host.innerHTML = '<button class="lx-dd-btn" type="button"><span></span><i class="ti ti-chevron-down" style="font-size:11px;margin-left:4px" aria-hidden="true"></i></button>'
      + '<div class="lx-dd-menu"><input type="text" class="lx-dd-search" placeholder="Buscar...">'
      + '<div class="lx-dd-list"></div></div>';
    var btn = host.querySelector('.lx-dd-btn'), lbl = btn.querySelector('span');
    var list = host.querySelector('.lx-dd-list'), search = host.querySelector('.lx-dd-search');
    function updateLbl() { var i = getIdx(); lbl.textContent = (i >= 0 && items[i] !== undefined) ? items[i] : 'Seleccionar...'; }
    function rebuild() {
      list.innerHTML = '';
      var cur = getIdx();
      items.forEach(function(name, idx) {
        var item = document.createElement('div');
        item.className = 'lx-dd-item';
        if (idx === cur) { item.style.background = 'var(--bg-accent)'; item.style.color = 'var(--text-accent)'; }
        var span = document.createElement('span');
        span.textContent = name; span.title = name;
        item.appendChild(span);
        item.onclick = function() { host.classList.remove('open'); onPick(idx); updateLbl(); rebuild(); };
        list.appendChild(item);
      });
      updateLbl();
    }
    btn.onclick = function(e) {
      e.stopPropagation();
      var open = host.classList.contains('open');
      document.querySelectorAll('.lx-dd.open').forEach(function(d){ d.classList.remove('open'); });
      if (!open) host.classList.add('open');
    };
    search.oninput = function() {
      var q = this.value.toLowerCase().trim();
      var its = list.children;
      for (var i = 0; i < its.length; i++) { its[i].style.display = its[i].textContent.toLowerCase().indexOf(q) !== -1 ? 'flex' : 'none'; }
    };
    rebuild();
  }
  var selectedFirms = new Set();
  var selPracsC = new Set();
  var selFirmsC = new Set();
  makeDD('lx-dd-firms', 'Firmas', F, selectedFirms, function(){ matp(); });
  makeDD('lx-dd-pracs', 'Practice areas', P, selPracsC, function(){ matcomp(); });
  makeDD('lx-dd-firms-c', 'Firmas', F, selFirmsC, function(){ matcomp(); });
  makeDD('lx-dd-tl-prac', 'Practice areas', P_LW, selTLPracs, function(){ tldPage = 0; topLawyersDetail(); });
  if (!window.__lxDocClick) {
    window.__lxDocClick = true;
    document.addEventListener('click', function(e) {
      document.querySelectorAll('.lx-dd.open').forEach(function(dd) {
        if (!dd.contains(e.target)) dd.classList.remove('open');
      });
    });
  }
  
  // Pestañas: alterna paneles y restaura la activa tras re-inits por cambio de pais
  function setTab(t){
    lastTab=t;
    var bs=document.getElementById('lx-tabs').children;
    for(var i=0;i<bs.length;i++){
      var k=bs[i].getAttribute('data-tab'),on=(k===t);
      bs[i].className=on?'on':'';
      bs[i].setAttribute('aria-selected',on?'true':'false');
      var pn=document.getElementById('lx-tab-'+k);
      if(pn)pn.className='lx-tabpanel'+(on?' on':'');
    }
    if(t==='resumen'){var ch=Chart.getChart(document.getElementById('cE'));if(ch)ch.resize();}
  }
  (function(){var bs=document.getElementById('lx-tabs').children;for(var i=0;i<bs.length;i++){(function(b){b.onclick=function(){setTab(b.getAttribute('data-tab'));};})(bs[i]);}})();

  var csvBtn=document.getElementById('lx-csv');
  if(csvBtn)csvBtn.onclick=downloadCSV;

  var csvMatpBtn=document.getElementById('lx-csv-matp');
  if(csvMatpBtn)csvMatpBtn.onclick=downloadMatpCSV;

  var csvCompBtn=document.getElementById('lx-csv-comp');
  if(csvCompBtn)csvCompBtn.onclick=downloadMatcompCSV;

  var csvTopWBtn=document.getElementById('lx-csv-topw');
  if(csvTopWBtn)csvTopWBtn.onclick=downloadTopfirmsWeightedCSV;

  var csvTopBtn=document.getElementById('lx-csv-top');
  if(csvTopBtn)csvTopBtn.onclick=downloadTopfirmsCSV;

  var csvTopLBtn=document.getElementById('lx-csv-topl');
  if(csvTopLBtn)csvTopLBtn.onclick=downloadTopfirmsLawyersCSV;

  var csvTlBtn=document.getElementById('lx-csv-tl');
  if(csvTlBtn)csvTlBtn.onclick=downloadTopLawyersCSV;
  var csvTldBtn=document.getElementById('lx-csv-tld');
  if(csvTldBtn)csvTldBtn.onclick=downloadTopLawyersDetailCSV;

  render();renderFirm();setTab(lastTab);
}
})();
</script>'''

# Inyectamos el PRACTICE_MAP en el JS del core
CORE_RENDERED = CORE.replace('__PRACTICE_MAP__', PRACTICE_MAP_JSON)

# Escribir widget_core.html
open('widget_core.html', 'w', encoding='utf-8').write(CORE_RENDERED)

VARS = ''':root{--font-sans:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
--surface-0:#faf9f5;--surface-1:#f3f1ea;--surface-2:#ffffff;--border:rgba(11,11,11,.12);--border-strong:rgba(11,11,11,.22);
--radius:8px;--text-primary:#1a1a18;--text-secondary:#5f5e5a;--text-muted:#8a8880;
--bg-accent:#E6F1FB;--text-accent:#0C447C;--text-success:#0F6E56;--text-danger:#A32D2D;}
[data-mode=dark]{--surface-0:#191917;--surface-1:#22221f;--surface-2:#2a2a27;--border:rgba(255,255,255,.14);--border-strong:rgba(255,255,255,.24);
--text-primary:#f5f4ef;--text-secondary:#c3c2b7;--text-muted:#898781;--bg-accent:#0C447C;--text-accent:#B5D4F4;--text-success:#5DCAA5;--text-danger:#F09595;}
body{background:var(--surface-0);margin:0;padding:24px 20px 60px;font-family:var(--font-sans)}
.page{max-width:960px;margin:0 auto}
h1{font-size:24px;font-weight:600;letter-spacing:-.02em;color:var(--text-primary);margin:0 0 4px}
.tag{color:var(--text-secondary);font-size:13px;margin:0 0 8px}
select{height:36px;border:.5px solid var(--border-strong);border-radius:var(--radius);background:var(--surface-2);color:var(--text-primary);padding:0 8px;font-size:13px}'''

STANDALONE = ('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
  '<meta name="viewport" content="width=device-width,initial-scale=1">'
  '<title>Rankings legales Peru — Legal 500, Chambers, Leaders League, ITR World Tax &amp; Latin Lawyer 250</title>'
  '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@3.5.0/dist/tabler-icons.min.css">'
  '<style>' + VARS + '</style></head><body><div class="page">'
  '<div style="display:flex;align-items:flex-end;justify-content:space-between;gap:12px">'
  '<div><h1>Rankings legales · Peru</h1>'
  '<p class="tag" id="lx-tag-title" style="margin-bottom:0">Legal 500, Chambers, Leaders League, ITR World Tax y Latin Lawyer 250</p></div>'
  '<button id="lx-theme-toggle" type="button" class="lx-dd-btn" aria-label="Cambiar a modo oscuro" title="Cambiar tema" style="flex:none"><i class="ti ti-moon" aria-hidden="true"></i></button>'
  '</div>'
  + CORE_RENDERED + '</div>'
  '</body></html>')

open('index.html', 'w', encoding='utf-8').write(STANDALONE)
print('Dashboard HTML (index.html) y widget generados dinámicamente con éxito conectando con Consolidado.')

