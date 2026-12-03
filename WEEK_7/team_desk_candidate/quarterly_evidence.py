"""Conservative quarter extraction from saved Step 6 anchors and original text.

Only explicit consolidated tables with paired current/prior quarter columns are
supported. Missing or ambiguous evidence stays unavailable; annual facts are not
inputs. Monetary values retain the table's scale, without model conversions.
"""
from copy import deepcopy
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re

from desk_verifier import arithmetic, numeric

QUARTER_IDS = ('quarter:subject:revenue:current', 'quarter:subject:revenue:prior',
               'quarter:subject:diluted_eps:current', 'ratio:subject:quarter_revenue_growth_pct')
WORDS = {'three':3, 'six':6, 'nine':9, 'twelve':12, 'thirteen':13,
         'fourteen':14, 'sixteen':16, 'seventeen':17, 'fifty-two':52, 'fifty-three':53}
DURATION = re.compile(r'\b(\d+|'+ '|'.join(WORDS)+r')\s+(weeks?|months?)\s+ended\b',re.I)
DATES = re.compile(r'\b[A-Za-z]+\s+\d{1,2},\s+\d{4}\b')
STATEMENT = re.compile(r'consolidated\s+(?:statements?\s+of\s+(?:income|operations|earnings)|income\s+statements?)',re.I)


def values(line):
    line=re.sub(r'\(\s*(\$?\s*\d[\d,]*(?:\.\d+)?)\s*\|\s*\)',r'(\1)',line)
    result=[]
    for cell in line.split('|')[1:]:
        cell=cell.strip().replace('$','').replace(',','').replace('−','-').strip()
        if re.fullmatch(r'(?:-?\d+(?:\.\d+)?|\(\d+(?:\.\d+)?\))',cell):
            result.append(Decimal('-'+cell[1:-1] if cell.startswith('(') and cell.endswith(')') else cell))
    return result


