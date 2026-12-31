"""Single fresh, topologically sorted compilation, logging source and object hashes."""
from pathlib import Path as P
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
import os, re, time, hashlib, subprocess as sp
assert __debug__
base=P(__file__).resolve().parent
os.chdir(base)
logs=base/'compile-logs'
build=base/'build'
import sys,zipfile
archive=P(sys.argv[1]).resolve()
target=base/'source'
required={name:checksum for checksum,name in (line.split('  ') for line in (base/'sources.sha256').read_text().splitlines())}
with zipfile.ZipFile(archive) as z:
 assert set(z.namelist())==required.keys() and len(z.namelist())==len(required)
 for name,digest in required.items():
  assert not P(name).is_absolute() and '..' not in P(name).parts and name.endswith('.lean')
  assert hashlib.sha256(z.read(name)).hexdigest()==digest, name
 target.mkdir(exist_ok=True)
 z.extractall(target)
assert not (set(str(p.relative_to(target)) for p in target.rglob('*.lean')) - required.keys())
os.environ['LEAN_PATH']=str(build)+os.pathsep+os.environ.get('LEAN_PATH','')
os.environ.setdefault('LEAN_NUM_THREADS','1')

files={}
for d in ['source']:
 for p in sorted((base/d).rglob('*.lean')):
  path=p.relative_to(base/d)
  key=str(path)[:-5].replace('/','.')
  assert key not in files
  files[key]=(base/d,path)
deps={}
for m,(d,p) in files.items():
 names=re.findall(r'^(?:public )?import (\S+)',(d/p).read_text(),re.M)
 deps[m]={i for i in names if not i.startswith(('Mathlib','Lean','Std','Init'))}
 assert deps[m] <= files.keys(),(m,deps[m]-files.keys())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def step(m):
 d,f=files[m]; o=(build/f).with_suffix('.olean');o.parent.mkdir(exist_ok=True,parents=True)
 t=time.monotonic()
 r=sp.run(['lean','-DautoImplicit=false','-DrelaxedAutoImplicit=false','-o',o,f],cwd=d,
    stdout=sp.PIPE,stderr=sp.STDOUT)
 (logs/(m+'.log')).write_bytes(r.stdout)
 if r.returncode or re.search(rb'warning:|error:',r.stdout):
  o.unlink(missing_ok=True);raise RuntimeError((m,r.stdout[-1400:]))
 return 'PASS %s %.2f %s %s'%(m,time.monotonic()-t,sha(d/f),sha(o))
print('Source digests and import graph checked',len(files),'modules')
if '--verify-only' in sys.argv:sys.exit(0)
assert 'version 4.37.0' in sp.check_output(['lean','--version'],text=True)
build.mkdir(exist_ok=False)
logs.mkdir(exist_ok=True)
nj=int(os.getenv('JOBS','1'));assert nj>0
left=set(files);pending={};finished=set()
with ThreadPoolExecutor(nj) as pool,(base/'build.log').open('w') as fd:
 while left or pending:
  ready=sorted(m for m in left if deps[m]<=finished)
  for m in ready[:nj-len(pending)]:
   pending[pool.submit(step,m)]=m;left.remove(m)
  assert pending, sorted(left)
  for future in wait(pending,return_when=FIRST_COMPLETED)[0]:
   line=future.result();print(line,file=fd,flush=True);print(line[:60],flush=True)
   finished.add(pending.pop(future))
assert finished==set(files)
print('BUILT',len(finished))
