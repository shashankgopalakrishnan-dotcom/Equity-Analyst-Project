"""Per-number periods from original filing columns or explicit text, never run FY.

Unknown formats return unresolved evidence. Column offsets disambiguate repeated
values; year-only columns require an explicit fiscal-calendar mapping in the text.
"""
from datetime import datetime,timedelta
from decimal import Decimal
import re
from quote_matching import paired_year_sentences

TOKEN=re.compile(r'(?<!\w)[-−]?\$?\d[\d,]*(?:\.\d+)?%?')
DATE=re.compile(r'\b(?:[A-Z][a-z]+\s+\d{1,2},\s+\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4})\b')
YEAR=re.compile(r'\b(?:19|20)\d{2}\b')
WORDS={'three':3,'six':6,'nine':9,'twelve':12,'thirteen':13,'fourteen':14,'sixteen':16,'seventeen':17}
DURATION=re.compile(r'\b(\d+|'+ '|'.join(WORDS)+r')[\s-]+(weeks?|months?)(?:\s+ended)?\b',re.I)


def amount(text):
    text=text.strip().replace(',','').replace('$','').replace('%','').replace('−','-')
    return Decimal(text)


def token_amount(match,text):
    value=amount(match[0])
    if text[:match.start()].rstrip().endswith('(') and text[match.end():].lstrip().startswith(')'):
        return -abs(value)
    return value


def date_value(text):
    for fmt in ('%B %d, %Y','%b %d, %Y','%Y-%m-%d','%m/%d/%Y','%m/%d/%y'):
        try:return datetime.strptime(text,fmt).date()
        except ValueError:pass
    raise ValueError('Unrecognized date')


def unresolved(reason,method='unknown'):
    return {'status':'unresolved','method':method,'reason':reason,'period_start':None,'period_end':None}


def period(end,n=None,unit=None):
    return {'period_end':end.isoformat(),
            'period_start':(end-timedelta(days=n*7-1)).isoformat() if unit=='week' else None,
            'duration':f'{n} {unit}s' if n else None}


def compact_offsets(text):
    """Presentation matching with original character offsets for numeric tokens."""
    chars=[];positions=[]
    for match in re.finditer(r'\s+|\S',text):
        part=match[0]
        if part.isspace():
            if match.start()>0 and match.end()<len(text) and text[match.start()-1].isdigit() and text[match.end()].isdigit():
                chars.append('\u241f');positions.append(match.start())
            continue
        chars.append(part.translate(str.maketrans({'\u2010':'-','\u2011':'-','\ufe63':'-','\uff0d':'-'})))
        positions.append(match.start())
    return ''.join(chars),positions


def quote_token_span(original,quote,start,end):
    hay,positions=compact_offsets(original);needle,qpos=compact_offsets(quote)
    found=[m.start() for m in re.finditer(re.escape(needle),hay)] if needle else []
    if len(found)!=1:return None
    indexes=[i for i,p in enumerate(qpos) if start<=p<end]
    if not indexes:return None
    return [positions[found[0]+indexes[0]],positions[found[0]+indexes[-1]]+1]


def prose_clause(text,token):
    boundaries=list(re.finditer(r';|\.(?=\s+[A-Z])|\b(?:and|compared\s+(?:to|with)|versus|vs)\b\.?',text,re.I))
    left=max([m.end() for m in boundaries if m.end()<=token.start()]+[0])
    right=min([m.start() for m in boundaries if m.start()>=token.end()]+[len(text)])
    return text[left:right]


