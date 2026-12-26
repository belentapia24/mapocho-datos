"""Lee el Excel diario de ODEPA y arma el archivo del día, igual a los de datos/odepa/."""
import sys, json, datetime, openpyxl
MERCADOS=[('Lo Valledor','Lo Valledor (Santiago)'),('Vega Central','Vega Central (Santiago)'),('Talca','Talca'),('La Calera','La Calera'),
 ('La Palmera','La Serena'),('Limarí','Ovalle / Limarí'),('Concepción','Concepción'),('Puerto Montt','Puerto Montt'),('Lagunitas','Puerto Montt'),
 ('Temuco','Temuco'),('Solcoagro','Ovalle / Limarí'),('Chillán','Chillán'),('Arica','Arica')]
IGNORAR=['venta directa','vta.dir']
# nombres como los usa el sitio en la vista por región
PRODUCTO={'Arándano (blue)':'Arándano','Sandia':'Sandía','Pepino ensalada':'Pepino'}

def leer(ruta):
    local={m:m for _,m in MERCADOS}
    local.update({'Lo Valledor (Santiago)':'Lo Valledor','Vega Central (Santiago)':'Vega Central'})
    merc={m:{} for _,m in MERCADOS}; nuevos=set(); fechas={}; filas=0
    for ws in openpyxl.load_workbook(ruta,read_only=True,data_only=True).worksheets:
        mk=None; col=None; f=None
        for row in ws.iter_rows(values_only=True):
            t=['' if c is None else str(c).strip() for c in row]
            if 'Día:' in t:
                v=row[t.index('Día:')+1]
                if isinstance(v,datetime.datetime): f=v.date().isoformat()
            m=next((x for x in t if x.startswith('Mercado:')),None)
            if m:
                crudo=m[8:].strip(); col=None
                if any(i in crudo.lower() for i in IGNORAR): mk=None; continue
                mk=next((s for k,s in MERCADOS if k in crudo),None)
                if not mk: nuevos.add(crudo)
                elif f: fechas[mk]=f
                continue
            if 'Producto' in t and 'Origen' in t: col=(t.index('Producto'),t.index('Origen')); continue
            if mk and col and t[col[0]] and t[col[1]]:
                merc[mk].setdefault(t[col[0]],{})[t[col[1]]]=[local[mk]]; filas+=1
    if not fechas: raise SystemExit('No se encontró la fecha del boletín')
    fecha=max(fechas.values()); atrasados={m:f for m,f in fechas.items() if f!=fecha}
    por_region={'M':{},'V':{}}
    for r,ms in (('M',['Lo Valledor (Santiago)','Vega Central (Santiago)']),('V',['La Calera'])):
        for m in ms:
            for p,origenes in merc[m].items():
                for o in origenes:
                    l=por_region[r].setdefault(PRODUCTO.get(p,p),{}).setdefault(o.replace('Elquí','Elqui'),[])
                    if local[m] not in l: l.append(local[m])
    dia={'fecha':fecha,'fuente':'ODEPA, boletín diario de precios y volúmenes','por_region':por_region,'por_mercado':merc}
    if atrasados: dia['mercados_con_fecha_anterior']=atrasados
    return dia, sorted(nuevos), filas
