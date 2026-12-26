"""Prueba: ¿GitHub puede descargar el boletín diario de ODEPA? No cambia datos."""
import re, urllib.request, io, datetime, zipfile
PAG='https://www.odepa.gob.cl/contenidos-rubro/boletines/boletin-diario-de-precios-y-volumenes-de-frutas-en-mercados-mayoristas'
out=['# Prueba de descarga ODEPA','Hora (UTC): '+datetime.datetime.utcnow().isoformat(timespec='seconds')]
def bajar(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'mapocho-datos (sitio ciudadano)'}),timeout=60)
    b=r.read(); out.append(f'OK {r.status} · {len(b)} bytes · {u}'); return b
try:
    html=bajar(PAG).decode('utf-8','replace')
    links=sorted(set(re.findall(r'https?://[^"\'<> ]+?\.(?:pdf|xlsx)',html)))
    out+=['Enlaces encontrados:']+links
    for u in [l for l in links if 'Diario' in l]:
        try:
            b=bajar(u)
            open(u.rsplit('/',1)[1],'wb').write(b)
            if u.endswith('.xlsx'):
                import openpyxl
                wb=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
                for ws in wb.worksheets:
                    out.append(f'Hoja "{ws.title}"')
                    for i,row in enumerate(ws.iter_rows(values_only=True)):
                        if i>=12: break
                        out.append('  '+' | '.join('' if c is None else str(c) for c in row))
        except Exception as e: out.append(f'FALLÓ {u}: {e!r}')
except Exception as e: out.append(f'FALLÓ: {e!r}')
open('resultado.md','w').write('\n'.join(out)+'\n')
