"""Codex: regression check for the cached mutable-background defect observed in Madero."""
from pathlib import Path
import argparse,sys,importlib,json,hashlib
ap=argparse.ArgumentParser();ap.add_argument('--obra',required=True);ap.add_argument('--module',default='escenas');ap.add_argument('--times',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
root=Path(a.obra).resolve();sys.path.insert(0,str(root));mod=importlib.import_module(a.module);times=[float(x) for x in a.times.split(',')];checks=[]
for i,t in enumerate(times):
 first=mod.draw(t,True).convert('RGB');mod.draw(times[(i+1)%len(times)],True);second=mod.draw(t,True).convert('RGB')
 checks.append({'time':t,'size':list(first.size),'same_after_seek':first.size==second.size and first.tobytes()==second.tobytes(),'rgb_sha256':hashlib.sha256(first.tobytes()).hexdigest()})
result={'checks':checks,'pass':all(x['same_after_seek'] for x in checks),'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.glob('*.py')},'scope':'Source RGB frames in one process at selected times; not aesthetic approval or MP4 decoder validation.'}
out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result));raise SystemExit(0 if result['pass'] else 1)
