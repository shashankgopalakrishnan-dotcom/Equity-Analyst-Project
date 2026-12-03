"""Pipeline consumer: read saved team files only. No network, model, or SEC client."""
import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from .storage import put

def compute(team,rules,spinoff):
 team=Path(team);facts=json.loads((team/'facts.json').read_text());mode=facts.get('mode','annual')
 result={'mode':mode,'period':facts['current_period'],'spinoff':'not applicable' if spinoff is None else spinoff,
         'rules':rules,'inputs':{},'calculations':{},'unavailable':{},'sources':{}}
 def take(name,concept):
  row=facts.get('concepts',{}).get(concept,{}).get('current')
  if row and row.get('unit')=='USD':
   result['inputs'][name]=str(row['val']);result['sources'][name]={'file':'team/facts.json','tag':row['tag'],'accession':row['accn'],'start':row.get('start'),'end':row['end'],'unit':row['unit']}
   return row
  result['unavailable'][name]='No exact saved USD fact for the selected reporting period.'
 net=take('after_tax_earnings','net_income');capex=take('capital_spending','capex')
 if mode=='annual' and net and capex:
  raw=json.loads((team/'companyfacts_raw.json').read_text()) if (team/'companyfacts_raw.json').exists() else {}
  dep=None
  for tag in ('Depreciation',):
   rows=[r for r in raw.get('facts',{}).get('us-gaap',{}).get(tag,{}).get('units',{}).get('USD',[])
         if r.get('accn')==net['accn'] and r.get('start')==net.get('start') and r.get('end')==net['end'] and r.get('form') in ('10-K','10-K/A')]
   if len({r['val'] for r in rows})==1:
    dep=rows[0];result['inputs']['depreciation']=str(dep['val']);result['sources']['depreciation']={'file':'team/companyfacts_raw.json','tag':'us-gaap:'+tag,'accession':dep['accn'],'start':dep['start'],'end':dep['end'],'unit':'USD'};break
  if dep is None:result['unavailable']['depreciation']='No allowlisted depreciation fact with the same accession and exact annual period.'
  if dep and Decimal(str(capex['val']))>=0:
   a,b,c=[Decimal(str(r['val'])) for r in (net,dep,capex)];owner=a+b-c
   result['calculations']['owner_cash_flow']={'value':str(owner),'unit':'USD','arithmetic':f'{a} + {b} - {c} = {owner}','inputs':['after_tax_earnings','depreciation','capital_spending']}
   if owner>0:
    for key in ('low','mid'):
     rate=Decimal(rules[key+'_rate'])
     if not 0<rate<1:raise ValueError('Worksheet capitalization rates must be between zero and one')
     result['calculations'][key+'_cash_flow_capitalization']={'value':str(owner/rate),'unit':'USD','arithmetic':f'{owner} / {rate} = {owner/rate}','inputs':['owner_cash_flow',key+'_rate']}
   else:result['unavailable']['value_cases']='Owner cash flow is not positive; no positive value case is established.'
 else:result['unavailable']['owner_cash_flow']='Annual owner cash flow and value cases are unavailable in quarterly mode or when the matched annual operands are missing. No annualization.'
 # Existing team output does not supply the full ownership, purchase, liquidity,
 # and separation worksheet. Missing inputs stay missing; this consumer never
 # fetches additional filings or treats a configured method input as a fact.
 for name in ('insider_purchases','median_daily_dollar_volume','per_share_value','release_view'):
  result['unavailable'][name]='Required reviewed inputs are not present in the saved team output.'
 result['unavailable']['per_share_value']='Requires a recent same-issuer 10-Q accepted before the run, positive basic shares, an explicit zero issued-preferred fact, annual cash-flow operands, and a non-spinoff case.'
 result['unavailable']['release_view']='Requires the supported per-share calculation and a positive user-supplied reference price; the desk does not verify that price date.'
 aux=json.loads((team/'verification_facts.json').read_text()) if (team/'verification_facts.json').exists() else {}
 price=aux.get('user_price');valid_price=None
 if price is not None:
  value=Decimal(str(price))
  if value.is_finite() and value>0:
   valid_price=value
   result['inputs']['user_price_USD_per_share']=str(value);result['sources']['user_price_USD_per_share']={'kind':'user_input','file':'team/verification_facts.json','unit':'USD/share'}
 result['unavailable']['market_close']='No saved dated market-close receipt in this worksheet. A user-supplied price is not relabeled as a market close.'
 # Only produce the limited comparison when the selected 10-Q itself supplies
 # both the period-end share count and an explicit zero issued-preferred count.
 # A user input is a reference price; it is never relabeled as a market close.
 selected=team/'selected_filings.json'
 if mode=='annual' and spinoff is None and selected.exists() and (team/'companyfacts_raw.json').exists() and (team/'run.json').exists() and (team/'company.json').exists():
  filings=json.loads(selected.read_text());q=filings.get('10-Q',{});acc=q.get('accessionNumber');end=q.get('reportDate')
  raw=json.loads((team/'companyfacts_raw.json').read_text());gaap=raw.get('facts',{}).get('us-gaap',{})
  run=json.loads((team/'run.json').read_text());identity=json.loads((team/'company.json').read_text())
  eligible=False
  try:
   run_at=datetime.fromisoformat(run['run_time'].replace('Z','+00:00'));accepted=datetime.fromisoformat(q['acceptanceDateTime'].replace('Z','+00:00'))
   period_end=date.fromisoformat(end);annual_end=date.fromisoformat(facts['current_period']['end'])
   eligible=(run_at.utcoffset() is not None and accepted.utcoffset() is not None and accepted<=run_at and
             0<=(run_at.date()-period_end).days<=150 and annual_end<=period_end and
             int(raw['cik'])==int(identity['cik']))
  except (KeyError,TypeError,ValueError,OverflowError):pass
  def instant(tag):
   rows=[r for r in gaap.get(tag,{}).get('units',{}).get('shares',[]) if r.get('accn')==acc and r.get('end')==end and not r.get('start') and r.get('form') in ('10-Q','10-Q/A')]
   vals={str(r['val']) for r in rows if r.get('val') is not None}
   return Decimal(next(iter(vals))) if len(vals)==1 else None
  shares=instant('CommonStockSharesOutstanding');preferred=instant('PreferredStockSharesIssued')
  if eligible and acc and end and shares is not None and shares>0 and preferred==0:
   for name,value,tag in [('common_shares',shares,'CommonStockSharesOutstanding'),('preferred_shares_issued',preferred,'PreferredStockSharesIssued')]:
    result['inputs'][name]=str(value);result['sources'][name]={'file':'team/companyfacts_raw.json','tag':'us-gaap:'+tag,'accession':acc,'start':None,'end':end,'unit':'shares'}
   if all(k+'_cash_flow_capitalization' in result['calculations'] for k in ('low','mid')):
    for key in ('low','mid'):
     total=Decimal(result['calculations'][key+'_cash_flow_capitalization']['value']);v=total/shares
     result['calculations'][key+'_value_per_share']={'value':str(v),'unit':'USD/share','arithmetic':f'{total} / {shares} = {v}', 'inputs':[key+'_cash_flow_capitalization','common_shares']}
    result['unavailable'].pop('per_share_value',None)
    if valid_price is not None:
     low=Decimal(result['calculations']['low_value_per_share']['value']);reference=valid_price;discount=Decimal(str(rules['minimum_discount']))
     if not 0<=discount<1:raise ValueError('Minimum discount must be between zero and one')
     threshold=low*(1-discount)
     result['calculations']['entry_threshold']={'value':str(threshold),'unit':'USD/share','arithmetic':f'{low} * (1 - {discount}) = {threshold}','inputs':['low_value_per_share','minimum_discount'], 'method_source':'inputs/worksheet_rules.json'}
     result['view']={'status':'provisional','comparison':'less' if low<reference else 'more' if low>reference else 'equal',
                     'entry_threshold_met':reference<=threshold,'reference':'user-supplied price; date and market source not verified by desk',
                     'share_date':end,'share_filing':acc,'annual_end':facts['current_period']['end']}
     result['unavailable'].pop('release_view',None)
 result['limitations']='Saved-input worksheet only. Missing separation, ownership and liquidity evidence is not estimated. The illustrative method treats net income plus depreciation less capex as a post-interest common-equity proxy; this assumption requires review. It omits working-capital changes, net borrowing, dilution, noncontrolling interests, growth and other adjustments. The share count is basic, not diluted. Cash is not added and debt is not deducted a second time under this method. It is not a full valuation, forecast, or recommendation.'
 return result

