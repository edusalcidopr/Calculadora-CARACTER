import os, re, math, json, io, tempfile
from collections import defaultdict
from flask import Flask, request, render_template, jsonify, send_file
import pdfplumber
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20MB max

TABLERO_W   = 1220
TABLERO_H   = 2440
FACTOR_DESP = 1.10

def chapacanto_mm(grosor):
    if grosor <= 12:   return 16
    elif grosor <= 16: return 19
    else:              return 22

def extraer_piezas(pdf_path):
    piezas = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            for table in (page.extract_tables() or []):
                for row in table:
                    if not row or len(row) < 7: continue
                    rep     = str(row[1] or '').strip()
                    cant    = str(row[2] or '').strip()
                    acabado = str(row[4] or '').strip()
                    desc    = str(row[5] or '').strip().replace('\n', ' ')
                    dims    = str(row[6] or '').strip()
                    if 'M2' not in cant.upper(): continue
                    cant_num = re.findall(r'[\d.]+', cant)
                    if not cant_num: continue
                    cant_val = float(cant_num[0])
                    rep_num  = re.findall(r'\d+', rep)
                    rep_val  = int(rep_num[0]) if rep_num else 1
                    dim_nums = re.findall(r'\d+', dims)
                    if len(dim_nums) < 3: continue
                    d = [int(x) for x in dim_nums[:3]]
                    grosor = d[1]; largo = d[0]; ancho = d[2]
                    mat = acabado if acabado and acabado != '-' else 'Sin especificar'
                    piezas.append({
                        'rep': rep_val, 'cant': cant_val,
                        'material': mat, 'desc': desc,
                        'largo': largo, 'grosor': grosor, 'ancho': ancho,
                        'area_total':  round(cant_val * rep_val, 4),
                        'perim_total': round(2 * (largo + ancho) / 1000 * rep_val, 3),
                    })
    return piezas

def bin_packing(piezas_raw):
    exp = []
    for p in piezas_raw:
        for _ in range(p['rep']):
            exp.append({'desc': p['desc'], 'w': p['largo'], 'h': p['ancho']})
    exp.sort(key=lambda x: x['w']*x['h'], reverse=True)

    class T:
        def __init__(self, idx):
            self.idx = idx
            self.espacios = [{'x':0,'y':0,'w':TABLERO_W,'h':TABLERO_H}]
            self.piezas = []
            self.area_usada = 0
        def colocar(self, p):
            for w,h,rot in [(p['w'],p['h'],False),(p['h'],p['w'],True)]:
                if w>TABLERO_W or h>TABLERO_H: continue
                for i,esp in enumerate(self.espacios):
                    if w<=esp['w'] and h<=esp['h']:
                        self.piezas.append({'desc':p['desc'],'x':esp['x'],'y':esp['y'],'w':w,'h':h,'rot':rot})
                        self.area_usada += w*h
                        nuevos=[]
                        if esp['w']-w>0: nuevos.append({'x':esp['x']+w,'y':esp['y'],'w':esp['w']-w,'h':h})
                        if esp['h']-h>0: nuevos.append({'x':esp['x'],'y':esp['y']+h,'w':esp['w'],'h':esp['h']-h})
                        self.espacios.pop(i); self.espacios.extend(nuevos)
                        self.espacios.sort(key=lambda e: e['w']*e['h'], reverse=True)
                        return True
            return False

    tableros = []
    for p in exp:
        ok=False
        for t in tableros:
            if t.colocar(p): ok=True; break
        if not ok:
            nt=T(len(tableros)+1); nt.colocar(p); tableros.append(nt)
    area_t = TABLERO_W*TABLERO_H
    for t in tableros: t.aprov=round(t.area_usada/area_t*100,1)
    return tableros