def slash_quarter(lines, revenue_anchors, eps_anchors, accession):
    """Parse an explicit first-quarter income statement with two dated columns."""
    headings=[i for i,s in enumerate(lines) if STATEMENT.search(s) and
              not re.search(r'non.?gaap|adjusted|pro\s+forma',s,re.I)]
    candidates=[]
    for start in headings:
        stop=next((i for i in range(start+1,len(lines)) if re.search(
            r'consolidated\s+(?:balance\s+sheets?|statements?|income\s+statement)|non.?gaap|reconciliation|^\s*weighted\s+average\s+shares',lines[i],re.I)),len(lines))
        found=[i for i in range(start+1,stop) if re.match(r'^\s*total\s+revenues?\s*\|',lines[i],re.I)]
        for i in found:
            candidates.append((start,stop,i))
    if len(candidates)!=1:raise ValueError('No unique GAAP income-statement total revenue row.')
    start,stop,revenue_line=candidates[0]
    header=lines[start:revenue_line]
    unit=[start+i for i,s in enumerate(header) if re.search(r'in\s+thousands,?\s+except.*per\s+share',s,re.I)]
    quarter=[start+i for i,s in enumerate(header) if re.search(r'first\s+quarter\s+ended',s,re.I)]
    date_heads=[]
    for i,s in enumerate(header):
        cells=[v.strip() for v in s.split('|') if v.strip()]
        if len(cells)==3 and all(re.fullmatch(r'\d{1,2}/\d{1,2}/\d{2,4}',v) for v in cells[:2]) and re.fullmatch(r'(?:percentage|%)\s*change',cells[2],re.I):
            date_heads.append((start+i,cells[:2]))
    if len(unit)!=1 or len(quarter)!=1 or len(date_heads)!=1 or re.search(r'adjusted|non.?gaap|pro\s+forma',' '.join(header),re.I):
        raise ValueError('Quarter statement, scale, or date headings are ambiguous.')
    date_line,labels=date_heads[0]
    def parse_date(s):
        return datetime.strptime(s,'%m/%d/%Y' if len(s.split('/')[-1])==4 else '%m/%d/%y').date()
    current,prior=map(parse_date,labels)
    if not 350<=(current-prior).days<=380:raise ValueError('Quarter dates are not comparable prior-year periods.')
    eps_rows=[i for i in range(revenue_line+1,stop) if re.match(
        r'^\s*earnings\s*\(loss\)\s*per\s*share\s*[–-]\s*diluted\s*:',lines[i],re.I)]
    if len(eps_rows)!=1:raise ValueError('No unique GAAP diluted EPS row in the same statement.')
    rev,eps=values(lines[revenue_line]),values(lines[eps_rows[0]])
    if len(rev)!=3 or len(eps)!=3 or rev[1]<=0:raise ValueError('Statement columns are incomplete.')
    # The statement rounds its change to the nearest whole percentage point.
    if abs((rev[0]/rev[1]-1)*100-rev[2])>Decimal('0.51'):
        raise ValueError('Revenue percentage does not reconcile with statement amounts.')
    if not any(not re.search(r'non[\s\-\u2010\u2011\u2013\u2014]?gaap|adjusted',lines[i],re.I) and
               re.search(r'\bGAAP\s+earnings\s+per\s+diluted\s+share\s+were\s+\$\s*'+re.escape(str(eps[0]))+r'(?![\d.])',lines[i],re.I)
               for i in eps_anchors):
        raise ValueError('GAAP diluted EPS is not confirmed by the saved anchor.')
    # Require the saved narrative anchor to reconcile with the table after
    # converting its displayed USD thousands to its stated rounded millions.
    anchored=False
    for i in revenue_anchors:
        if re.search(r'adjusted|non.?gaap|pro\s+forma',lines[i],re.I):continue
        m=re.search(r'total\s+revenue\s+(?:was|were|of)\s+\$\s*(\d+(?:\.\d+)?)\s+million\b',lines[i],re.I)
        if not m:continue
        places=len(m[1].split('.')[1]) if '.' in m[1] else 0
        quantum=Decimal(1).scaleb(-places)
        anchored|=(rev[0]/1000).quantize(quantum,rounding=ROUND_HALF_UP)==Decimal(m[1])
    if not anchored:raise ValueError('Statement revenue does not reconcile with the saved narrative anchor.')
    def loc(i):return {'kind':'line','document':'earnings_release_99_1','line':i+1,'quote':lines[i],'filing':accession}
    evidence=[loc(i) for i in (start,unit[0],quarter[0],date_line)]
    def rec(key,value,row,end,col,units):
        return {'source_id':key,'kind':'quarter_fact','value':numeric(value),
            **{k:v for k,v in loc(row).items() if k!='kind'},'period_start':None,
            'period_end':end.isoformat(),'duration':None,'start_basis':'First-quarter end date as stated; start not inferred.',
            'unit':units,'column':col,'period_evidence':deepcopy(evidence),
            'basis':'GAAP as reported; not adjusted.'+(' Unaudited.' if any(re.search(r'unaudited',s,re.I) for s in header) else '')}
    a=rec(QUARTER_IDS[0],rev[0],revenue_line,current,0,'USD thousands')
    b=rec(QUARTER_IDS[1],rev[1],revenue_line,prior,1,'USD thousands')
    e=rec(QUARTER_IDS[2],eps[0],eps_rows[0],current,0,'USD/share')
    value,calc=arithmetic('(a / b - 1) * 100',[{'name':'a','value':a['value']},{'name':'b','value':b['value']}])
    g={'source_id':QUARTER_IDS[3],'kind':'ratio','value':value,'quote':'Comparable prior-year quarter revenue growth: '+calc,
       'arithmetic':calc,'inputs':[deepcopy(a),deepcopy(b)],'period_end':current.isoformat()}
    return {r['source_id']:r for r in (a,b,e,g)}


def date_value(text):
    for pattern in ('%B %d, %Y','%b %d, %Y'):
        try: return datetime.strptime(text,pattern).date()
        except ValueError: pass
    raise ValueError('Unrecognized explicit quarter date.')