class PeriodResolver:
    def __init__(self,texts):
        self.lines={name:text.splitlines() for name,text in texts.items()}
        self.calendars={}
        for document,lines in self.lines.items():
            mappings={}
            for index,line in enumerate(lines):
                # Explicit month/day shared by a series of fiscal-year labels.
                # Only accept a self-contained heading, not ordinary prose.
                header=re.fullmatch(r'\s*Comparison\s+of\s+Fiscal\s+Years\s+ended\s+'
                    r'([A-Za-z]+)\s+(\d{1,2}),\s*((?:19|20)\d{2}(?:\s*,?\s*(?:and\s+)?(?:19|20)\d{2})+)\s*',line,re.I)
                if header:
                    for label in YEAR.findall(header[3])[:1]:
                        try: end=date_value(f'{header[1]} {header[2]}, {label}')
                        except ValueError: continue
                        entry=period(end);entry['evidence']=[index+1]
                        mappings.setdefault(label,[]).append(entry)
                # Some annual filings explicitly define each fiscal label next
                # to its own actual end date. Never extrapolate a date to other years.
                declared=re.search(r'periods\s+presented\s+in\s+our\s+financial\s+statements\s+are\s+the\s+fiscal\s+years\s+ended\s+([^.;]+)',line,re.I)
                if declared:
                    pairs=list(re.finditer(r'('+DATE.pattern+r')\s*\(\s*[“"\']?((?:19|20)\d{2})[”"\']?\s*\)',declared[1]))
                    if len(pairs)>=2 and len({m[2] for m in pairs})==len(pairs):
                        for pair in pairs:
                            try: end=date_value(pair[1])
                            except ValueError: continue
                            entry=period(end);entry['evidence']=[index+1]
                            mappings.setdefault(pair[2],[]).append(entry)
                match=re.search(r'References\s+to\s+(.+?)\s+relate\s+to\s+(?:the\s+)?(?:(\d+)[- ]week\s+)?fiscal\s+years?\s+ended\s+(.+?)(?:\.|$)',line,re.I)
                if not match:continue
                labels=YEAR.findall(match[1]);dates=DATE.findall(match[3])
                if len(labels)!=len(dates) or not labels:continue
                try:ends=[date_value(d) for d in dates]
                except ValueError:continue
                for label,end in zip(labels,ends):
                    entry=period(end,int(match[2]) if match[2] else None,'week' if match[2] else None)
                    entry['evidence']=[index+1]
                    mappings.setdefault(label,[]).append(entry)
            self.calendars[document]={year:rows[0] for year,rows in mappings.items()
                if len({(r['period_start'],r['period_end'],r['duration']) for r in rows})==1}

    def line(self,document,line):
        lines=self.lines.get(document,[])
        return lines[line-1] if 1<=line<=len(lines) else ''

    def claim_period(self,document,text,value,span=None):
        candidates=[m for m in TOKEN.finditer(text) if token_amount(m,text)==amount(str(value))]
        if span is not None:candidates=[m for m in candidates if list(m.span())==list(span)]
        scoped=prose_clause(text,candidates[0]) if len(candidates)==1 else text
        explicit=bool(DATE.search(scoped) or re.search(r'\b(?:FY|fiscal(?:\s+year)?|in|during|ended)\s+(?:19|20)\d{2}\b',scoped,re.I))
        try:
            result=(self.text_period(document,1,candidates[0],text=text) if len(candidates)==1 else
                    unresolved('Claim has no unique numerical occurrence.','text'))
        except ValueError:result=unresolved('Claim contains an invalid period date.','text')
        return {**result,'explicit_period':explicit}

    def bind(self,document,line,value,span=None,column=None):
        text=self.line(document,line)
        if not text:return unresolved('Original cited line is unavailable.')
        value=amount(str(value))
        tokens=[m for m in TOKEN.finditer(text) if token_amount(m,text)==value]
        if span is not None:
            tokens=[m for m in tokens if list(m.span())==list(span)]
            if len(tokens)!=1:return unresolved('Numeric offset does not identify the stated original value.')
        cells=[]
        for cell in re.finditer(r'(?:^|\|)([^|]*)',text):
            if cell.start()==0:continue # Row label is not a data column.
            body=cell[1].strip()
            if re.fullmatch(r'\(?[-−]?\$?\s*\d[\d,]*(?:\.\d+)?\s*%?\)?',body):
                match=TOKEN.search(cell[1])
                if match:cells.append((cell.start(1)+match.start(),cell.start(1)+match.end()))
        if cells:
            matches=[i for i,s in enumerate(cells) if any(list(m.span())==list(s) for m in tokens)]
            if column is not None:matches=[i for i in matches if i==column]
            if len(matches)!=1:return unresolved('Value occurs in more than one table column or disagrees with its column.','table')
            try:return self.table_period(document,line,len(cells),matches[0],cells[matches[0]])
            except ValueError:return unresolved('Original period heading contains an invalid date.','table')
        if len(tokens)!=1:return unresolved('No unique original occurrence establishes a prose period.','text')
        try:return self.text_period(document,line,tokens[0])
        except ValueError:return unresolved('Original prose contains an invalid period date.','text')

    def table_period(self,document,line,count,column,span):
        lines=self.lines[document];header=None
        for index in range(line-2,max(-1,line-82),-1):
            text=lines[index]
            if '|' not in text:continue
            cells=[c.strip() for c in text.split('|') if c.strip()]
            if (len(cells)==3 and all(DATE.fullmatch(c) for c in cells[:2])
                    and re.fullmatch(r'(?:percentage|%)\s*change',cells[2],re.I)):
                if count!=3 or column>=2:
                    return unresolved('Change column has no standalone period.','table')
                earlier=next((j for j in range(index-1,max(-1,index-4),-1)
                              if lines[j].replace('|','').strip()),None)
                if earlier is None or not re.search(r'\bfirst\s+quarter\s+ended\b',lines[earlier],re.I):
                    return unresolved('Dates lack an explicit first-quarter heading.','table')
                dates=[date_value(c) for c in cells[:2]]
                if not 350<=(dates[0]-dates[1]).days<=380:
                    return unresolved('Dates do not identify comparable fiscal quarters.','table')
                return {'status':'resolved','method':'table',**period(dates[column]),
                        'column':column,'number_span':list(span),'evidence':[earlier+1,index+1]}
            # A common income statement uses one shared month/day heading and
            # two year columns followed by a percentage-change column. The
            # percentage is not a third reporting period.
            if (len(cells)==3 and all(YEAR.fullmatch(c) for c in cells[:2])
                    and re.fullmatch(r'%\s*change',cells[2],re.I)):
                if count!=3 or column>=2:
                    return unresolved('Percentage change column has no standalone period.','table')
                heading=None
                for j in range(index-1,max(-1,index-4),-1):
                    heading=re.search(r'three\s+months\s+ended\s+([A-Za-z]+)\s+(\d{1,2})\s*,?',lines[j],re.I)
                    if heading: break
                    if lines[j].replace('|','').strip(): break
                if not heading:
                    return unresolved('Year columns have no shared quarter-end month and day.','table')
                dates=[date_value(f'{heading[1]} {heading[2]}, {year}') for year in cells[:2]]
                if not 350 <= (dates[0]-dates[1]).days <= 380:
                    return unresolved('Year columns are not comparable prior-year periods.','table')
                return {'status':'resolved','method':'table',**period(dates[column],3,'month'),
                        'column':column,'number_span':list(span),'evidence':[j+1,index+1]}
            if any(re.fullmatch(r'(?:current|prior|previous|comparative|latest)(?:\s+(?:year|period|quarter))?',c,re.I) for c in cells):
                return unresolved('Relative period labels do not establish absolute dates.','table')
            full=[DATE.fullmatch(c) for c in cells]
            years=[YEAR.fullmatch(c) for c in cells]
            if cells and (all(full) or all(years)):
                # A closer heading with a different shape blocks use of an older table.
                if len(cells)!=count:return unresolved('Period heading does not match the number of data columns.','table')
                header=(index,cells,all(full));break
        if header is None:return unresolved('No explicit matching period heading was found.','table')
        index,cells,full=header
        for earlier in range(index-1,max(-1,index-5),-1):
            prior=lines[earlier]
            if not prior.strip() or not prior.replace('|','').strip():continue
            previous=[c.strip() for c in prior.split('|') if c.strip()]
            prior_dates=bool(previous) and all(DATE.fullmatch(c) for c in previous)
            prior_years=bool(previous) and all(YEAR.fullmatch(c) for c in previous)
            if not (prior_dates or prior_years):break
            if len(previous)!=count:return unresolved('Adjacent period headings disagree on column count.','table')
            if full==prior_dates and cells!=previous:
                return unresolved('Adjacent period headings give conflicting periods.','table')
            if full and prior_years:
                for date,label in zip(cells,previous):
                    known=self.calendars[document].get(label)
                    if known and known['period_end']!=date_value(date).isoformat():
                        return unresolved('Date columns conflict with the stated fiscal calendar.','table')
        evidence=[index+1]
        if not full:
            entry=self.calendars[document].get(cells[column])
            if not entry:return unresolved('Year column has no unambiguous explicit fiscal-end mapping.','table')
            result={k:v for k,v in entry.items() if k!='evidence'};evidence+=entry['evidence']
            # A fiscal-end mapping cannot silently turn a quarter's year label
            # into the annual end date. Require agreement with stated durations.
            for j in range(index-1,max(-1,index-9),-1):
                found=list(DURATION.finditer(lines[j]))
                if found:
                    spans=[(int(m[1]) if m[1].isdigit() else WORDS[m[1].lower()],m[2].lower().rstrip('s')) for m in found]
                    if len(spans)==1:n,unit=spans[0]
                    elif len(spans)==count:n,unit=spans[column]
                    elif count==2*len(spans) and all(cells[i:i+2]==cells[:2] for i in range(0,count,2)):
                        n,unit=spans[column//2]
                    else:return unresolved('Year columns cannot be mapped to stated durations.','table')
                    if result['duration']!=f'{n} {unit}s':
                        return unresolved('A subannual year column has no explicit end date.','table')
                    evidence.append(j+1);break
                if re.search(r'quarters?\s+ended',lines[j],re.I):
                    return unresolved('Quarter year column has no explicit end date.','table')
                if re.search(r'years?\s+ended',lines[j],re.I):break
        else:
            dates=[date_value(c) for c in cells]
            durations=[];duration_line=None
            for j in range(index-1,max(-1,index-9),-1):
                found=list(DURATION.finditer(lines[j]))
                if found:
                    durations=[(int(m[1]) if m[1].isdigit() else WORDS[m[1].lower()],m[2].lower().rstrip('s')) for m in found]
                    duration_line=j+1;break
                if re.search(r'years?\s+ended',lines[j],re.I):break
            n=unit=None
            if len(durations)==1:n,unit=durations[0]
            elif len(durations)==count:n,unit=durations[column]
            elif len(durations)>1 and count==2*len(durations) and all(dates[i:i+2]==dates[:2] for i in range(0,count,2)):
                n,unit=durations[column//2]
            elif (count==5 and len(durations)==2 and durations==[(3,'month'),(9,'month')]
                  and dates[0]>dates[1]>dates[2] and 350 <= (dates[0]-dates[2]).days <= 380
                  and dates[3]==dates[0] and dates[4]==dates[2]):
                # Three sequential quarter columns followed by current/prior YTD.
                n,unit=durations[0 if column<3 else 1]
            elif durations or len(set(dates))!=len(dates):
                return unresolved('Repeated/mixed date columns lack an unambiguous duration mapping.','table')
            result=period(dates[column],n,unit)
            if duration_line:evidence.append(duration_line)
        return {'status':'resolved','method':'table',**result,'column':column,
                'number_span':list(span),'evidence':sorted(set(evidence))}

    def highlights_period(self,document,line,token):
        # A heading governs only its contiguous bullet list. Never search past
        # another section, blank line, or prose paragraph for a convenient FY.
        lines=self.lines.get(document,[])
        if not self.line(document,line).lstrip().startswith('•'):return None
        for index in range(line-2,-1,-1):
            prior=lines[index]
            if prior.lstrip().startswith('•'):continue
            heading=re.fullmatch(r'Highlights for ((?:19|20)\d{2}) include:',prior.strip())
            if not heading:return None
            entry=self.calendars.get(document,{}).get(heading[1])
            if not entry:return unresolved('Highlights fiscal year lacks an explicit calendar.','highlights heading')
            return {'status':'resolved','method':'highlights heading',
                **{k:v for k,v in entry.items() if k!='evidence'},
                'number_span':list(token.span()),'evidence':sorted(set([line,index+1]+entry['evidence']))}
        return None

    def text_period(self,document,line,token,text=None):
        original_text=text is None
        text=self.line(document,line) if text is None else text
        # Explicit ordered percentages and ordered fiscal years, tied by the
        # word "respectively"; never infer a missing fiscal-year calendar.
        paired=re.compile(r'(?P<values>\d+(?:\.\d+)?\s*%(?:\s*,\s*(?:and\s+)?\d+(?:\.\d+)?\s*%)+)'
            r'[^.%;]{0,220}?\bduring\s+fiscal\s+(?P<years>(?:19|20)\d{2}(?:\s*,\s*(?:and\s+)?(?:19|20)\d{2})+)'
            r'\s*,?\s*respectively\b',re.I)
        for item in paired.finditer(text):
            vals=list(TOKEN.finditer(text,item.start('values'),item.end('values')))
            yrs=list(YEAR.finditer(text,item.start('years'),item.end('years')))
            if len(vals)!=len(yrs):continue
            for position,year in enumerate(yrs):
                if token.span() not in (vals[position].span(),year.span()):continue
                entry=self.calendars.get(document,{}).get(year[0])
                if not entry:return unresolved('Paired fiscal year lacks an explicit fiscal calendar.','paired percentages')
                return {'status':'resolved','method':'paired percentages',
                        **{k:v for k,v in entry.items() if k!='evidence'},
                        'number_span':list(token.span()),'evidence':sorted(set([line]+entry['evidence']))}
        for paired in paired_year_sentences(text):
            for name in ('shares','price','total'):
                for index in (1,2):
                    if token.span()!=paired.span(name+str(index)):continue
                    entry=self.calendars.get(document,{}).get(paired['year'+str(index)])
                    if not entry:return unresolved('Paired fiscal year lacks an explicit fiscal calendar.','paired fiscal years')
                    unit={'shares':'shares','price':'USD/share'}.get(name)
                    unit_evidence=[]
                    if name=='total':
                        # Only a governing Item heading may establish the scale;
                        # do not borrow a nearby unrelated table's units.
                        for j in range(line-2,-1,-1):
                            heading=self.lines[document][j]
                            if re.match(r'^Item\s+\d+\b',heading,re.I):
                                if re.search(r'amounts in millions, except per share, share,',heading,re.I):
                                    unit='USD millions';unit_evidence=[j+1]
                                break
                        if not unit:return unresolved('Paired monetary total has no governing unit declaration.','paired fiscal years')
                    return {'status':'resolved','method':'paired fiscal years',
                        **{k:v for k,v in entry.items() if k!='evidence'},'unit':unit,
                        'number_span':list(token.span()),'evidence':sorted(set([line]+entry['evidence']+unit_evidence))}
        # Two percentage inputs followed by two explicit fiscal years form an
        # ordered pair. Resolve them before splitting comparison clauses.
        parallel=re.compile(r'(?P<first>\d+(?:\.\d+)?)\s*%\s+and\s+'
            r'(?P<second>\d+(?:\.\d+)?)\s*%\s+of\s+[^.;%]*?'
            r'\b(?:during|in)\s+(?P<year1>(?:19|20)\d{2})\s+and\s+'
            r'(?P<year2>(?:19|20)\d{2})\b',re.I)
        for match in parallel.finditer(text):
            for name,year in (('first','year1'),('second','year2')):
                if token.start()!=match.start(name):continue
                entry=self.calendars.get(document,{}).get(match[year])
                if not entry:return unresolved('Paired fiscal year lacks an explicit fiscal calendar.','parallel percentages')
                return {'status':'resolved','method':'parallel percentages',
                    **{k:v for k,v in entry.items() if k!='evidence'},
                    'number_span':list(token.span()),'evidence':sorted(set([line]+entry['evidence']))}
        dates=list(DATE.finditer(text))
        for match in dates:
            if match.start()<=token.start()<match.end():
                return {'status':'resolved','method':'explicit date reference',**period(date_value(match[0])),
                        'number_span':list(token.span()),'evidence':[line]}
        # Explicit parallel quantities followed by corresponding dates, e.g.
        # warehouse counts at three stated dates. Do not apply to mixed prose.
        if len(dates)>1:
            prefix=text[:dates[0].start()]
            sentence=prefix.rfind('. ')
            start=max(sentence+2 if sentence>=0 else 0,prefix.rfind(';')+1)
            quantities=list(TOKEN.finditer(text,start,dates[0].start()))
            if (len(quantities)==len(dates) and re.search(r'\bat\s*$',prefix,re.I)
                    and any(m.span()==token.span() for m in quantities)):
                position=next(i for i,m in enumerate(quantities) if m.span()==token.span())
                return {'status':'resolved','method':'explicit parallel dates',**period(date_value(dates[position][0])),
                        'number_span':list(token.span()),'evidence':[line]}
        # Keep separately stated comparison clauses separate. More than one
        # fiscal year/date in the applicable clause is ambiguous, not current FY.
        clause=prose_clause(text,token);full=DATE.findall(clause)
        durations=list(DURATION.finditer(clause))
        if len(durations)>1:return unresolved('Applicable prose names multiple durations.','text')
        n=unit=None
        if durations:
            n=int(durations[0][1]) if durations[0][1].isdigit() else WORDS[durations[0][1].lower()]
            unit=durations[0][2].lower().rstrip('s')
        if len(full)==1:result=period(date_value(full[0]),n,unit)
        elif not full:
            years=set(YEAR.findall(clause))
            if not years and original_text and not durations:
                heading=self.highlights_period(document,line,token)
                if heading is not None:return heading
            if len(years)!=1:return unresolved('Applicable prose does not establish one explicit period.','text')
            entry=self.calendars[document].get(next(iter(years)))
            if not entry:return unresolved('Explicit prose year lacks a fiscal-end mapping.','text')
            if n is not None and entry['duration']!=f'{n} {unit}s':
                return unresolved('A subannual duration and fiscal year do not establish its end date.','text')
            result={k:v for k,v in entry.items() if k!='evidence'}
            return {'status':'resolved','method':'explicit fiscal year',**result,
                    'number_span':list(token.span()),'evidence':sorted(set([line]+entry['evidence']))}
        else:return unresolved('Applicable prose names multiple dates without a value mapping.','text')
        return {'status':'resolved','method':'explicit date',**result,'number_span':list(token.span()),'evidence':[line]}