def generar_excel(piezas):
    NEGRO='FF1A1A1A'; GRIS_OSC='FF2D2D2D'; GRIS_MED='FF888888'; BLANCO='FFFFFFFF'
    AZUL='FFD6E4F0'; VERDE_C='FFE2EFDA'; VERDE='FF217346'
    NAR_C='FFFDE9D9'; NAR='FFD46A1A'; GRIS_F='FFF5F5F5'
    thin=Side(style='thin',color='FFD0D0D0')
    bt=Border(left=thin,right=thin,top=thin,bottom=thin)
    def cel(ws,cell,val=None,fg=NEGRO,bg=None,bold=False,center=True,fmt=None,italic=False,sz=10):
        c=ws[cell]
        if val is not None: c.value=val
        c.font=Font(name='Arial',size=sz,bold=bold,color=fg,italic=italic)
        if bg: c.fill=PatternFill('solid',start_color=bg)
        c.alignment=Alignment(horizontal='center' if center else 'left',vertical='center',wrap_text=True)
        if fmt: c.number_format=fmt
        c.border=bt
    def hdr(ws,cell,txt,bg=NEGRO,fg=BLANCO,sz=10,bold=True,center=True):
        cel(ws,cell,txt,fg=fg,bg=bg,bold=bold,center=center,sz=sz)
    wb=Workbook()
    ws1=wb.active; ws1.title='Listado de Piezas'
    for col,w in zip(['A','B','C','D','E','F','G','H','I','J'],[6,6,10,30,16,10,10,10,14,14]):
        ws1.column_dimensions[col].width=w
    ws1.merge_cells('A1:J1'); hdr(ws1,'A1','LISTADO DE PIEZAS - PROMOB',NEGRO,BLANCO,12)
    hdrs1=['Rep','Cant M2','Descripcion','Material','Largo mm','Grosor mm','Ancho mm','Area unit m2','Area total m2','Perim total m']
    for i,h in enumerate(hdrs1): hdr(ws1,f'{get_column_letter(i+1)}3',h,GRIS_OSC,BLANCO,8)
    for i,p in enumerate(piezas):
        r=4+i; bg=GRIS_F if i%2==0 else BLANCO
        vals=[p['rep'],p['cant'],p['desc'],p['material'],p['largo'],p['grosor'],p['ancho'],round(p['area_total']/p['rep'],4),round(p['area_total'],4),p['perim_total']]
        fmts=[None,'0.00',None,None,'#,##0','#,##0','#,##0','0.0000','0.0000','0.000']
        cens=[True,True,False,False,True,True,True,True,True,True]
        for j,(v,f,ce) in enumerate(zip(vals,fmts,cens)): cel(ws1,f'{get_column_letter(j+1)}{r}',v,bg=bg,fmt=f,center=ce)
    ws1.freeze_panes='A4'
    ws2=wb.create_sheet('Resumen por Material')
    for col,w in zip(['A','B','C','D','E','F','G','H'],[22,12,14,16,18,16,14,20]): ws2.column_dimensions[col].width=w
    ws2.merge_cells('A1:H1'); hdr(ws2,'A1','RESUMEN DE MATERIALES POR TIPO',NEGRO,BLANCO,12)
    ws2.merge_cells('A3:H3'); hdr(ws2,'A3','PARAMETROS',GRIS_OSC,BLANCO,10)
    for i,(lbl,val) in enumerate([('Ancho tablero mm',TABLERO_W),('Alto tablero mm',TABLERO_H),('Factor desperdicio',FACTOR_DESP)]):
        rr=4+i; cel(ws2,f'A{rr}',lbl,center=False); cel(ws2,f'B{rr}',val,fg='FF0000FF',bg=AZUL,bold=True,fmt='0.00')
        ws2.merge_cells(f'C{rr}:H{rr}'); cel(ws2,f'C{rr}','Editable',fg=GRIS_MED,italic=True,center=False)
    grupos=defaultdict(list)
    for p in piezas: grupos[(p['material'],p['grosor'])].append(p)
    ws2.merge_cells('A8:H8'); hdr(ws2,'A8','CUANTIFICACION POR MATERIAL',NEGRO,BLANCO,10)
    for i,h in enumerate(['Material','Grosor mm','Piezas','Area neta m2','Area tablero m2','Tableros','Chapa mm','Metro chapa']):
        hdr(ws2,f'{get_column_letter(i+1)}9',h,GRIS_OSC,BLANCO,8)
    r3=10
    for gi,((mat,grosor),items) in enumerate(sorted(grupos.items())):
        rr=r3+gi; bg=GRIS_F if gi%2==0 else BLANCO
        area_tot=round(sum(p['area_total'] for p in items),4)
        perim_tot=round(sum(p['perim_total'] for p in items),3)
        chapa=chapacanto_mm(grosor); n=sum(p['rep'] for p in items)
        area_tab=round((TABLERO_W*TABLERO_H)/1e6,4)
        tabs=math.ceil(area_tot*FACTOR_DESP/area_tab)
        for j,(v,f) in enumerate(zip([mat,grosor,n,area_tot,area_tab,tabs,chapa,perim_tot],
                                     [None,'#,##0','#,##0','0.0000','0.0000','#,##0','#,##0','0.00'])):
            bgg=VERDE_C if j==5 else (NAR_C if j in[6,7] else bg)
            cel(ws2,f'{get_column_letter(j+1)}{rr}',v,bg=bgg,fmt=f,bold=(j==5),center=(j!=0))
    r_tot=r3+len(grupos)
    ws2.merge_cells(f'A{r_tot}:B{r_tot}'); cel(ws2,f'A{r_tot}','TOTALES',fg=BLANCO,bg=GRIS_OSC,bold=True)
    cel(ws2,f'B{r_tot}',None,bg=GRIS_OSC)
    cel(ws2,f'C{r_tot}',f'=SUM(C{r3}:C{r_tot-1})',fg=BLANCO,bg=GRIS_OSC,bold=True,fmt='#,##0')
    cel(ws2,f'D{r_tot}',f'=SUM(D{r3}:D{r_tot-1})',fg=BLANCO,bg=GRIS_OSC,bold=True,fmt='0.0000')
    cel(ws2,f'E{r_tot}',None,bg=GRIS_OSC)
    cel(ws2,f'F{r_tot}',f'=SUM(F{r3}:F{r_tot-1})',fg=BLANCO,bg=VERDE,bold=True,fmt='#,##0')
    cel(ws2,f'G{r_tot}',None,bg=GRIS_OSC)
    cel(ws2,f'H{r_tot}',f'=SUM(H{r3}:H{r_tot-1})',fg=BLANCO,bg=NAR,bold=True,fmt='0.00')
    ws2.freeze_panes='A4'
    buf=io.BytesIO(); wb.save(buf); buf.seek(0)
    return buf

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/procesar', methods=['POST'])
def procesar():
    if 'pdf' not in request.files:
        return jsonify({'error': 'No se recibió ningún archivo'}), 400
    f = request.files['pdf']
    if not f.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'El archivo debe ser un PDF'}), 400
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        f.save(tmp.name)
        tmp_path = tmp.name
    try:
        piezas = extraer_piezas(tmp_path)
        if not piezas:
            return jsonify({'error': 'No se encontraron piezas M2 en el PDF'}), 400
        grupos = defaultdict(list)
        for p in piezas: grupos[(p['material'], p['grosor'])].append(p)
        resumen = []
        despiece = []
        for (mat, grosor), items in sorted(grupos.items()):
            area_tot  = round(sum(p['area_total']  for p in items), 4)
            perim_tot = round(sum(p['perim_total'] for p in items), 3)
            chapa     = chapacanto_mm(grosor)
            n         = sum(p['rep'] for p in items)
            area_tab  = round((TABLERO_W*TABLERO_H)/1e6, 4)
            tabs      = math.ceil(area_tot*FACTOR_DESP/area_tab)
            resumen.append({
                'material': mat, 'grosor': grosor, 'piezas': n,
                'area': area_tot, 'tableros': tabs,
                'chapa_mm': chapa, 'chapa_m': perim_tot
            })
            tbps = bin_packing(items)
            despiece.append({
                'material': mat, 'grosor': grosor,
                'tableros': [{'idx': t.idx, 'aprov': t.aprov, 'piezas': t.piezas} for t in tbps]
            })
        return jsonify({'ok': True, 'resumen': resumen, 'despiece': despiece, 'total_piezas': len(piezas)})
    finally:
        os.unlink(tmp_path)

@app.route('/descargar', methods=['POST'])
def descargar():
    if 'pdf' not in request.files:
        return jsonify({'error': 'No se recibió archivo'}), 400
    f = request.files['pdf']
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        f.save(tmp.name); tmp_path = tmp.name
    try:
        piezas = extraer_piezas(tmp_path)
        buf = generar_excel(piezas)
        nombre = f.filename.replace('.pdf','').replace('.PDF','')
        return send_file(buf, as_attachment=True,
                        download_name=f'{nombre}_Materiales.xlsx',
                        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    finally:
        os.unlink(tmp_path)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