def shared_month_quarter(lines, revenue_line, eps_anchors, accession):
    """Read a two-year income table with a shared month/day and % change column.

    This intentionally supports only an unambiguous, anchored GAAP layout.
    The original narrative must independently state the current quarter end and
    diluted EPS. No filing text is changed or inferred from a different period.
    """
    statement = max((i for i in range(revenue_line) if STATEMENT.search(lines[i])), default=-1)
    if (statement < 0 or revenue_line-statement>30 or
            re.search(r'adjusted|non.?gaap|pro\s+forma|supplemental',
                      ' '.join(lines[max(0,statement-1):revenue_line]), re.I)):
        raise ValueError('No unadjusted consolidated income statement.')
    headers = lines[statement:revenue_line]
    unit = [statement+i for i,s in enumerate(headers) if re.search(r'in\s+thousands.*except\s+per\s+share',s,re.I)]
    periods = [(statement+i,re.search(r'three\s+months\s+ended\s+([A-Za-z]+)\s+(\d{1,2})',s,re.I))
               for i,s in enumerate(headers)]
    periods = [(i,m) for i,m in periods if m]
    years = []
    for i,s in enumerate(headers):
        cells=[cell.strip() for cell in s.split('|') if cell.strip()]
        if len(cells)==3 and all(re.fullmatch(r'20\d{2}',cell) for cell in cells[:2]) and re.fullmatch(r'%\s*change',cells[2],re.I):
            years.append((statement+i,cells[:2]))
    if len(unit)!=1 or len(periods)!=1 or len(years)!=1 or len(years[0][1])!=2:
        raise ValueError('Shared-date quarter headers or units are ambiguous.')
    period_line, match = periods[0]; year_line, yy = years[0]
    current=date_value(f'{match[1]} {match[2]}, {yy[0]}')
    prior=date_value(f'{match[1]} {match[2]}, {yy[1]}')
    if not 350 <= (current-prior).days <= 380:
        raise ValueError('Shared-date columns are not comparable prior-year quarters.')
    narrative=[i for i in eps_anchors if re.search(
        rf'three\s+months\s+ended\s+{re.escape(match[1])}\s+{match[2]},\s*{yy[0]}',lines[i],re.I)]
    if len(narrative)!=1: raise ValueError('Quarter end is not independently stated in the anchored release narrative.')
    if re.search(r'adjusted|non.?gaap|pro\s+forma',lines[narrative[0]],re.I):
        raise ValueError('GAAP EPS anchor is mixed with adjusted or pro forma results.')
    stop=next((i for i in range(revenue_line+1,len(lines)) if re.search(
        r'consolidated\s+(?:balance\s+sheets?|statements?)|non.?gaap|pro\s+forma|reconciliation',lines[i],re.I)),len(lines))
    if any(re.match(r'^\s*(?:total|net|other)\s+revenues?\s*\|',s,re.I) for s in lines[statement:stop]):
        raise ValueError('A separate revenue row makes the alternate label ambiguous.')
    eps_lines=[i for i in range(revenue_line+1,stop) if re.match(
        r'^\s*diluted\s+net\s+(?:income|earnings)\s+per\s+(?:common\s+)?share\s*\|',lines[i],re.I)]
    if len(eps_lines)!=1: raise ValueError('No unique GAAP diluted EPS row.')
    eps_line=eps_lines[0]
    revenue, eps = values(lines[revenue_line]), values(lines[eps_line])
    if len(revenue)!=3 or len(eps) not in (2,3) or revenue[1]<=0:
        raise ValueError('Expected two values and one change column.')
    if abs((revenue[0]/revenue[1]-1)*100-revenue[2])>Decimal('0.11'):
        raise ValueError('Revenue change column does not reconcile to its amounts.')
    quoted=re.search(r'diluted\s+earnings\s+per\s+share.*?\$\s*(\d+(?:\.\d+)?)\s+compared\s+to\s+\$\s*(\d+(?:\.\d+)?)',lines[narrative[0]],re.I)
    if not quoted or [Decimal(quoted[1]),Decimal(quoted[2])] != eps[:2]:
        raise ValueError('Diluted EPS does not reconcile with the anchored GAAP narrative.')
    def loc(i):
        return {'kind':'line','document':'earnings_release_99_1','line':i+1,'quote':lines[i],'filing':accession}
    evidence=[loc(i) for i in (statement,unit[0],period_line,year_line,narrative[0])]
    def record(key, val, idx, period, column, measurement):
        return {'source_id':key,'kind':'quarter_fact','value':numeric(val),
                **{k:v for k,v in loc(idx).items() if k!='kind'},'period_start':None,
                'period_end':period.isoformat(),'duration':'3 months',
                'start_basis':'Start date not stated; retain the explicit duration and end date.',
                'unit':measurement,'column':column,'period_evidence':deepcopy(evidence),
                'basis':'GAAP as reported; not adjusted.' +
                        (' Unaudited.' if any(re.search(r'unaudited',s,re.I) for s in headers) else '')}
    a=record(QUARTER_IDS[0],revenue[0],revenue_line,current,0,'USD thousands')
    b=record(QUARTER_IDS[1],revenue[1],revenue_line,prior,1,'USD thousands')
    e=record(QUARTER_IDS[2],eps[0],eps_line,current,0,'USD/share')
    val,calc=arithmetic('(a / b - 1) * 100',[{'name':'a','value':a['value']},{'name':'b','value':b['value']}])
    g={'source_id':QUARTER_IDS[3],'kind':'ratio','value':val,'quote':'Comparable prior-year quarter revenue growth: '+calc,
       'arithmetic':calc,'inputs':[deepcopy(a),deepcopy(b)],'period_end':current.isoformat()}
    return {r['source_id']:r for r in (a,b,e,g)}


