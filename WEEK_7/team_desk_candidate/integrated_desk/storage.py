"""Shared, immutable SEC response storage and filing provenance."""
import hashlib,json,re,time
from pathlib import Path
from urllib.parse import urlparse,parse_qs,urljoin
import requests

def digest(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  while chunk:=f.read(1024*1024):h.update(chunk)
 return h.hexdigest()

def put(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n')

def iter_objects(path,key='names',metadata=None):
 """Read registry.names incrementally, keeping at most one candidate in memory."""
 with Path(path).open() as f:
  prefix=''
  pattern=r'"'+re.escape(key)+r'"\s*:\s*\[' if key else r'^\s*\['
  while not (m:=re.search(pattern,prefix)):
   chunk=f.read(65536)
   if not chunk:raise ValueError('Registry has no names array')
   prefix+=chunk
   if len(prefix)>1024*1024:raise ValueError('Registry names array is not in its header')
  pending=prefix[m.end():];depth=0;quoted=False;escaped=False;pieces=[];start=None
  while True:
   for i,char in enumerate(pending):
    if depth==0:
     if char==']':
      if metadata is not None:
       metadata.update(json.loads(prefix[:m.end()-1]+'[]'+pending[i+1:]+f.read()))
      return
     if char in ' \r\n\t,':continue
     if char!='{':raise ValueError('Registry candidate must be an object')
     start=i;depth=1;continue
    if quoted:
     if escaped:escaped=False
     elif char=='\\':escaped=True
     elif char=='"':quoted=False
    elif char=='"':quoted=True
    elif char in '[{':depth+=1
    elif char in ']}':
     depth-=1
     if depth==0:
      pieces.append(pending[start:i+1]);yield json.loads(''.join(pieces));pieces=[];start=None
   if depth:pieces.append(pending[start:]);start=0
   pending=f.read(65536)
   if not pending:raise ValueError('Interrupted registry array')

def iter_names(path,metadata=None):return iter_objects(path,'names',metadata)

def canonical(url):
 p=urlparse(url)
 if p.scheme!='https' or p.hostname not in {'www.sec.gov','data.sec.gov'} or p.username:raise ValueError('Only SEC HTTPS responses are allowed')
 document=parse_qs(p.query).get('doc')
 if document:return 'https://www.sec.gov'+document[0]
 return url.split('#',1)[0]

class SharedSEC:
 def __init__(self,root,user_agent='',*,request=None,offline=False,saved_roots=()):
  self.root=Path(root);self.ua=user_agent;self.request=request or requests.get;self.offline=offline;self.last=0
  self.folder=self.root/'sec_cache';self.folder.mkdir(exist_ok=True,parents=True)
  self.index=json.loads((self.folder/'index.json').read_text()) if (self.folder/'index.json').exists() else {}
  self.ledger=json.loads((self.root/'filings_read.json').read_text()) if (self.root/'filings_read.json').exists() else {}
  self.downloads=0;self.hits=0
  self.saved_roots=[Path(p) for p in saved_roots];self.saved_inventory={}
 def relocate(self,root):self.root=Path(root);self.folder=self.root/'sec_cache'
 def note(self,url,part,form=None):
  match=re.search(r'/Archives/edgar/data/(\d+)/(\d{18})/',url)
  if match:
   cik,num=match.groups();acc=num[:10]+'-'+num[10:12]+'-'+num[12:]
   self.filing(acc,form,cik,part,url)
 def filing(self,acc,form,cik,part,url=None):
  row=self.ledger.setdefault(acc,{'accession':acc,'form':form or 'EDGAR filing','cik':str(cik),'parts':[],'documents':[]})
  if form:row['form']=form
  if part not in row['parts']:row['parts'].append(part)
  if url and url not in row['documents']:row['documents'].append(url)
  put(self.root/'filings_read.json',self.ledger)
 def seed(self,url,data,origin='saved response'):
  url=canonical(url);key=hashlib.sha256(url.encode()).hexdigest();p=self.folder/(key+'.bin')
  if url in self.index:
   if hashlib.sha256(data).hexdigest()!=self.index[url]['sha256']:raise ValueError('Two saved responses disagree for '+url)
   return
  p.write_bytes(data);self.index[url]={'file':p.name,'sha256':digest(p),'origin':origin};put(self.folder/'index.json',self.index)
 def get(self,url,part='team'):
  requested=canonical(url)
  for _ in range(6):
   url=canonical(url)
   if url in self.index:
    row=self.index[url];p=self.folder/row['file']
    if not p.resolve().is_relative_to(self.folder.resolve()):raise ValueError('SEC cache file escapes its store')
    if digest(p)!=row['sha256']:raise ValueError('Shared SEC cache checksum mismatch: '+row['file'])
    self.hits+=1;self.note(url,part);return p.read_bytes()
   # Historical filings are immutable. Import an existing response into this
   # run before considering a download; all consumers then use this one copy.
   if '/Archives/edgar/data/' in url:
    key=hashlib.sha256(url.encode()).hexdigest()
    for root in self.saved_roots:
     manifest=root/'manifest.json'
     if root not in self.saved_inventory:
      self.saved_inventory[root]={r.get('cache_key',hashlib.sha256(r['url'].encode()).hexdigest()):r.get('sha256') for r in iter_objects(manifest,None)} if manifest.exists() else {}
     expected=self.saved_inventory[root].get(key);p=root/key
     if expected and p.is_file() and digest(p)==expected:
      self.seed(url,p.read_bytes(),'imported immutable saved response: '+str(p));return self.get(url,part)
   # A complete saved submission can already contain the requested exhibit.
   match=re.search(r'/Archives/edgar/data/\d+/\d{18}/',url)
   if match:
    base=url[:match.end()];name=urlparse(url).path.rsplit('/',1)[-1]
    for old,row in list(self.index.items()):
     if old.startswith(base) and old.endswith('.txt'):
      raw=(self.folder/row['file']).read_bytes()
      for block in re.findall(br'<DOCUMENT>(.*?)</DOCUMENT>',raw,re.I|re.S):
       filename=re.search(br'<FILENAME>\s*([^\r\n<]+)',block,re.I);body=re.search(br'<TEXT>\s*(.*?)(?:</TEXT>|$)',block,re.I|re.S)
       if filename and body and filename[1].decode().strip()==name:
        self.seed(url,body[1],'member of '+old);return self.get(url,part)
   if self.offline:raise ValueError('Offline desk has no saved SEC response: '+url)
   if not self.ua or '@' not in self.ua:raise ValueError('Set SEC_USER_AGENT in .env')
   time.sleep(max(0,.65-(time.monotonic()-self.last)));self.last=time.monotonic()
   response=self.request(url,headers={'User-Agent':self.ua},timeout=(15,60),allow_redirects=False)
   if response.status_code in (301,302,303,307,308):url=urljoin(url,response.headers['Location']);continue
   response.raise_for_status();self.downloads+=1;self.seed(url,response.content,'SEC download');self.note(url,part)
   if requested!=url:self.seed(requested,response.content,'redirect to '+url)
   return response.content
  raise ValueError('SEC redirect limit exceeded')

class TeamSEC:
 def __init__(self,shared):self.shared=shared
 def get(self,url):
  r=requests.Response();r.status_code=200;r.url=url;r._content=self.shared.get(url,'team');r.encoding='utf-8';return r
 def json(self,url):return self.get(url).json()

class SeekerSEC:
 def __init__(self,shared):
  self.shared=shared;self.counts={k:0 for k in ('cache_hits','downloads','requests','candidates_total','candidates_selected','candidates_started','candidates_completed','candidates_reused','filings_started','filings_completed','documents_parsed','documents_reused','exhibits_skipped','filings_skipped')};self.failures=[];self.parsed_roots=[]
 def get(self,url):
  before=self.shared.downloads
  try:data=self.shared.get(url,'seeker')
  except Exception as exc:self.failures.append({'url':url,'retryable':True,'error':str(exc)});raise
  self.counts['downloads']+=self.shared.downloads-before;self.counts['cache_hits']+=int(before==self.shared.downloads);return data
 def text(self,url):return self.get(url).decode('utf-8',errors='replace')
 def json(self,url):return json.loads(self.get(url))
 def record(self,event,**detail):
  if event in self.counts:self.counts[event]+=1
  if event=='filings_started':self.shared.filing(detail['accession'],detail.get('form'),detail.get('cik',''),'seeker')
