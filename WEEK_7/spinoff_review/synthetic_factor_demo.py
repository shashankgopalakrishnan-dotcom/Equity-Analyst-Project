"""Fictional examples to test score sensitivity. Never treat as real companies."""
import argparse,copy,json,sys
from datetime import date
from pathlib import Path
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('--desk',type=Path,default=root.parent/'team-desk-current');args=parser.parse_args()
desk=args.desk.resolve();sys.path.insert(0,str(desk))
from spinoff_seeker.seeker import screen
config=json.loads((desk/'spinoff_seeker/factors.json').read_text());zero=copy.deepcopy(config);zero['factors']['market_cap']['weight']=0
rows=copy.deepcopy(json.loads((root/'registry_updated_review_required.json').read_text())['names'][1:])
for row,cik,name,shares,insider in zip(rows,['9000001','9000002'],['Fictional Alpha','Fictional Beta'],[100,1000],[5,50]):
 row['cik']=cik;row['name']=name;row.pop('inspection_error',None)
 row['facts']['shares_at_separation']={'value':shares,'sources':[]}
 row['facts']['insider_percent']={'value':insider,'sources':[]}
 row['facts']['equity_awards']={'value':True,'sources':[]}
 row['first_price']={'close':'10','trading_date':'2026-11-01'}
 # Dates and qualification are fictional fixtures, not evidence or market data.
 row['facts']['distribution_date']={'value':'2026-10-31','sources':[]}
 row['facts']['record_date']={'value':'2026-10-30','sources':[]}
 row['facts']['parent_cik']={'value':'9000000','sources':[]}
 row['facts']['us_listing']={'value':True,'sources':[]}
 row['parent_distribution']={'completed':True};row['trading_evidence']={'value':'2026-11-01'}
base=screen(rows,date(2026,1,1),date(2026,11,22),config);other=screen(rows,date(2026,1,1),date(2026,11,22),zero)
assert [r['name'] for r in base['ranked']]==['Fictional Alpha','Fictional Beta']
assert [r['name'] for r in other['ranked']]==['Fictional Beta','Fictional Alpha']
def compact(run):return [{'name':r['name'],'rank':i+1,'total':r['total_points'],'factors':{k:v['points'] for k,v in r['scores'].items()}} for i,r in enumerate(run['ranked'])]
a,b=compact(base),compact(other)
for orig in a:
 new=next(x for x in b if x['name']==orig['name'])
 assert new['factors']['market_cap']==0 and all(orig['factors'][k]==new['factors'][k] for k in ('insider_ownership','equity_incentives'))
result={'type':'FICTIONAL TEST DATA — NOT INVESTMENT EVIDENCE','inputs':'Alpha cap 1000, insider 5%; Beta cap 10000, insider 50%; both awards yes','baseline':a,'market_cap_weight_zero':b,'limitations':'Tests arithmetic and rank reversal only; actual registry remains incomplete.'}
(root/'synthetic_factor_demo.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
