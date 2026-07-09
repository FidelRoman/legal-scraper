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
.lx-h{font-size:16px;font-weight:500;margin:1.7rem 0 .5rem;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.lx-sub{color:var(--text-secondary);font-size:12.5px;margin:0 0 .7rem}
.lx-k{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px}
.lx-kc{background:var(--surface-1);border-radius:var(--radius);padding:.7rem .85rem}
.lx-kc .l{font-size:12px;color:var(--text-secondary)}
.lx-kc .v{font-size:23px;font-weight:500;margin-top:2px}
.lx-c{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end;margin:.3rem 0}
.lx-f{display:flex;flex-direction:column;gap:5px}
.lx-f>span{font-size:11.5px;color:var(--text-secondary)}
.lx-s{display:inline-flex;border:.5px solid var(--border-strong);border-radius:var(--radius);overflow:hidden}
.lx-s button{border:none;background:transparent;padding:7px 11px;font-size:12.5px;color:var(--text-secondary);cursor:pointer;border-right:.5px solid var(--border)}
.lx-s button:last-child{border-right:none}
.lx-s button.on{background:var(--bg-accent);color:var(--text-accent);font-weight:500}
.lx select{min-width:150px}
.lx-mv{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.lx-mv h4{font-size:13px;font-weight:500;margin:0 0 6px;display:flex;align-items:center;gap:5px}
.lx-mv .r{display:flex;justify-content:space-between;gap:8px;font-size:12.5px;padding:3px 0;border-bottom:.5px solid var(--border)}
.lx-mv .r span:first-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lx-note{font-size:12px;color:var(--text-muted);margin-top:8px}
.lx-t{width:100%;border-collapse:collapse;font-size:12px;table-layout:fixed}
.lx-t th{color:var(--text-secondary);font-weight:400;padding:5px 4px;border-bottom:.5px solid var(--border)}
.lx-t td{padding:4px;border-bottom:.5px solid var(--border);text-align:center}
.lx-t td.pa{text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lx-b{display:inline-block;min-width:20px;padding:1px 5px;border-radius:5px;font-size:11px;font-weight:500}
.lx-sep{border-left:.5px solid var(--border-strong)}
@keyframes spin { 100% { transform: rotate(360deg); } }
@media(max-width:520px){.lx-mv{grid-template-columns:1fr}}

/* CSS del Dropdown de Firmas */
.lx-dd{position:relative;display:inline-block}
.lx-dd-btn{display:inline-flex;align-items:center;gap:6px;height:32px;border:.5px solid var(--border-strong);border-radius:var(--radius);background:var(--surface-2);color:var(--text-primary);padding:0 10px;font-size:12.5px;cursor:pointer;outline:none;user-select:none}
.lx-dd-btn:hover{background:var(--surface-1)}
.lx-dd-menu{display:none;position:absolute;right:0;top:100%;z-index:1000;width:250px;background:var(--surface-2);border:.5px solid var(--border-strong);border-radius:var(--radius);box-shadow:0 4px 20px rgba(0,0,0,0.15);padding:10px;margin-top:6px;box-sizing:border-box}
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

<!-- Spinner de Carga -->
<div id="lx-loading" style="text-align:center;padding:80px 40px;color:var(--text-secondary);font-family:var(--font-sans);">
  <i class="ti ti-loader-2" style="font-size:32px;animation:spin 1s linear infinite;display:inline-block;"></i>
  <div style="margin-top:12px;font-size:14px;font-weight:500;">Cargando rankings consolidados desde Google Sheets...</div>
</div>

<div class="lx" id="lx-content" style="display:none;">
  <div class="lx-k" id="kp"></div>
  <div class="lx-h"><i class="ti ti-filter" aria-hidden="true"></i>Filtros</div>
  <div class="lx-c">
    <div class="lx-f" id="sc-wrap" style="display:none"><span>País</span><div class="lx-s" id="sc"></div></div>
    <div class="lx-f"><span>Año</span><div class="lx-s" id="sy"></div></div>
    <div class="lx-f"><span>Fuente</span><div class="lx-s" id="ss"></div></div>
  </div>


  <div class="lx-h" style="margin-top:1.3rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
    <span style="display:inline-flex; align-items:center; gap:8px"><i class="ti ti-users" aria-hidden="true"></i>Comparación de firmas por practice area</span>
    <div class="lx-dd" id="lx-dd-firms">
      <button class="lx-dd-btn" id="lx-dd-btn-firms">
        <span>Comparar: Todas</span>
        <i class="ti ti-chevron-down" style="font-size:11px; margin-left:4px"></i>
      </button>
      <div class="lx-dd-menu" id="lx-dd-menu-firms">
        <input type="text" class="lx-dd-search" id="lx-dd-search-firms" placeholder="Buscar firma...">
        <div class="lx-dd-actions">
          <span class="lx-dd-action-btn" id="lx-dd-all-firms">Seleccionar todas</span>
          <span class="lx-dd-action-btn" id="lx-dd-none-firms">Limpiar</span>
        </div>
        <div class="lx-dd-list" id="lx-dd-list-firms"></div>
      </div>
    </div>
  </div>
  <div class="lx-f" style="margin-bottom:.3rem"><span>Practice area</span><select id="sp" style="min-width:280px;max-width:100%"></select></div>
  <div class="lx-sub" id="mps"></div>
  <div id="matp"></div>

  <div class="lx-h"><i class="ti ti-chart-line" aria-hidden="true"></i>Evolución de una firma</div>
  <div class="lx-f" style="margin-bottom:.3rem"><span>Firma</span><select id="sf" style="min-width:280px;max-width:100%"></select></div>
  <div class="lx-sub" id="evs"></div>
  <div style="display:flex;flex-wrap:wrap;gap:16px;margin:2px 0 8px;font-size:12px;color:var(--text-secondary)">
    <span style="display:flex;align-items:center;gap:5px"><span style="width:11px;height:11px;border-radius:2px;background:#2a78d6"></span>Legal 500</span>
    <span style="display:flex;align-items:center;gap:5px"><span style="width:11px;height:11px;border-radius:2px;background:#1baf7a"></span>Chambers</span>
    <span style="display:flex;align-items:center;gap:5px"><span style="width:11px;height:11px;border-radius:2px;background:#e2a100"></span>Leaders League</span>
    <span style="display:flex;align-items:center;gap:5px"><span style="width:11px;height:11px;border-radius:2px;background:#d0563c"></span>ITR World Tax</span>
    <span style="display:flex;align-items:center;gap:5px"><span style="width:11px;height:11px;border-radius:2px;background:#8a5cd6"></span>Latin Lawyer 250</span>
    <span style="color:var(--text-muted)">sólido = total · punteado = Tier/Band/Mención 1</span>
  </div>
  <div style="position:relative;width:100%;height:250px"><canvas id="cE" role="img" aria-label="Lineas de evolucion de la firma por año"></canvas></div>

  <div class="lx-h" style="margin-top:1.3rem"><i class="ti ti-layout-grid" aria-hidden="true"></i>Evolucion por practice area</div>
  <div class="lx-sub" id="hms">Tier/Band por año en cada practica. Mas oscuro = mejor posicion. · = no rankeada.</div>
  <div id="heat"></div>

  <div class="lx-h"><i class="ti ti-arrows-up-down" aria-hidden="true"></i><span id="mov-title">Movimientos</span></div>
  <div class="lx-sub">Cambio en numero de rankings por firma (respeta fuente y practice area). Sube = mas practicas rankeadas.</div>
  <div class="lx-mv">
    <div><h4 style="color:var(--text-success)"><i class="ti ti-trending-up" aria-hidden="true"></i>Suben</h4><div id="mu"></div></div>
    <div><h4 style="color:var(--text-danger)"><i class="ti ti-trending-down" aria-hidden="true"></i>Bajan</h4><div id="md"></div></div>
  </div>

  <div class="lx-h"><i class="ti ti-table" aria-hidden="true"></i>Detalle</div>
  <div class="lx-sub" id="dts"></div>
  <table class="lx-t" style="font-size:12.5px"><thead><tr>
    <th style="width:44px">Año</th><th style="width:100px">Fuente</th><th class="pa" style="text-align:left">Firma</th><th class="pa" style="text-align:left">Practice area</th><th style="width:40px">Tier</th>
  </tr></thead><tbody id="dtb"></tbody></table>
  <div class="lx-note" id="dtn"></div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<script>
(function(){
var CSV_URL = "https://docs.google.com/spreadsheets/d/1vEVRL3jUO2ZFT0Dx_2ha15BYCoUGmgOHeMneacu0Vhg/gviz/tq?tqx=out:csv&sheet=Consolidado";
var SEG_URL = "https://docs.google.com/spreadsheets/d/1vEVRL3jUO2ZFT0Dx_2ha15BYCoUGmgOHeMneacu0Vhg/gviz/tq?tqx=out:csv&sheet=Segments";
var NORM_URL = "https://docs.google.com/spreadsheets/d/1vEVRL3jUO2ZFT0Dx_2ha15BYCoUGmgOHeMneacu0Vhg/gviz/tq?tqx=out:csv&sheet=Normalizar";
var PM = __PRACTICE_MAP__;
var S = ['Legal 500', 'Chambers', 'Leaders League', 'ITR World Tax', 'Latin Lawyer 250'];
var SC = ['#2a78d6', '#1baf7a', '#e2a100', '#d0563c', '#8a5cd6'];
var SEGMAP = {};
var FIRMMAP = {};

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
  if (key.indexOf("most in demand arbitrators") !== -1) {
    return "Dispute Resolution: Arbitrators (individuals)";
  }
  return SEGMAP[key] || PM[key] || seg.trim();
}

function canonFirm(title) {
  if (!title) return "";
  var key = title.replace(/\s+/g, ' ').trim().toLowerCase();
  return FIRMMAP[key] || title.trim();
}

Promise.all([
  fetch(CSV_URL).then(function(res) { return res.text(); }),
  fetch(SEG_URL).then(function(res) { return res.text(); }).catch(function() { return ''; }),
  fetch(NORM_URL).then(function(res) { return res.text(); }).catch(function() { return ''; })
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

    // Arma F/P/CE para el país elegido y (re)monta el dashboard
    function buildAndInit(country) {
      var cells = country === 'all' ? rawCells : rawCells.filter(function(c){ return c.country === country; });
      var firmsSet = new Set();
      var practsSet = new Set();
      cells.forEach(function(c){ firmsSet.add(c.firm); practsSet.add(c.practice); });

      var F = Array.from(firmsSet).sort();
      var P = Array.from(practsSet).sort();

      var fi = {}; F.forEach(function(f, idx){ fi[f] = idx; });
      var pi = {}; P.forEach(function(p, idx){ pi[p] = idx; });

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

      initDashboard(F, P, CE, Y, S);
    }

    // Filtro de país: se construye con los valores presentes en la columna Pais al cargar,
    // así que países nuevos en el sheet aparecen solos, sin regenerar el dashboard.
    var COUNTRIES = Array.from(countriesSet).sort();
    if (COUNTRIES.length) {
      document.getElementById('sc-wrap').style.display = '';
      var scEl = document.getElementById('sc');
      var renderCountry = function(cur) {
        scEl.innerHTML = '';
        [{l:'Todos', v:'all'}].concat(COUNTRIES.map(function(c){ return {l:c, v:c}; })).forEach(function(o){
          var b = document.createElement('button');
          b.textContent = o.l;
          if (o.v === cur) b.className = 'on';
          b.onclick = function(){ renderCountry(o.v); buildAndInit(o.v); };
          scEl.appendChild(b);
        });
      };
      renderCountry('all');
    }

    // Ocultar spinner y mostrar panel
    document.getElementById('lx-loading').style.display = 'none';
    document.getElementById('lx-content').style.display = 'block';

    buildAndInit('all');
  })
  .catch(function(err) {
    document.getElementById('lx-loading').innerHTML = 
      '<div style="color:var(--text-danger);font-weight:500;padding:40px 0;">' +
      '<i class="ti ti-alert-triangle" style="font-size:32px;display:block;margin-bottom:8px;"></i>' +
      'Error cargando los datos desde Google Sheets: ' + err.message + '</div>';
  });

function initDashboard(F, P, CE, Y, S) {
  var TC={1:['#0C447C','#fff'],2:['#185FA5','#fff'],3:['#378ADD','#fff'],4:['#85B7EB','#042C53'],5:['#B5D4F4','#042C53'],6:['#CFCDBF','#2C2C2A'],7:['#B4B2A9','#2C2C2A']};
  var st={y: Y.length - 1, s:'all', p:'all', f:0};
  var cs=getComputedStyle(document.documentElement);function tk(n,d){var v=cs.getPropertyValue(n).trim();return v||d;}
  var dk=matchMedia('(prefers-color-scheme: dark)').matches;
  var ink=tk('--text-primary',dk?'#fff':'#111'),grid=dk?'#2c2c2a':'#e1e0d9';
  Chart.defaults.font.family=tk('--font-sans','sans-serif');Chart.defaults.color=tk('--text-secondary','#888');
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

  function seg(id,opts,cur,cb){var e=document.getElementById(id);e.innerHTML='';opts.forEach(function(o){var b=document.createElement('button');b.textContent=o.l;if(o.v===cur)b.className='on';b.onclick=function(){cb(o.v);};e.appendChild(b);});}
  function srcOk(c){return st.s==='all'||c[2]===st.s;}
  function pOk(c){return st.p==='all'||c[1]===st.p;}
  function yrs(){return st.y==='all'? Y.map(function(_, idx){ return idx; }) :[st.y];}

  function kpis(){var t=0,t1=0,uf={};CE.forEach(function(c){if(srcOk(c)&&pOk(c))yrs().forEach(function(y){var v=tier(c,y);if(v){t++;if(v===1)t1++;uf[c[0]]=1;}});});
    var pct=t?Math.round(t1/t*100):0;
    var k=[['Total rankings',f2(t)],['Marcas unicas',f2(Object.keys(uf).length)],['Rankings Tier 1',f2(t1)],['Comparten Tier 1',''+pct+'%']];
    document.getElementById('kp').innerHTML=k.map(function(x){return '<div class="lx-kc"><div class="l">'+x[0]+'</div><div class="v">'+x[1]+'</div></div>';}).join('');}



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
      return {label:name,data:series(f,s,0),borderColor:SC[s],backgroundColor:SC[s],tension:.25,borderWidth:2,pointRadius:3};
    }).concat(S.map(function(name,s){
      return {label:name+' · '+(s===1?'Band 1':'Tier 1'),data:series(f,s,1),borderColor:SC[s],borderDash:[4,3],borderWidth:1.5,pointRadius:2,backgroundColor:SC[s]};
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
        plugins:{legend:{display:false}},
        scales:{x:{grid:{display:false},ticks:{color:ink},border:{display:false}},y:{grid:{color:grid},ticks:{precision:0},border:{display:false},beginAtZero:true}}
      }});}

  function heat(){var f=st.f;var byp={};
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

  function matp(){var host=document.getElementById('matp');
    var dd = document.getElementById('lx-dd-firms');
    if (st.p === 'all') {
      if (dd) dd.style.display = 'none';
      document.getElementById('mps').textContent='Elige una practice area en Filtros para comparar las firmas rankeadas en ella.';
      host.innerHTML='';
      return;
    } else {
      if (dd) dd.style.display = 'block';
    }
    var p=st.p,srcs=st.s==='all'?S.map(function(_,i){return i;}):[st.s],byf={};
    function emptyRow(){return S.map(function(){return Y.map(function(){return 0;});});}
    CE.forEach(function(c){if(c[1]===p&&srcOk(c)){var k=c[0];if(!byf[k])byf[k]=emptyRow();byf[k][c[2]]=Y.map(function(_, y){return tier(c,y);});}});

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
    
    if(!ks.length){document.getElementById('mps').textContent='Sin firmas rankeadas en esta practica con el filtro actual.';host.innerHTML='';return;}
    var currIdx = Y.length - 1;
    function bestAt(k){var vals=srcs.map(function(s){return (byf[k][s]||Y.map(function(){return 0;}))[currIdx];}).filter(function(v){return v>0;});return vals.length?Math.min.apply(null,vals):99;}
    ks.sort(function(a,b){var d=bestAt(a)-bestAt(b);return d||F[a].localeCompare(F[b]);});
    var CAP=40,shown=ks.slice(0,CAP);
    var top='<th class="pa" style="text-align:left;width:150px">Firma</th>'+srcs.map(function(s,i){return '<th colspan="'+Y.length+'" '+(i>0?'class="lx-sep" ':'')+'style="color:'+SC[s]+'">'+S[s]+'</th>';}).join('');
    var sub='<th></th>'+srcs.map(function(s,i){return yh(i>0);}).join('');
    var head='<table class="lx-t"><thead><tr>'+top+'</tr><tr>'+sub+'</tr></thead><tbody>';
    var body=shown.map(function(k){
      var cells=srcs.map(function(s,i){var arr=byf[k][s]||Y.map(function(){return 0;});return arr.map(function(t,j){return '<td'+(j===0&&i>0?' class="lx-sep"':'')+'>'+tbadge(t)+'</td>';}).join('');}).join('');
      return '<tr><td class="pa" title="'+F[k]+'">'+F[k]+'</td>'+cells+'</tr>';
    }).join('');
    host.innerHTML=head+body+'</tbody></table>';
    document.getElementById('mps').innerHTML='Firmas rankeadas en <b style="font-weight:500;color:var(--text-primary)">'+P[p]+'</b>'+(st.s==='all'?'':' · '+S[st.s])+' · ordenadas por posicion '+Y[currIdx]+(ks.length>CAP?' · mostrando '+CAP+' de '+ks.length:'');}

  function movers(){function cnt(yy){var o={};CE.forEach(function(c){if(srcOk(c)&&pOk(c)&&tier(c,yy))o[c[0]]=(o[c[0]]||0)+1;});return o;}
    var prevIdx = Math.max(0, Y.length - 2);
    var currIdx = Y.length - 1;
    document.getElementById('mov-title').innerHTML = 'Movimientos ' + Y[prevIdx] + ' &rarr; ' + Y[currIdx];
    var a=cnt(prevIdx),b=cnt(currIdx),ks={};Object.keys(a).forEach(function(k){ks[k]=1;});Object.keys(b).forEach(function(k){ks[k]=1;});
    var d=Object.keys(ks).map(function(k){return [+k,(b[k]||0)-(a[k]||0)];}).filter(function(x){return x[1]!==0;});
    var up=d.filter(function(x){return x[1]>0;}).sort(function(x,y){return y[1]-x[1];}).slice(0,8);
    var dn=d.filter(function(x){return x[1]<0;}).sort(function(x,y){return x[1]-y[1];}).slice(0,8);
    function h(l,p){return l.length?l.map(function(x){return '<div class="r"><span>'+F[x[0]]+'</span><span style="color:'+(p?'var(--text-success)':'var(--text-danger)')+';font-weight:500">'+(x[1]>0?'+':'')+x[1]+'</span></div>';}).join(''):'<div class="lx-note">Sin cambios</div>';}
    document.getElementById('mu').innerHTML=h(up,1);document.getElementById('md').innerHTML=h(dn,0);}

  function table(){var rs=[];CE.forEach(function(c){if(srcOk(c)&&pOk(c))yrs().forEach(function(y){var v=tier(c,y);if(v)rs.push([Y[y],c[2],c[0],c[1],v]);});});
    rs.sort(function(a,b){return a[4]-b[4]||F[a[2]].localeCompare(F[b[2]]);});
    document.getElementById('dts').textContent=f2(rs.length)+' registros con el filtro actual';
    document.getElementById('dtb').innerHTML=rs.slice(0,60).map(function(r){return '<tr><td>'+r[0]+'</td><td>'+S[r[1]]+'</td><td class="pa" style="text-align:left" title="'+F[r[2]]+'">'+F[r[2]]+'</td><td class="pa" style="text-align:left" title="'+P[r[3]]+'">'+P[r[3]]+'</td><td>'+tbadge(r[4])+'</td></tr>';}).join('');
    document.getElementById('dtn').textContent=rs.length>60?('Mostrando 60 de '+f2(rs.length)+'. Afina los filtros o usa una practice area.'):'';}

  function render(){kpis();movers();table();matp();
    var yrOpts = Y.map(function(yr, idx){
      return { l: String(yr), v: idx };
    }).concat([{ l: 'Todos', v: 'all' }]);
    seg('sy', yrOpts, st.y, function(v){ st.y = v; render(); });
    seg('ss', [{l:'Todas',v:'all'}].concat(S.map(function(name,i){return {l:name,v:i};})),st.s,function(v){st.s=v;render();});}
  function renderFirm(){evo();heat();}

  var sp=document.getElementById('sp');sp.innerHTML='<option value="all">Todas</option>'+P.map(function(p,i){return '<option value="'+i+'">'+p+'</option>';}).join('');
  sp.onchange=function(){st.p=this.value==='all'?'all':+this.value;render();};

  var sf=document.getElementById('sf');sf.innerHTML=F.map(function(f,i){return '<option value="'+i+'">'+f+'</option>';}).join('');
  sf.onchange=function(){st.f=+this.value;renderFirm();};
  (function(){var c={};CE.forEach(function(x){Y.forEach(function(_, y){if(tier(x,y))c[x[0]]=(c[x[0]]||0)+1;});});st.f=+Object.keys(c).sort(function(a,b){return c[b]-c[a];})[0];sf.value=st.f;})();
  
  // LOGICA DEL DROPDOWN MULTI-SELECT DE COMPARACION DE FIRMAS
  var selectedFirms = new Set();
  function updateDropdownLabel() {
    var btnSpan = document.querySelector('#lx-dd-btn-firms span');
    if (selectedFirms.size === 0) {
      btnSpan.textContent = 'Comparar: Todas';
    } else if (selectedFirms.size === 1) {
      var firstIdx = Array.from(selectedFirms)[0];
      btnSpan.textContent = 'Comparar: ' + F[firstIdx];
    } else {
      btnSpan.textContent = 'Comparar: ' + selectedFirms.size + ' firmas';
    }
  }
  function rebuildFirmsList() {
    var list = document.getElementById('lx-dd-list-firms');
    if (!list) return;
    list.innerHTML = '';
    F.forEach(function(firmName, idx) {
      var label = document.createElement('label');
      label.className = 'lx-dd-item';
      var chk = document.createElement('input');
      chk.type = 'checkbox';
      chk.checked = selectedFirms.has(idx);
      chk.onchange = function() {
        if (this.checked) {
          selectedFirms.add(idx);
        } else {
          selectedFirms.delete(idx);
        }
        updateDropdownLabel();
        matp();
      };
      var span = document.createElement('span');
      span.textContent = firmName;
      span.title = firmName;
      label.appendChild(chk);
      label.appendChild(span);
      list.appendChild(label);
    });
    updateDropdownLabel();
  }
  
  var ddBtn = document.getElementById('lx-dd-btn-firms');
  if (ddBtn) {
    ddBtn.onclick = function(e) {
      e.stopPropagation();
      document.getElementById('lx-dd-firms').classList.toggle('open');
    };
  }
  var ddSearch = document.getElementById('lx-dd-search-firms');
  if (ddSearch) {
    ddSearch.oninput = function() {
      var query = this.value.toLowerCase().trim();
      var items = document.querySelectorAll('#lx-dd-list-firms .lx-dd-item');
      items.forEach(function(item) {
        var text = item.textContent.toLowerCase();
        if (text.indexOf(query) !== -1) {
          item.style.display = 'flex';
        } else {
          item.style.display = 'none';
        }
      });
    };
  }
  var ddAll = document.getElementById('lx-dd-all-firms');
  if (ddAll) {
    ddAll.onclick = function() {
      var chks = document.querySelectorAll('#lx-dd-list-firms input');
      chks.forEach(function(c, idx) {
        c.checked = true;
        selectedFirms.add(idx);
      });
      updateDropdownLabel();
      matp();
    };
  }
  var ddNone = document.getElementById('lx-dd-none-firms');
  if (ddNone) {
    ddNone.onclick = function() {
      var chks = document.querySelectorAll('#lx-dd-list-firms input');
      chks.forEach(function(c) {
        c.checked = false;
      });
      selectedFirms.clear();
      updateDropdownLabel();
      matp();
    };
  }
  if (!window.__lxDocClick) {
    window.__lxDocClick = true;
    document.addEventListener('click', function(e) {
      var dd = document.getElementById('lx-dd-firms');
      if (dd && !dd.contains(e.target)) {
        dd.classList.remove('open');
      }
    });
  }
  
  rebuildFirmsList();
  render();renderFirm();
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
body{background:var(--surface-0);margin:0;padding:24px 20px 60px}
.page{max-width:900px;margin:0 auto}
h1{font-size:22px;font-weight:500;color:var(--text-primary);margin:0 0 4px}
.tag{color:var(--text-secondary);font-size:13px;margin:0 0 8px}
select{height:36px;border:.5px solid var(--border-strong);border-radius:var(--radius);background:var(--surface-2);color:var(--text-primary);padding:0 8px;font-size:13px}'''

STANDALONE = ('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
  '<meta name="viewport" content="width=device-width,initial-scale=1">'
  '<title>Rankings legales Peru — Legal 500, Chambers, Leaders League, ITR World Tax &amp; Latin Lawyer 250</title>'
  '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/tabler-icons/3.5.0/tabler-icons.min.css">'
  '<style>' + VARS + '</style></head><body><div class="page">'
  '<h1>Rankings legales · Peru</h1>'
  '<p class="tag" id="lx-tag-title">Legal 500, Chambers, Leaders League, ITR World Tax y Latin Lawyer 250</p>'
  + CORE_RENDERED + '</div>'
  '<script>if(matchMedia("(prefers-color-scheme: dark)").matches)document.documentElement.setAttribute("data-mode","dark");</script>'
  '</body></html>')

open('index.html', 'w', encoding='utf-8').write(STANDALONE)
print('Dashboard HTML (index.html) y widget generados dinámicamente con éxito conectando con Consolidado.')

