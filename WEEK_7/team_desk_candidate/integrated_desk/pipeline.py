"""A fixed pipeline join: seeker -> selection -> team -> worksheet -> final report."""
import contextlib,json,re,shutil,sys,time
from datetime import datetime,date,timedelta
from pathlib import Path
from uuid import uuid4
from . import parts,worksheet
from .storage import SharedSEC,put,digest
from .hook import Hook

PROJECT=Path(__file__).resolve().parents[1]
TICKER=re.compile(r'^[A-Z0-9][A-Z0-9.-]{0,14}$')

class PartFailure(RuntimeError):
 def __init__(self,part,error,folder):self.part,self.error,self.folder=part,str(error),Path(folder);super().__init__(part+': '+str(error))

class Tee:
 def __init__(self,*streams):self.streams=streams
 def write(self,text):
  for stream in self.streams:stream.write(text);stream.flush()
  return len(text)
 def flush(self):
  for stream in self.streams:stream.flush()

def compose(root):
 root=Path(root);ledger=json.loads((root/'filings_read.json').read_text()) if (root/'filings_read.json').exists() else {}
 citations=[]
 for acc,row in sorted(ledger.items()):
  if row.get('documents'):
   citations.append(row['form']+' '+acc+' — '+row['documents'][0])
 first='Filings read: '+('; '.join(citations) or 'none')
 if not (root/'team/verified_report.md').exists():return first+'\n\nSpinoff parts: not applicable\n\nNo ranked ticker was available. Agent team and worksheet: not applicable.\n'
 team=(root/'team/verified_report.md').read_text();_,_,body=team.partition('\n')
 view=(root/'worksheet/worksheet.md').read_text()
 return first+'\n'+body.rstrip()+'\n\n---\n\n'+view

def public_seed(source,destination):
 """Copy only explicit public data artifacts, never .env or credentials."""
 source=Path(source).resolve();destination=Path(destination);destination.mkdir(parents=True,exist_ok=True)
 names=['company.json','filings.json','companyfacts_raw.json','report.md','facts.json','peers.json','verification_facts.json','quarterly_facts.json','run_status.json','run.json','sec_cache_manifest.json']
 names += [p.name for p in source.glob('*.txt')]+[p.name for p in source.glob('peer_*_companyfacts_raw.json')]
 manifest=source/'sec_cache_manifest.json'
 if manifest.exists():
  for row in json.loads(manifest.read_text()):
   path=(source/row['file']).resolve()
   if not path.is_relative_to(source):raise ValueError('Saved response escapes source input folder')
   names.append(row['file'])
 for name in set(names):
  p=source/name
  if p.is_file():shutil.copyfile(p,destination/name)
 for sub,pattern in [('', 'verification_batch_*_input.json'),('', 'verification_batch_*_output.json'),('semantic_cache','*.json')]:
  for p in (source/sub).glob(pattern):
   target=destination/sub/p.name;target.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,target)
 # A verify-only source may omit company.json. Follow public provenance solely
 # during ingestion, then keep the resolved identity inside the common run.
 origin=source
 for _ in range(12):
  if (destination/'company.json').exists():break
  if (origin/'company.json').exists():shutil.copyfile(origin/'company.json',destination/'company.json');break
  info=json.loads((origin/'run.json').read_text()) if (origin/'run.json').exists() else {}
  if not info.get('source_run'):break
  origin=Path(info['source_run'])

