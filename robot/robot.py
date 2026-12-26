"""Baja el último boletín de ODEPA. Si es un día nuevo, deja el archivo listo para aprobar. Nunca sobrescribe días."""
import re, json, os, urllib.request
from leer import leer
PAG='https://www.odepa.gob.cl/contenidos-rubro/boletines/boletin-diario-de-precios-y-volumenes-de-frutas-en-mercados-mayoristas'
def bajar(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'mapocho-datos (sitio ciudadano)'}),timeout=60).read()
def main(excel=None, url=''):
    if not excel:
        links=re.findall(r'https?://[^"\'<> ]+?Diario[^"\'<> ]*?\.xlsx',bajar(PAG).decode('utf-8','replace'))
        if not links: raise SystemExit('No encontré el Excel en la página de ODEPA')
        url=links[0]; excel='/tmp/boletin.xlsx'; open(excel,'wb').write(bajar(url))
    dia,nuevos,filas=leer(excel); f=dia['fecha']
    idx=json.load(open('datos/odepa/indice.json'))
    if f in idx: print(f'Sin novedades: el {f} ya está cargado ({filas} filas leídas).'); return False
    if filas<300: raise SystemExit(f'Solo {filas} filas: algo cambió en el Excel, no propongo nada')
    dia['enlace']=url
    json.dump(dia,open(f'datos/odepa/{f}.json','w'),ensure_ascii=False,indent=1)
    json.dump(sorted(idx+[f]),open('datos/odepa/indice.json','w'),ensure_ascii=False,indent=1)
    r=[f'# Propuesta: boletín del {f}','',f'Fuente: {url}',f'Filas leídas: {filas}','','| Mercado | Productos |','|---|---|']
    r+=[f'| {m} | {len(p)} |' for m,p in dia['por_mercado'].items()]
    for m,x in dia.get('mercados_con_fecha_anterior',{}).items(): r.append(f'\n**Ojo:** {m} viene con datos del {x}.')
    if nuevos: r.append('\n**Mercados nuevos sin región (no incluidos):** '+', '.join(nuevos))
    open('resumen.md','w').write('\n'.join(r)+'\n'); print('\n'.join(r))
    if 'GITHUB_OUTPUT' in os.environ: open(os.environ['GITHUB_OUTPUT'],'a').write('nuevo=si\n')
    return True
if __name__=='__main__': main()