def sequential_quarters(lines, anchors, accession):
    """GAAP table with current, previous and prior-year quarters and two YTD columns."""
    starts=[i for i,line in enumerate(lines) if STATEMENT.search(line) and not re.search(r'non.?gaap|adjusted|pro\s+forma',line,re.I)]
    choices=[]
    for start in starts:
        block=lines[start:start+12]
        for j,line in enumerate(block):
            if re.match(r'^\s*net\s+revenue\s*\|',line,re.I): choices.append((start,start+j))
    if len(choices)!=1: raise ValueError('No unique GAAP statement net revenue.')
    start,row=choices[0]; head=lines[start:row]
    if re.search(r'non.?gaap|adjusted|pro\s+forma',' '.join(head),re.I): raise ValueError('Adjusted header.')
    units=[start+i for i,x in enumerate(head) if re.search(r'in\s+millions,?\s+except\s+per\s+share',x,re.I)]
    groups=[start+i for i,x in enumerate(head) if re.search(r'three\s+months\s+ended',x,re.I) and re.search(r'nine\s+months\s+ended',x,re.I)]
    dates=[(start+i,DATES.findall(x)) for i,x in enumerate(head) if len(DATES.findall(x))==5]
    if len(units)!=1 or len(groups)!=1 or len(dates)!=1: raise ValueError('Ambiguous statement headers.')
    date_line, raw=dates[0]; ds=[date_value(x) for x in raw]
    if not (ds[0]>ds[1]>ds[2] and 350 <= (ds[0]-ds[2]).days <= 380 and ds[3]==ds[0] and ds[4]==ds[2]):
        raise ValueError('Cannot distinguish sequential and comparable quarter columns.')
    stop=next((i for i in range(row+1,len(lines)) if re.search(r'consolidated\s+(?:balance\s+sheets?|statements?)|non.?gaap|reconciliation',lines[i],re.I)),len(lines))
    eps_rows=[i for i in range(row+1,stop) if re.match(r'^\s*net\s+income\s+per\s+share\s*[—–-]\s*diluted\s*\|',lines[i],re.I)]
    if len(eps_rows)!=1: raise ValueError('No unique diluted GAAP EPS.')
    rev=values(lines[row]);eps=values(lines[eps_rows[0]])
    if len(rev)!=5 or len(eps)!=5 or rev[2]<=0: raise ValueError('Incomplete statement cells.')
    # A separately saved revenue-trend anchor must match all three quarter amounts.
    if not any(re.match(r'^\s*total\s+net\s+revenue\s*\|',lines[i],re.I) and values(lines[i])[:3]==rev[:3] for i in anchors):
        raise ValueError('Revenue trend does not confirm statement columns.')
    def loc(i):return {'kind':'line','document':'earnings_release_99_1','line':i+1,'quote':lines[i],'filing':accession}
    ev=[loc(i) for i in (start,units[0],groups[0],date_line)]
    def rec(key,value,index,col,unit):
        return {'source_id':key,'kind':'quarter_fact','value':numeric(value),
                **{k:v for k,v in loc(index).items() if k!='kind'},'period_start':None,
                'period_end':ds[col].isoformat(),'duration':'3 months',
                'start_basis':'Start date not stated; retain explicit duration and end date.',
                'unit':unit,'column':col,'period_evidence':deepcopy(ev),
                'basis':'GAAP as reported; not adjusted.'}
    a=rec(QUARTER_IDS[0],rev[0],row,0,'USD millions')
    b=rec(QUARTER_IDS[1],rev[2],row,2,'USD millions')
    e=rec(QUARTER_IDS[2],eps[0],eps_rows[0],0,'USD/share')
    val,calc=arithmetic('(a / b - 1) * 100',[{'name':'a','value':a['value']},{'name':'b','value':b['value']}])
    g={'source_id':QUARTER_IDS[3],'kind':'ratio','value':val,'quote':'Comparable prior-year quarter revenue growth: '+calc,
       'arithmetic':calc,'inputs':[deepcopy(a),deepcopy(b)],'period_end':ds[0].isoformat()}
    return {r['source_id']:r for r in (a,b,e,g)}


