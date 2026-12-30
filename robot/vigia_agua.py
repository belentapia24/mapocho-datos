"""Mira las fuentes de agua y avisa qué cambió. No interpreta ni cambia datos del sitio."""
import json, re, html, os, urllib.request, datetime
def mirar(u):
    if 'sniaqa.mop.gob.cl' in u:  # la lista se arma en el navegador
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b=p.chromium.launch(); g=b.new_page(); g.goto(u,wait_until='networkidle',timeout=90000); t=g.content(); b.close()
    else:
        t=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'mapocho-datos (sitio ciudadano)'}),timeout=60).read().decode('utf-8','replace')
    docs=sorted(set(re.findall(r'(?:href|src)=["\']([^"\']+\.(?:pdf|xlsx?|csv))',t,re.I)))
    t=re.sub(r'(?is)<(script|style|noscript)\b.*?</\1>',' ',t)
    lineas=[' '.join(html.unescape(x).split()) for x in re.sub(r'<[^>]+>','\n',t).split('\n')]
    return {'lineas':sorted({x for x in lineas if len(x)>3}),'documentos':docs}
DGA='DGA · informes de laboratorio'
def bajar_informes(n_lineas,rep):
    """Guarda en informes/ el PDF de cada informe de la lista que aún no tengamos."""
    os.makedirs('informes',exist_ok=True); nuevos=[]
    for x in n_lineas:
        m=re.fullmatch(r'(\d{2,4})/(\d{2})',x)
        if not m: continue
        nombre=f'{m[1]}-{m[2]}'; ruta=f'informes/{nombre}.pdf'
        if os.path.exists(ruta): continue
        u=f'https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/api/informes/Informe%20de%20ensayo%20{nombre}.pdf'
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'mapocho-datos (sitio ciudadano)'}),timeout=60).read()
            if not d.startswith(b'%PDF'): raise ValueError('no es un PDF')
            open(ruta,'wb').write(d); nuevos.append(f'- {ruta} · original: {u}')
        except Exception as e:
            rep.append(f'- **Informe {nombre}:** no se pudo descargar ({e})')
    return nuevos
def main():
    antes=json.load(open('estado.json')) if os.path.exists('estado.json') else {}
    ahora,rep,cambios={}, ['# Fuentes de agua','Revisado (UTC): '+datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes')],[]
    for n,u in json.load(open('robot/fuentes-agua.json')).items():
        try: a=mirar(u)
        except Exception as e:
            rep.append(f'- **{n}:** no se pudo leer ({e})'); 
            if n in antes: ahora[n]=antes[n]
            continue
        ahora[n]=a; p=antes.get(n)
        rep.append(f'- **{n}:** leída ({len(a["lineas"])} líneas, {len(a["documentos"])} documentos) · {u}')
        if not p: continue
        nl=[x for x in a['lineas'] if x not in p['lineas']]; nd=[x for x in a['documentos'] if x not in p['documentos']]
        if nl or nd: cambios+=[f'\n## Cambió: {n}',u]+['- Documento nuevo: '+x for x in nd[:15]]+['- '+x[:250] for x in nl[:15]]
    nuevos=bajar_informes(ahora.get(DGA,{}).get('lineas',[]),rep)
    if nuevos: cambios+=['\n## Informes descargados']+nuevos
    json.dump(ahora,open('estado.json','w'),ensure_ascii=False,indent=1)
    open('resumen-agua.md','w').write('\n'.join(rep+(cambios or ['\nSin cambios.']))+'\n')
    print('\n'.join(rep+cambios))
main()
