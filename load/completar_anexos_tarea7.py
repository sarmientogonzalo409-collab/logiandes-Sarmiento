#!/usr/bin/env python3
"""Anexa cuatro paneles con las series originales E729/E730 al informe Tarea 7.
Ejecutar desde la raiz del repositorio. Requiere matplotlib y pypdf.
No modifica las evidencias ni el PDF de entrada.
"""
import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from pypdf import PdfReader, PdfWriter

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('informe', type=Path, help='PDF de entrada de 13 paginas')
parser.add_argument('salida', type=Path, help='PDF final, con anexos completos')
parser.add_argument('--evidencias', type=Path, default=Path('evidencias/tarea7'))
a = parser.parse_args()
if a.informe.resolve() == a.salida.resolve():
    parser.error('La entrada y salida deben ser diferentes.')

P = ['ramp','spike','sustained','sustained-optimized']
T = ['Rampa','Pico','Sostenida original','Sostenida optimizada']
K = ['ramp-','spike-','sustained-2026','sustained-OPT-']
expected = {'ramp':2700, 'spike':1189, 'sustained':7197, 'sustained-optimized':7201}
series = defaultdict(list)
lat = defaultdict(list)
with (a.evidencias/'E729-metricas-prometheus-15s.csv').open(newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        profile, metric = row['perfil'], row['metrica']
        labels = json.loads(row['etiquetas'])
        key = {'replicas':'deployment','colas':'queue','cpu-pedidos':'pod'}.get(metric)
        if profile in P and key:
            v = float(row['valor'])
            if math.isfinite(v):
                series[profile,metric,labels[key]].append((datetime.fromisoformat(row['timestamp']),v))
with (a.evidencias/'E730-metricas-k6-15s.csv').open(newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        for profile,prefix in zip(P,K):
            if row['perfil'].startswith(prefix):
                lat[profile].append(row)
                break
for profile in P:
    for metric in ['replicas','colas','cpu-pedidos']:
        if not any(p==profile and m==metric for p,m,n in series):
            raise SystemExit(f'Faltan muestras: {profile} / {metric}')
    if sum(int(r['pedidos_aceptados']) for r in lat[profile]) != expected[profile]:
        raise SystemExit(f'Total de pedidos inesperado: {profile}')

plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.titlecolor':'#17324A'})
a.salida.parent.mkdir(parents=True,exist_ok=True)
with TemporaryDirectory() as tmp:
    appendix = Path(tmp)/'series.pdf'
    with PdfPages(appendix) as pdf:
        for idx,(profile,title) in enumerate(zip(P,T),6):
            starts=[t for (p,m,n),points in series.items() if p==profile for t,v in points]
            start=min(starts); end=max(starts)
            def elapsed(t): return (t-start).total_seconds()/60
            fig,ax=plt.subplots(5,1,figsize=(8.27,11.69),sharex=True)
            fig.subplots_adjust(left=.12,right=.94,top=.90,bottom=.09,hspace=.70)
            fig.text(.10,.96,f'Anexo {idx} | {title}',fontsize=20,weight='bold',color='#17324A')
            fig.text(.10,.935,'Series originales exportadas de Prometheus y k6 | intervalos de 15 s',fontsize=9,color='#506274')
            for j,metric,ylabel in [(0,'replicas','Réplicas'),(1,'colas','Mensajes'),(2,'cpu-pedidos','CPU (m)')]:
                for (p,m,n),points in sorted(series.items()):
                    if p!=profile or m!=metric: continue
                    points.sort()
                    x=[]; y=[]; prev=None
                    for t,v in points:
                        if prev is not None and (t-prev).total_seconds()>15.01:
                            x.append(elapsed(prev)+.25); y.append(float('nan'))
                        x.append(elapsed(t)); y.append(v); prev=t
                    ax[j].plot(x,y,label=n.replace('pedidos-','p-') if metric=='cpu-pedidos' else n,drawstyle='steps-post' if metric=='replicas' else 'default',lw=1.35)
                ax[j].set_ylabel(ylabel); ax[j].set_title(['Réplicas disponibles','Longitud de colas RabbitMQ','CPU de contenedores Pedidos'][j],loc='left',fontsize=10)
                ax[j].legend(loc='upper center',bbox_to_anchor=(.5,-.12),ncol=3 if j else 4,fontsize=7,frameon=False)
                if metric=='replicas': ax[j].set_yticks([0,1,2,3])
            rows=sorted(lat[profile],key=lambda r:r['timestamp'])
            for j,field,label,threshold in [(3,'latencia_p95_ms','p95 (ms)',400),(4,'tasa_error_porcentaje','Error (%)',.1)]:
                x=[elapsed(datetime.fromisoformat(r['timestamp'])) for r in rows]
                y=[float(r[field]) if r[field] else float('nan') for r in rows]
                ax[j].plot(x,y,color='#087E80',lw=1.5); ax[j].axhline(threshold,color='#B45309',ls='--',lw=1)
                ax[j].set_title(['Latencia p95 por intervalo','Tasa de errores por intervalo'][j-3],loc='left',fontsize=10)
                ax[j].set_ylabel(label)
                if j==4: ax[j].set_ylim(-.02,max(.15,max((v for v in y if math.isfinite(v)),default=0)*1.1))
            ax[4].set_xlabel('Minutos desde el inicio de la ventana de monitoreo')
            ax[4].set_xlim(min(0,min(elapsed(datetime.fromisoformat(r['timestamp'])) for r in rows)),elapsed(end))
            for q in ax: q.grid(alpha=.22)
            fig.text(.10,.045,'Fuente: E729 y E730. Sin extrapolar datos ausentes; líneas discontinuas de referencia: 400 ms y 0,1 %.',fontsize=8,color='#506274')
            pdf.savefig(fig); plt.close(fig)
    reader = PdfReader(str(a.informe))
    if len(reader.pages)!=13:
        raise SystemExit('Se esperaba el informe original de 13 paginas. No se realizaron cambios.')
    writer = PdfWriter(); writer.append(reader); writer.append(str(appendix)); writer.add_metadata({'/Title':'LogiAndes - Tarea 7','/Author':'Gonzalo Sarmiento'})
    with a.salida.open('wb') as f: writer.write(f)
print(f'Informe completo: {a.salida} | {len(PdfReader(str(a.salida)).pages)} paginas (8 principales + 9 anexos)')