def quarter_records(text, matches, accession, currency='USD'):
    records={key:{'source_id':key,'kind':'missing','value':None,
                  'quote':'Quarter evidence unavailable.'} for key in QUARTER_IDS}
    lines=text.splitlines()
    def original_anchor(entry):
        index=int(entry['line'])-1
        if not 0<=index<len(lines) or entry['text']!=lines[index]:
            raise ValueError('Saved Step 6 anchor does not match the original release line.')
        return index
    def location(index):
        return {'kind':'line','document':'earnings_release_99_1','line':index+1,
                'quote':lines[index],'filing':accession}
    try:
        if currency!='USD': raise ValueError('Quarter currency cannot be established as USD.')
        anchors=[original_anchor(e) for e in matches.get('revenue',[])]
        candidates={i for a in anchors for i in range(max(0,a-5),min(len(lines),a+6))
                    if re.match(r'^\s*total\s+revenues?\s*\|',lines[i],re.I)}
        if len(candidates)!=1:
            alternative=[i for i in anchors if re.match(r'^\s*total\s+service\s+revenues?\s+and\s+vehicle\s+sales\s*\|',lines[i],re.I)]
            if not candidates and len(alternative)==1:
                eps_anchors=[original_anchor(e) for e in matches.get('diluted_eps',[])]
                return shared_month_quarter(lines,alternative[0],eps_anchors,accession)
            if not candidates:
                eps_anchors=[original_anchor(e) for e in matches.get('diluted_eps',[])]
                if any(re.match(r'^\s*total\s+net\s+revenue\s*\|',lines[i],re.I) for i in anchors):
                    return sequential_quarters(lines,anchors,accession)
                return slash_quarter(lines,anchors,eps_anchors,accession)
            raise ValueError('No unique total-revenue row beside the saved Step 6 anchor.')
        revenue_line=candidates.pop()
        statement=max((i for i in range(revenue_line) if STATEMENT.search(lines[i])),default=-1)
        if statement<0: raise ValueError('No identifiable consolidated income statement.')
        if re.search(r'non.?GAAP|adjusted', ' '.join(lines[max(0,statement-1):statement+2]),re.I):
            raise ValueError('Adjusted/non-GAAP table cannot supply the GAAP quarter.')
        unit_line=max((i for i in range(statement,revenue_line)
                       if re.search(r'(?:dollars?|USD)\s+in\s+(?:millions|thousands)',lines[i],re.I)
                       and re.search(r'except.*per.share',lines[i],re.I)),default=-1)
        duration_line=max((i for i in range(statement,revenue_line) if DURATION.search(lines[i])),default=-1)
        date_line=max((i for i in range(statement,revenue_line) if len(DATES.findall(lines[i]))>=2),default=-1)
        if min(unit_line,duration_line,date_line)<0: raise ValueError('Quarter units, duration or dates are not explicit.')
        durations=[(int(m[1]) if m[1].isdigit() else WORDS[m[1].lower()],m[2].lower().rstrip('s'))
                   for m in DURATION.finditer(lines[duration_line])]
        dates=[date_value(d) for d in DATES.findall(lines[date_line])]
        quarter_groups=[i for i,(n,u) in enumerate(durations) if (u=='month' and n==3) or (u=='week' and 12<=n<=17)]
        if len(quarter_groups)!=1 or len(dates)!=2*len(durations):
            raise ValueError('Cannot map one comparable quarter pair separately from annual/YTD columns.')
        column=quarter_groups[0]*2; current,prior=dates[column:column+2]
        if not 350<=(current-prior).days<=380: raise ValueError('Dates are not comparable prior-year quarters.')
        n,unit=durations[quarter_groups[0]]; duration=f'{n} {unit}s'
        scale=re.search(r'\bin\s+(millions|thousands)\b',lines[unit_line],re.I)[1].lower()
        amounts=values(lines[revenue_line])
        if len(amounts)!=len(dates): raise ValueError('Revenue cells do not match explicit period columns.')
        headers=[location(i) for i in (statement,unit_line,duration_line,date_line)]
        def record(key,value,index,period,measurement):
            start=(period-timedelta(days=n*7-1)).isoformat() if unit=='week' else None
            return {'source_id':key,'kind':'quarter_fact','value':numeric(value),
                    **{k:v for k,v in location(index).items() if k!='kind'},
                    'period_start':start,'period_end':period.isoformat(),'duration':duration,
                    'start_basis':'Derived inclusively from the explicitly stated week count and end date.' if start else 'Start date not stated; retain the explicit duration and end date.',
                    'unit':measurement,'column':column if period==current else column+1,
                    'period_evidence':deepcopy(headers),'basis':'GAAP as reported; not adjusted.'+
                    (' Unaudited.' if re.search(r'unaudited',lines[unit_line],re.I) else '')}
        a=record(QUARTER_IDS[0],amounts[column],revenue_line,current,'USD '+scale)
        b=record(QUARTER_IDS[1],amounts[column+1],revenue_line,prior,'USD '+scale)
        records[a['source_id']]=a;records[b['source_id']]=b
        if amounts[column+1]>0:
            operands=[{'name':'a','value':a['value']},{'name':'b','value':b['value']}]
            value,calculation=arithmetic('(a / b - 1) * 100',operands)
            records[QUARTER_IDS[3]]={'source_id':QUARTER_IDS[3],'kind':'ratio','value':value,
                'quote':'Comparable prior-year quarter revenue growth: '+calculation,
                'arithmetic':calculation,'inputs':[deepcopy(a),deepcopy(b)],'period_end':current.isoformat()}
        else: records[QUARTER_IDS[3]]['quote']='Quarter growth unavailable: prior-quarter revenue must be positive.'
        eps_anchors=[original_anchor(e) for e in matches.get('diluted_eps',[])]
        if not eps_anchors: raise ValueError('No saved Step 6 diluted-EPS evidence.')
        eps_candidates=[]
        for i in range(revenue_line+1,len(lines)):
            if re.search(r'shares\s+(?:used|outstanding)|consolidated\s+balance',lines[i],re.I): break
            if re.match(r'^\s*(?:Diluted|Assuming dilution)\s*\|',lines[i],re.I):
                if not re.search(r'(?:income|earnings)\s+per\s+(?:common\s+)?share',' '.join(lines[max(statement,i-5):i]),re.I): continue
                if re.search(r'adjusted|non.?GAAP',' '.join(lines[max(statement,i-5):i+1]),re.I): continue
                eps_candidates.append(i)
        if len(eps_candidates)!=1: raise ValueError('No unique GAAP diluted EPS row, distinct from diluted share counts.')
        eps_line=eps_candidates[0]; eps=values(lines[eps_line])
        supported=any(abs(eps_line-i)<=5 for i in eps_anchors)
        if not supported:
            for i in eps_anchors:
                match=re.search(r'\bquarter\b.*?(\(?[-−]?\$?\s*\d[\d,]*(?:\.\d+)?\)?)\s+per\s+diluted\s+share',lines[i],re.I)
                if not match: continue
                prefix=lines[i][match.start():match.start(1)]
                if re.search(r'fiscal\s+year|full.year|annual|adjusted|non.?GAAP|compared|last\s+year',prefix,re.I): continue
                token=match[1].replace('$','').replace(',','').replace('−','-').strip()
                value=Decimal('-'+token[1:-1] if token.startswith('(') else token)
                supported |= len(eps)==len(dates) and value==eps[column]
        if len(eps)!=len(dates) or not supported:
            raise ValueError('GAAP quarter EPS does not reconcile to saved Step 6 evidence.')
        records[QUARTER_IDS[2]]=record(QUARTER_IDS[2],eps[column],eps_line,current,'USD/share')
        records[QUARTER_IDS[2]]['period_evidence'].extend(location(i) for i in eps_anchors if i!=eps_line)
    except (ValueError,KeyError,IndexError,TypeError,InvalidOperation) as exc:
        for item in records.values():
            if item['kind']=='missing': item['quote']='Quarter evidence unavailable: '+str(exc)
    return records
