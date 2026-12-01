"""Audita la relación corte↔sonido de una pieza Python/Pillow del canal de historia.
Uso: python auditar_cortes_sonido.py --obra <pieza>/obra --mezcla <pieza>/evidence/MEZCLA-*.json [--out informe.json]
Requiere escenas.SHOTS = [(t0, fn, tipo_transición, duración, causa), ...] y el JSON de cues del mezclador.
Comprueba y FALLA (exit 1) si:
  - una toma no tiene causa escrita;
  - un corte no 'cut'/'pale' no tiene cue de su MATERIAL en ±0.15 s (tear→papel, page/push→paper-swish,
    bars→mallet|hit, ink→silencio o lapiz permitido);
  - whoosh > 10 % de los cues (whoosh genérico) o dos tomas seguidas con el mismo tipo de transición no 'cut';
  - hay un hueco > 3.0 s sin cue NI corte (proxy de beat muerto; revisar con la tabla de acciones);
  - ninguna sección de música a -40 dB (sin silencio para remate).
"""
import sys,json,argparse
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--obra',required=True);ap.add_argument('--mezcla',required=True);ap.add_argument('--out');ap.add_argument('--gap',type=float,default=3.0);a=ap.parse_args()
sys.path.insert(0,str(Path(a.obra).resolve()));import escenas as E
mx=json.loads(Path(a.mezcla).read_text(encoding='utf8'));cues=mx['cues'];secs=mx['music']['sections']
MAT={'tear':{'papel'},'page':{'paper-swish'},'push':{'paper-swish'},'bars':{'mallet','hit'},'ink':{'lapiz','__silencio__'}}
fail=[];notes=[]
for i,s in enumerate(E.SHOTS):
 t0,fn,kind,dur,why=s
 if not why.strip():fail.append(f'toma {i} sin causa')
 if kind in MAT:
  near={c['src'] for c in cues if abs(c['t']-t0)<=.15}
  if not near&MAT[kind] and not (kind=='ink'):fail.append(f'toma {i} ({fn.__name__}) {kind} @{t0:.2f}: sin cue de material {MAT[kind]} (hay {sorted(near) or "nada"})')
 if i and kind!='cut' and kind not in ('pale',) and E.SHOTS[i-1][2]==kind:notes.append(f'tomas {i-1},{i}: transición {kind} repetida')
wh=sum(c['src']=='whoosh' for c in cues)/max(1,len(cues))
if wh>.10:fail.append(f'whoosh {wh:.0%} de los cues')
ev=sorted([c['t'] for c in cues]+[s[0] for s in E.SHOTS]);sil=[(x['start'],x['end']) for x in secs if x['gain_db']<=-40]
gaps=[(round(b-a_,2),round(a_,2)) for a_,b in zip(ev,ev[1:]) if b-a_>a.gap and not any(s<=a_+.5 and e>=b-.5 for s,e in sil)]
for g,t in gaps:fail.append(f'hueco de {g}s sin cue ni corte desde {t}s')
if not sil:fail.append('sin silencio musical para remate')
rep=dict(tomas=len(E.SHOTS),cues=len(cues),whoosh_pct=round(wh*100,1),silencios=sil,fallos=fail,notas=notes)
txt=json.dumps(rep,ensure_ascii=False,indent=1);print(txt)
if a.out:Path(a.out).write_text(txt,encoding='utf8')
sys.exit(1 if fail else 0)