class Desk:
 def __init__(self,output=None,*,backend=parts,forbidden=(),key='',ua='',clock=time.perf_counter):
  self.output=Path(output or PROJECT/'runs/live').resolve();self.backend=backend;self.key=key;self.ua=ua;self.clock=clock;self.forbidden=forbidden
  self.root=None;self.timings={};self.order=[]
 def redact(self,message):
  text=str(message)
  for value in self.forbidden:
   if value:text=text.replace(value,'[redacted]')
  return text
 def phase(self,name,operation):
  self.order.append(name);start=self.clock();error=None;result=None
  log=self.root/'logs'/f'{name}.log';log.parent.mkdir(exist_ok=True)
  with log.open('w') as stream,contextlib.redirect_stdout(Tee(sys.stdout,stream)),contextlib.redirect_stderr(Tee(sys.stderr,stream)):
   try:result=operation()
   except Exception as exc:error=self.redact(exc);print(name+' failed: '+error,flush=True)
   elapsed=self.clock()-start;print(f'{name} elapsed seconds: {elapsed:.6f}',flush=True)
  self.timings[name]=elapsed;put(self.root/'timings.json',self.timings)
  try:
   self.hook.scan()
  except Exception as exc:error='output hook: '+self.redact(exc)
  if error:raise PartFailure(name,error,self.root)
  return result
 def rename(self,ticker,stamp):
  target=self.output/(ticker+'_'+stamp)
  if target!=self.root:
   self.root.rename(target);self.root=target;self.shared.relocate(target);self.hook.relocate(target)
 def team_join(self,operation):
  operation()
  # This saved completion artifact is the pipeline join. The worksheet is
  # launched only after it exists and consumes the verified team run it names.
  put(self.root/'team/worksheet_input.json',{'producer':'agent-team completion adapter',
      'verified_report':'verified_report.md','facts':'facts.json',
      'rules':json.loads((self.root/'inputs/worksheet_rules.json').read_text()),
      'spinoff':json.loads((self.root/'inputs/spinoff.json').read_text())})
  return self.root/'team/worksheet_input.json'
 def finish(self,status):
  put(self.root/'status.json',{'status':status,'order':self.order,'ticker':self.ticker})
  self.hook.scan()
  files={p.relative_to(self.root).as_posix():digest(p) for p in self.root.rglob('*') if p.is_file() and '.desk_audit' not in p.relative_to(self.root).parts and p.name!='manifest.json'}
  put(self.root/'manifest.json',{'format':1,'ticker':self.ticker,'artifacts':files,'final_sha256':digest(self.root/'final_report.md'),'status':status})
  self.hook.scan();print('Run status: '+status,flush=True);print('Run folder: '+str(self.root.resolve()),flush=True);print('Final report: '+str((self.root/'final_report.md').resolve()),flush=True)
  return self.root
 def execute(self,target,*,mode='auto',price=None,registry=None,team_run=None,reuse=None,start=None,discovery_start=date(1994,1,1),worksheet_source=None,reviewed_worksheet=None):
  started=datetime.now().astimezone();stamp=started.strftime('%Y-%m-%d_%H-%M-%S_%f%z')+'_'+uuid4().hex[:10]
  screen=target.lower()=='screen';self.ticker=None if screen else target.upper()
  if not screen and not TICKER.fullmatch(self.ticker):raise ValueError('Invalid ticker')
  self.output.mkdir(exist_ok=True,parents=True);self.root=self.output/(('SCREEN' if screen else self.ticker)+'_'+stamp);self.root.mkdir()
  self.hook=Hook(self.root,self.forbidden);self.shared=SharedSEC(self.root,self.ua,offline=bool(team_run))
  try:
   def ingest():
    put(self.root/'inputs/desk_input.json',{'target':target,'ticker':self.ticker,'started_at':started.isoformat(),'mode':mode,'price':price})
    shutil.copyfile(PROJECT/'worksheet_rules.json',self.root/'inputs/worksheet_rules.json')
    shutil.copyfile(PROJECT/'spinoff_seeker/factors.json',self.root/'inputs/factors.json')
    if worksheet_source:
     from .reviewed import ingest
     ingest(self.root,worksheet_source,reviewed_worksheet,self.ticker)
    if team_run:public_seed(team_run,self.root/'inputs/team_seed')
    if reuse:
     from equity_desk import SecClient
     public_seed(reuse,self.root/'inputs/sec_seed');seed=SecClient(self.ua or 'Offline contact@example.invalid',self.root/'inputs/sec_seed',self.ticker)
     for url,response in seed.cache.items():self.shared.seed(url,response.content,'saved SEC input')
   self.phase('Inputs',ingest)
   if screen:
    asof=started.date();factors=json.loads((self.root/'inputs/factors.json').read_text());start=start if registry else (start or asof-timedelta(days=factors['window_days']))
    if registry:
     row=self.phase('Seeker',lambda:self.backend.saved_seeker(self.root,registry,start,asof,factors))
    else:
     row=self.phase('Seeker',lambda:self.backend.seeker(self.root,self.shared,start,asof,discovery_start,factors))
    def select():
     if row is None:return None
     ticker=str((row.get('facts',{}).get('ticker') or {}).get('value','')).upper()
     if not TICKER.fullmatch(ticker):raise ValueError('Top ranked seeker result has no usable ticker')
     self.rename(ticker,stamp);self.ticker=ticker;return ticker
    self.phase('Selection',select)
    skill_asof=json.loads((self.root/'seeker/run_status.json').read_text()).get('asof',str(asof)) if registry else str(asof)
   else:
    source=Path(registry) if registry else self.backend.latest_registry(PROJECT)
    identity=next((self.root/'inputs'/name/'company.json' for name in ('team_seed','sec_seed') if (self.root/'inputs'/name/'company.json').exists()),None)
    cik=json.loads(identity.read_text()).get('cik') if identity else None
    row=self.phase('Registry',lambda:self.backend.candidate(source,self.ticker,cik=cik))
    skill_asof='unavailable'
    if source:
     meta=source.parent/'run_input.json'
     if meta.exists():skill_asof=json.loads(meta.read_text()).get('asof','unavailable')
     from spinoff_seeker.resume import cache_sources
     self.shared.saved_roots=[p/'edgar_cache' for p in cache_sources([source.parent]) if (p/'edgar_cache').exists()]
   def skill():
    self.backend.skill_output(self.root,row,skill_asof)
    if row:
     for fact in row.get('facts',{}).values():
      for proof in (fact or {}).get('sources',[]):
       if proof.get('document','').startswith('https://www.sec.gov/Archives/'):
        self.shared.note(proof['document'],'saved seeker registry excerpt',proof.get('form'))
   self.phase('Skill',skill)
   if row is None:print('Spinoff parts: not applicable',flush=True)
   if screen and self.ticker is None:
    self.phase('Final',lambda:(self.root/'final_report.md').write_text(compose(self.root)));return self.finish('empty_screen')
   if team_run:joined=self.phase('Team',lambda:self.team_join(lambda:self.backend.import_team(self.root,self.root/'inputs/team_seed',self.shared,self.ticker)))
   else:joined=self.phase('Team',lambda:self.team_join(lambda:self.backend.team(self.root,self.shared,self.ticker,mode,price,self.key)))
   self.phase('Worksheet',lambda:worksheet.run(joined))
   self.phase('Final',lambda:(self.root/'final_report.md').write_text(compose(self.root)))
   return self.finish('completed')
  except Exception as exc:
   failure=exc if isinstance(exc,PartFailure) else PartFailure('Desk',self.redact(exc),self.root)
   put(self.root/'status.json',{'status':'failed','part':failure.part,'error':failure.error,'order':self.order})
   try:self.hook.scan()
   except Exception:pass
   raise failure

 def replay(self,source):
  """No SEC, model or tokenizer fetches. Rebuild the view from sealed inputs."""
  from unittest.mock import patch
  source=Path(source).resolve();manifest=json.loads((source/'manifest.json').read_text())
  if manifest['status'] not in ('completed','empty_screen'):raise ValueError('Only a completed desk or an empty-screen result can be replayed')
  for name,sha in manifest['artifacts'].items():
   p=(source/name).resolve()
   if not p.is_relative_to(source) or not p.is_file() or digest(p)!=sha:raise ValueError('Replay input changed or missing: '+name)
  now=datetime.now().astimezone().strftime('%Y-%m-%d_%H-%M-%S_%f%z')+'_'+uuid4().hex[:10]
  self.ticker=manifest['ticker'];self.output.mkdir(exist_ok=True,parents=True);self.root=self.output/((self.ticker or 'SCREEN')+'_'+now);self.root.mkdir()
  self.shared=SharedSEC(self.root,offline=True);self.hook=Hook(self.root,self.forbidden)
  try:
   with patch('socket.socket.connect',side_effect=RuntimeError('Offline replay forbids network access')),patch('socket.create_connection',side_effect=RuntimeError('Offline replay forbids network access')):
    def ingest():
     for name in manifest['artifacts']:
      if name.startswith(('team/','worksheet/','logs/')) or name in ('status.json','timings.json','final_report.md'):continue
      target=self.root/name;target.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(source/name,target)
     self.shared=SharedSEC(self.root,offline=True)
    self.phase('Inputs',ingest)
    if manifest['status']=='completed':
     joined=self.phase('Team',lambda:self.team_join(lambda:self.backend.import_team(self.root,source/'team',self.shared,self.ticker)))
     self.phase('Worksheet',lambda:worksheet.run(joined))
    self.phase('Final',lambda:(self.root/'final_report.md').write_text(compose(self.root)))
    if digest(self.root/'final_report.md')!=manifest['final_sha256']:raise ValueError('Offline replay final report differs from the saved report')
    return self.finish(manifest['status'])
  except Exception as exc:
   failure=exc if isinstance(exc,PartFailure) else PartFailure('Replay',self.redact(exc),self.root)
   put(self.root/'status.json',{'status':'failed','part':failure.part,'error':failure.error});self.hook.scan();raise failure
