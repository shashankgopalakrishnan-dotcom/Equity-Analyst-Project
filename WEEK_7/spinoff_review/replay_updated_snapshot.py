"""Apply narrowly sourced updates and compare fixed-weights on one saved snapshot."""
import argparse,copy,json,sys
from datetime import date
from pathlib import Path
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--desk',type=Path,default=root.parent/'team-desk-current',help='Path to team desk clone at aa200e5')
args=parser.parse_args()
desk=args.desk.resolve()
sys.path.insert(0,str(desk))
from spinoff_seeker.seeker import screen
base=json.loads((root/'registry_parent_filing_review_required.json').read_text())
rows=copy.deepcopy(base)
for row in rows['names']:
    if row['cik']=='2128626':
        row['facts']['equity_awards']={'value':True,'sources':[{'filing':'0001225208-26-008271','form':'4',
          'document':'https://www.sec.gov/Archives/edgar/data/2128626/000122520826008271/doc4.xml',
          'section':'Footnotes 1 and 2; October 1 conversion','line':None,'filing_date':'2026-10-05','cik':'2128626',
          'quote':'the Reporting Person’s equity awards denominated in Corteva common stock were adjusted, in part, into equity awards denominated in Vylor common stock, in connection with the spin-off of Vylor from Corteva.'}]}
    if row['cik']=='2132873':
        row['facts']['equity_awards']={'value':True,'sources':[{'filing':'0001628280-26-071325','form':'10-Q',
          'document':'https://www.sec.gov/Archives/edgar/data/2132873/000162828026071325/msgr-20260930.htm',
          'section':'Note 12, equity awards; subsequent distribution','line':None,'filing_date':'2026-11-06','cik':'2132873',
          'quote':'In connection with the Rangers Distribution, (i) each holder of a MSG Knicks employee RSU or performance stock unit (“PSU”) received one Company RSU or PSU, as applicable, issued under the Employee Stock Plan in respect of every two MSG Knicks RSUs or PSUs owned on the Record Date'}]}
        row['first_price']={'ticker':'MSGR','close':'177.61','trading_date':'2026-10-27',
          'regular_session_close':'2026-10-27T20:00:00+00:00','distribution_date':'2026-10-26','calendar':'NYSE',
          'source':'Stock Analysis / S&P Global Market Intelligence','source_url':'https://stockanalysis.com/stocks/msgr/history/',
          'price_field':'Close','adjusted':'provider reports split-adjusted history','session':'regular-way; company announced trading began October 27',
          'regular_way_evidence':'https://investor.msgrangers.com/press-releases/press-release-details/2026/MSG-Rangers-Becomes-New-Public-Company/default.aspx',
          'retrieved':'2026-12-02'}
        row.pop('price_error',None)
(root/'registry_updated_review_required.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
cfg=json.loads((desk/'spinoff_seeker/factors.json').read_text()); zero=copy.deepcopy(cfg);zero['factors']['market_cap']['weight']=0
baseline=screen(rows['names'],date(2025,11,22),date(2026,11,22),cfg); alt=screen(rows['names'],date(2025,11,22),date(2026,11,22),zero)
(root/'updated_baseline.json').write_text(json.dumps(baseline,indent=2,ensure_ascii=False)+'\n');(root/'updated_zero_market_cap.json').write_text(json.dumps(alt,indent=2,ensure_ascii=False)+'\n')
def pool(o):return {r['cik']:r for section in ('ranked','unranked') for r in o[section] if r.get('scores')}
a,b=pool(baseline),pool(alt); assert a.keys()==b.keys()
checks=[]
for k in a:
    assert b[k]['scores']['market_cap']['points']==0.0
    for field in ('equity_incentives','insider_ownership'):
        assert a[k]['scores'][field]==b[k]['scores'][field]
    checks.append({'cik':k,'name':a[k]['name'],'baseline_scores':a[k]['scores'],'zero_scores':b[k]['scores'],
                   'baseline_ranked':a[k] in baseline['ranked'],'zero_ranked':b[k] in alt['ranked'],
                   'reasons':a[k].get('reasons',[])})
summary={'start_date':'2025-11-22','as_of':'2026-11-22','retrieved':'2026-12-02',
         'source_snapshot':'registry_updated_review_required.json','ranked_baseline':len(baseline['ranked']),
         'ranked_zero':len(alt['ranked']),'other_factor_points_unchanged':True,
         'nonzero_retained_points_checked':sum(1 for r in checks for f in ('equity_incentives','insider_ownership') if r['baseline_scores'][f]['points'] not in (None,0.0)),
         'market_cap_nonzero_points_checked':sum(1 for r in checks if r['baseline_scores']['market_cap']['points'] not in (None,0.0)),
         'results':checks,'limitation':'Bounded sample; missing inputs leave no ranked names. Same-snapshot invariance is not a demonstration of a change in real-data rankings.'}
(root/'updated_comparison.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n'); print(json.dumps(summary,indent=2))