def render(data):
 lines=['## Worksheet','',f"Reporting mode: {data['mode']}. Quarter and year-to-date amounts are not annual amounts.",'',
        '### Spinoff worksheet','', 'not applicable' if data['spinoff']=='not applicable' else 'See the saved seeker skill output; values are carried unchanged.','',
        '### Saved filing inputs','']
 if isinstance(data['spinoff'],dict):
  details=[]
  for name in ('parent_name','parent_cik','distribution_ratio','record_date','distribution_date','shares_at_separation','insider_percent','equity_awards'):
   fact=data['spinoff'].get('facts',{}).get(name);value=fact.get('value') if fact else None
   details.append(f"- {name}: "+('unavailable' if value is None else str(value))+' [source: skill/seeker_output.txt; carried unchanged from saved seeker evidence]')
  location=lines.index('### Saved filing inputs');lines[location:location]=details+['']
 for name,value in data['inputs'].items():
  s=data['sources'][name]
  if s.get('kind')=='user_input':lines.append(f"- {name}: {value} {s['unit']} [source: {s['file']}; user input, not an SEC fact or market close]")
  else:lines.append(f"- {name}: {value} {s['unit']} [source: {s['file']}; {s['tag']}; accession={s['accession']}; start={s.get('start')}; end={s['end']}]")
 lines+=['','### Python calculations','']
 for name,row in data['calculations'].items():lines.append(f"- {name}: {row['arithmetic']} {row['unit']}")
 if 'view' in data:
  view=data['view'];comparison={'less':'less than','more':'greater than','equal':'equal to'}[view['comparison']]
  lines+=['','### Provisional worksheet view','',
    f"The low-case value is {comparison} the user-supplied reference price. "
    f"The stated entry threshold is {'met' if view['entry_threshold_met'] else 'not met'}. "
    'This is a conditional method comparison, not a forecast or a trading recommendation. '
    f"Annual inputs end {view['annual_end']}; basic shares are dated {view['share_date']} "
    f"and come from filing {view['share_filing']}. "
    'The desk has not independently verified the reference price date or market source.']
 lines+=['','### Unavailable inputs','']+[f'- {name}: unavailable — {reason}' for name,reason in data['unavailable'].items()]
 lines+=['',data['limitations']]
 return '\n'.join(lines)+'\n'

def run(saved_team_output):
 saved_team_output=Path(saved_team_output).resolve()
 if saved_team_output.name!='worksheet_input.json' or saved_team_output.parent.name!='team':raise ValueError('Worksheet requires the completed team pipeline output')
 root=saved_team_output.parent.parent;join=json.loads(saved_team_output.read_text())
 if join['facts']!='facts.json' or join['verified_report']!='verified_report.md':raise ValueError('Invalid team worksheet join')
 if (root/'inputs/lab07/reviewed.md').exists():
  from .reviewed import run
  return run(root)
 data=compute(root/'team',join['rules'],join['spinoff']);folder=root/'worksheet';folder.mkdir(exist_ok=True)
 put(folder/'worksheet.json',data);(folder/'worksheet.md').write_text(render(data));return data
