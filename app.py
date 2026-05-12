<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Calculadora de Materiales — Promob</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --wood:    #8B6914;
    --wood-lt: #C4952A;
    --cream:   #FAF7F2;
    --dark:    #1C1810;
    --mid:     #4A3F2F;
    --border:  #E2D9CC;
    --green:   #2D6A4F;
    --green-lt:#E8F5EE;
    --orange:  #C1440E;
    --orange-lt:#FDF0EB;
    --shadow:  0 2px 20px rgba(28,24,16,0.08);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'DM Sans', sans-serif; background: var(--cream); color: var(--dark); min-height: 100vh; }

  /* ── HEADER ── */
  header {
    background: var(--dark);
    padding: 20px 40px;
    display: flex;
    align-items: center;
    gap: 16px;
    border-bottom: 3px solid var(--wood);
  }
  .logo-icon { font-size: 28px; }
  .logo-text { font-family: 'DM Serif Display', serif; color: #fff; font-size: 20px; letter-spacing: .5px; }
  .logo-sub  { color: var(--wood-lt); font-size: 12px; font-weight: 300; margin-top: 2px; letter-spacing: 1px; text-transform: uppercase; }

  /* ── MAIN ── */
  main { max-width: 900px; margin: 0 auto; padding: 40px 24px; }

  /* ── UPLOAD ZONE ── */
  .upload-section { text-align: center; margin-bottom: 40px; }
  .upload-title { font-family: 'DM Serif Display', serif; font-size: 28px; color: var(--dark); margin-bottom: 8px; }
  .upload-sub   { color: var(--mid); font-size: 14px; margin-bottom: 28px; }

  .drop-zone {
    border: 2.5px dashed var(--wood-lt);
    border-radius: 16px;
    padding: 52px 32px;
    background: #fff;
    cursor: pointer;
    transition: all .25s;
    position: relative;
  }
  .drop-zone:hover, .drop-zone.drag { border-color: var(--wood); background: #FDF9F3; }
  .drop-zone input[type=file] { position: absolute; inset: 0; opacity: 0; cursor: pointer; width: 100%; height: 100%; }
  .drop-icon { font-size: 48px; margin-bottom: 12px; }
  .drop-text { font-size: 16px; color: var(--mid); font-weight: 500; }
  .drop-hint { font-size: 12px; color: #aaa; margin-top: 6px; }
  .file-name  { font-size: 14px; color: var(--wood); font-weight: 600; margin-top: 10px; display: none; }

  .btn-procesar {
    display: inline-flex; align-items: center; gap: 10px;
    background: var(--wood); color: #fff;
    border: none; border-radius: 10px;
    padding: 14px 32px; font-size: 15px; font-weight: 600;
    cursor: pointer; margin-top: 20px;
    transition: background .2s, transform .15s;
    font-family: 'DM Sans', sans-serif;
  }
  .btn-procesar:hover { background: var(--dark); transform: translateY(-1px); }
  .btn-procesar:disabled { background: #ccc; cursor: not-allowed; transform: none; }

  /* ── LOADER ── */
  .loader { display: none; text-align: center; padding: 32px; }
  .spinner {
    width: 40px; height: 40px; border: 3px solid var(--border);
    border-top-color: var(--wood); border-radius: 50%;
    animation: spin 1s linear infinite; margin: 0 auto 12px;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  /* ── RESULTADOS ── */
  #resultados { display: none; }

  .section-title {
    font-family: 'DM Serif Display', serif;
    font-size: 22px; color: var(--dark);
    margin: 32px 0 16px;
    padding-bottom: 8px;
    border-bottom: 2px solid var(--border);
  }

  /* Tarjetas resumen */
  .resumen-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 8px; }
  .card-material {
    background: #fff; border-radius: 12px; padding: 20px;
    box-shadow: var(--shadow); border-left: 4px solid var(--wood);
  }
  .card-mat-name { font-weight: 600; font-size: 15px; margin-bottom: 12px; color: var(--dark); }
  .card-mat-grosor { font-size: 11px; color: #aaa; text-transform: uppercase; letter-spacing: .5px; margin-bottom: 12px; }
  .card-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; font-size: 13px; color: var(--mid); }
  .card-val { font-weight: 700; font-size: 15px; color: var(--dark); }
  .badge-tableros { background: var(--green-lt); color: var(--green); border-radius: 20px; padding: 3px 12px; font-weight: 700; font-size: 14px; }
  .badge-chapa    { background: var(--orange-lt); color: var(--orange); border-radius: 20px; padding: 3px 12px; font-weight: 700; font-size: 14px; }

  /* Despiece */
  .despiece-wrap { display: flex; flex-wrap: wrap; gap: 20px; margin-top: 8px; }
  .tablero-card {
    background: #fff; border-radius: 12px; padding: 16px;
    box-shadow: var(--shadow);
  }
  .tablero-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
  .tablero-label { font-size: 13px; font-weight: 600; color: var(--mid); }
  .aprov-badge { background: var(--green); color: #fff; border-radius: 20px; padding: 2px 10px; font-size: 11px; font-weight: 600; }
  canvas { display: block; border: 1.5px solid var(--border); border-radius: 6px; }

  .leyenda { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
  .leg-item { display: flex; align-items: center; gap: 5px; font-size: 11px; color: var(--mid); }
  .leg-box  { width: 12px; height: 12px; border-radius: 3px; flex-shrink: 0; }

  /* Botón Excel */
  .btn-excel {
    display: inline-flex; align-items: center; gap: 10px;
    background: var(--green); color: #fff;
    border: none; border-radius: 10px;
    padding: 13px 28px; font-size: 14px; font-weight: 600;
    cursor: pointer; margin-top: 28px;
    transition: background .2s;
    font-family: 'DM Sans', sans-serif;
  }
  .btn-excel:hover { background: #1f4f3a; }

  .tooltip-global {
    position: fixed; background: rgba(28,24,16,.9); color: #fff;
    border-radius: 8px; padding: 7px 12px; font-size: 11px;
    pointer-events: none; display: none; z-index: 9999;
    line-height: 1.7; white-space: nowrap;
    font-family: 'DM Sans', sans-serif;
  }

  .stats-bar {
    display: flex; gap: 24px; flex-wrap: wrap;
    background: var(--dark); color: #fff;
    border-radius: 12px; padding: 16px 24px; margin-bottom: 24px;
    font-size: 13px;
  }
  .stat { display: flex; flex-direction: column; gap: 2px; }
  .stat-label { color: var(--wood-lt); font-size: 11px; text-transform: uppercase; letter-spacing: .5px; }
  .stat-val   { font-weight: 700; font-size: 18px; }

  @media (max-width: 600px) {
    header { padding: 16px 20px; }
    main   { padding: 24px 16px; }
    .upload-title { font-size: 22px; }
  }
</style>
</head>
<body>

<header>
  <div class="logo-icon">🪵</div>
  <div>
    <div class="logo-text">Calculadora de Materiales</div>
    <div class="logo-sub">Procesador de listados Promob</div>
  </div>
</header>

<main>
  <div class="upload-section">
    <h1 class="upload-title">Sube tu listado de Promob</h1>
    <p class="upload-sub">Obtén tableros, chapacanto y despiece visual en segundos</p>

    <div class="drop-zone" id="dropZone">
      <input type="file" id="fileInput" accept=".pdf">
      <div class="drop-icon">📄</div>
      <div class="drop-text">Arrastra tu PDF aquí o haz clic para seleccionar</div>
      <div class="drop-hint">Solo archivos PDF exportados desde Promob</div>
      <div class="file-name" id="fileName"></div>
    </div>

    <button class="btn-procesar" id="btnProcesar" disabled onclick="procesar()">
      ⚙️ Calcular materiales
    </button>
  </div>

  <div class="loader" id="loader">
    <div class="spinner"></div>
    <p style="color:var(--mid);font-size:14px">Procesando PDF y calculando materiales...</p>
  </div>

  <div id="resultados">
    <div class="stats-bar" id="statsBar"></div>
    <div class="section-title">📦 Resumen por material</div>
    <div class="resumen-grid" id="resumenGrid"></div>
    <div class="section-title">📐 Despiece de tableros</div>
    <div id="despieceWrap"></div>
    <div>
      <button class="btn-excel" onclick="descargarExcel()">
        📥 Descargar Excel completo
      </button>
    </div>
  </div>
</main>

<div class="tooltip-global" id="tip"></div>

<script>
const palette = ['#2E86C1','#1E8449','#D35400','#7D3C98','#CB4335',
                 '#117A65','#B7950B','#1A5276','#922B21','#0E6655','#6C3483','#A04000'];
let colorMap = {};
let currentFile = null;

// ── Upload ──
const dropZone  = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const fileName  = document.getElementById('fileName');
const btnProc   = document.getElementById('btnProcesar');

fileInput.addEventListener('change', e => {
  if (e.target.files[0]) setFile(e.target.files[0]);
});
dropZone.addEventListener('dragover',  e => { e.preventDefault(); dropZone.classList.add('drag'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag'));
dropZone.addEventListener('drop', e => {
  e.preventDefault(); dropZone.classList.remove('drag');
  if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]);
});

function setFile(file) {
  currentFile = file;
  fileName.textContent = '📎 ' + file.name;
  fileName.style.display = 'block';
  btnProc.disabled = false;
}

// ── Procesar ──
async function procesar() {
  if (!currentFile) return;
  document.getElementById('loader').style.display = 'block';
  document.getElementById('resultados').style.display = 'none';
  btnProc.disabled = true;

  const fd = new FormData();
  fd.append('pdf', currentFile);

  try {
    const res  = await fetch('/procesar', { method: 'POST', body: fd });
    const data = await res.json();
    if (!data.ok) { alert('Error: ' + data.error); return; }
    mostrarResultados(data);
  } catch(e) {
    alert('Error al procesar el PDF. Intenta de nuevo.');
  } finally {
    document.getElementById('loader').style.display = 'none';
    btnProc.disabled = false;
  }
}

function mostrarResultados(data) {
  // Stats bar
  const totalTableros = data.resumen.reduce((s,r) => s+r.tableros, 0);
  const totalChapa    = data.resumen.reduce((s,r) => s+r.chapa_m, 0).toFixed(2);
  const totalArea     = data.resumen.reduce((s,r) => s+r.area, 0).toFixed(4);
  document.getElementById('statsBar').innerHTML = `
    <div class="stat"><span class="stat-label">Piezas extraídas</span><span class="stat-val">${data.total_piezas}</span></div>
    <div class="stat"><span class="stat-label">Materiales</span><span class="stat-val">${data.resumen.length}</span></div>
    <div class="stat"><span class="stat-label">Tableros totales</span><span class="stat-val">${totalTableros}</span></div>
    <div class="stat"><span class="stat-label">Área total</span><span class="stat-val">${totalArea} m²</span></div>
    <div class="stat"><span class="stat-label">Chapacanto total</span><span class="stat-val">${totalChapa} m</span></div>
  `;

  // Resumen por material
  const grid = document.getElementById('resumenGrid');
  grid.innerHTML = '';
  data.resumen.forEach(r => {
    grid.innerHTML += `
      <div class="card-material">
        <div class="card-mat-grosor">${r.grosor}mm · Chapa ${r.chapa_mm}mm</div>
        <div class="card-mat-name">${r.material}</div>
        <div class="card-row"><span>Piezas físicas</span><span class="card-val">${r.piezas}</span></div>
        <div class="card-row"><span>Área neta</span><span class="card-val">${r.area} m²</span></div>
        <div class="card-row"><span>Tableros</span><span class="badge-tableros">${r.tableros} tablero${r.tableros>1?'s':''}</span></div>
        <div class="card-row"><span>Chapacanto</span><span class="badge-chapa">${r.chapa_m} m</span></div>
      </div>`;
  });

  // Despiece
  const wrap = document.getElementById('despieceWrap');
  wrap.innerHTML = '';
  colorMap = {};
  const allDescs = [...new Set(data.despiece.flatMap(d => d.tableros.flatMap(t => t.piezas.map(p => p.desc))))];
  allDescs.forEach((d,i) => { colorMap[d] = palette[i % palette.length]; });

  data.despiece.forEach(grupo => {
    const secDiv = document.createElement('div');
    secDiv.innerHTML = `<p style="font-size:13px;font-weight:600;color:var(--mid);margin-bottom:12px">${grupo.material} — ${grupo.grosor}mm</p>`;
    const rowDiv = document.createElement('div');
    rowDiv.className = 'despiece-wrap';

    grupo.tableros.forEach(t => {
      const TW=1220, TH=2440, SCALE=240/TW;
      const cw=240, ch=Math.round(TH*SCALE);
      const cid = `cvs_${grupo.material.replace(/\s/g,'')}_${t.idx}`;
      const card = document.createElement('div');
      card.className = 'tablero-card';
      card.innerHTML = `
        <div class="tablero-header">
          <span class="tablero-label">Tablero ${t.idx} · ${t.piezas.length} piezas</span>
          <span class="aprov-badge">${t.aprov}%</span>
        </div>
        <canvas id="${cid}" width="${cw}" height="${ch}"></canvas>
        <p style="font-size:9px;color:#bbb;margin-top:5px">Pasa el cursor para ver detalles</p>`;
      rowDiv.appendChild(card);

      setTimeout(() => {
        const cvs = document.getElementById(cid);
        if (!cvs) return;
        const ctx = cvs.getContext('2d');
        function hr(h,a){const r=parseInt(h.slice(1,3),16),g=parseInt(h.slice(3,5),16),b=parseInt(h.slice(5,7),16);return `rgba(${r},${g},${b},${a})`}
        ctx.fillStyle='#b8ccb8'; ctx.fillRect(0,0,cw,ch);
        ctx.strokeStyle='rgba(150,170,150,0.3)'; ctx.lineWidth=0.5;
        for(let x=0;x<=TW;x+=100){ctx.beginPath();ctx.moveTo(x*SCALE,0);ctx.lineTo(x*SCALE,ch);ctx.stroke();}
        for(let y=0;y<=TH;y+=100){ctx.beginPath();ctx.moveTo(0,y*SCALE);ctx.lineTo(cw,y*SCALE);ctx.stroke();}
        t.piezas.forEach(p=>{
          const x=p.x*SCALE,y=p.y*SCALE,w=p.w*SCALE,h=p.h*SCALE;
          const c=colorMap[p.desc]||'#888';
          ctx.shadowColor='rgba(0,0,0,0.15)';ctx.shadowBlur=3;
          ctx.fillStyle=hr(c,0.85);ctx.fillRect(x+1,y+1,w-2,h-2);
          ctx.shadowColor='transparent';ctx.shadowBlur=0;
          ctx.strokeStyle=c;ctx.lineWidth=1.2;ctx.strokeRect(x+1,y+1,w-2,h-2);
          const md=Math.min(w,h);
          if(md>14){const fs=Math.max(5,Math.min(9,md*0.2));
            ctx.font=`bold ${fs}px DM Sans,Arial`;ctx.fillStyle='#fff';
            ctx.textAlign='center';ctx.textBaseline='middle';
            const lb=p.desc.length>14?p.desc.slice(0,12)+'…':p.desc;
            ctx.fillText(lb,x+w/2,y+h/2);}
        });
        ctx.strokeStyle='#555';ctx.lineWidth=2;ctx.strokeRect(0,0,cw,ch);

        // Tooltip
        const tip = document.getElementById('tip');
        cvs.addEventListener('mousemove', e=>{
          const r=cvs.getBoundingClientRect(),mx=(e.clientX-r.left)/SCALE,my=(e.clientY-r.top)/SCALE;
          const found=[...t.piezas].reverse().find(p=>mx>=p.x&&mx<=p.x+p.w&&my>=p.y&&my<=p.y+p.h);
          if(found){
            tip.style.display='block';tip.style.left=(e.clientX+14)+'px';tip.style.top=(e.clientY-10)+'px';
            tip.innerHTML=`<strong>${found.desc}</strong>${found.rot?' <span style="color:#ffa">[Rotada]</span>':''}<br>${found.w} × ${found.h} mm &nbsp;·&nbsp; área: ${((found.w*found.h)/1e6).toFixed(4)} m²`;
          }else{tip.style.display='none';}
        });
        cvs.addEventListener('mouseleave',()=>{tip.style.display='none';});
      }, 50);
    });

    secDiv.appendChild(rowDiv);
    wrap.appendChild(secDiv);
  });

  // Leyenda
  const leyDiv = document.createElement('div');
  leyDiv.className = 'leyenda';
  leyDiv.style.marginTop = '16px';
  allDescs.forEach(d=>{
    leyDiv.innerHTML+=`<div class="leg-item"><div class="leg-box" style="background:${colorMap[d]}"></div>${d}</div>`;
  });
  leyDiv.innerHTML+=`<div class="leg-item"><div class="leg-box" style="background:#b8ccb8;border:1px solid #aaa"></div>Desperdicio</div>`;
  wrap.appendChild(leyDiv);

  document.getElementById('resultados').style.display = 'block';
  document.getElementById('resultados').scrollIntoView({behavior:'smooth'});
}

// ── Descargar Excel ──
async function descargarExcel() {
  if (!currentFile) return;
  const fd = new FormData();
  fd.append('pdf', currentFile);
  const res = await fetch('/descargar', { method: 'POST', body: fd });
  const blob = await res.blob();
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href = url; a.download = currentFile.name.replace('.pdf','_Materiales.xlsx');
  a.click(); URL.revokeObjectURL(url);
}
</script>
</body>
</html>
