#!/usr/bin/env python3
"""Compute filing-to-next-close reactions from WRDS CRSP daily data."""
import argparse
import os
from pathlib import Path
import statistics
import pandas as pd
import pandas_market_calendars as mcal
from dotenv import load_dotenv
import wrds


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('ticker', help='Ticker label; caller must validate its PERMNO and dates')
    p.add_argument('filings', type=Path, help='CSV: accession, accepted_at (ISO with offset), sec_index')
    p.add_argument('--permno', type=int, required=True, help='Date-validated CRSP security identifier')
    p.add_argument('--output', type=Path, default=Path('reactions.csv'))
    args = p.parse_args()
    load_dotenv(Path(__file__).resolve().parents[2] / '.env')
    events = pd.read_csv(args.filings, dtype=str).sort_values('accepted_at')
    if events.empty or events['accession'].duplicated().any():
        raise ValueError('Filings are empty or duplicate.')
    times = []
    for value in events.accepted_at:
        t = pd.Timestamp(value)
        if t.tzinfo is None:
            raise ValueError('Every acceptance time must include a timezone offset.')
        times.append(t.tz_convert('UTC'))
    cal = mcal.get_calendar('NYSE')
    schedule = cal.schedule(start_date=min(times).date()-pd.Timedelta(days=10), end_date=max(times).date()+pd.Timedelta(days=10))
    selected = []
    for t in times:
        before = schedule[schedule.market_close < t]
        after = schedule[schedule.market_close > t]
        if before.empty or after.empty or (schedule.market_close == t).any():
            raise ValueError('Cannot determine strict before/after close for '+str(t))
        selected.append((before.index[-1].date(), after.index[0].date()))
    start = min(x[0] for x in selected); end = max(x[1] for x in selected)
    print('Connecting to WRDS. Use existing WRDS login or run this command in WRDS Jupyter.')
    username = os.getenv("WRDS_USERNAME")
    db = wrds.Connection(**({"wrds_username": username} if username else {}))
    try:
        frame = db.raw_sql('''SELECT permno, dlycaldt AS date, dlyprc AS prc,
          dlyfacprc AS cfacpr, dlyprcflg AS price_flag
          FROM crsp_a_stock.dsf_v2 WHERE permno=%(permno)s
          AND dlycaldt BETWEEN %(start)s AND %(end)s ORDER BY dlycaldt''',
          params={'permno':args.permno,'start':start,'end':end}, date_cols=['date'])
    finally:
        db.close()
    rows=[]
    for (_,event),t,(b,a) in zip(events.iterrows(),times,selected):
        vals=[]
        for day in (b,a):
            hits=frame[frame.date.dt.date == day]
            if len(hits)!=1:
                raise ValueError(f'{day}: expected one dated ticker/security match, found {len(hits)}')
            x=hits.iloc[0]
            if pd.isna(x.prc) or float(x.prc)<=0 or pd.isna(x.cfacpr) or float(x.cfacpr)<=0 or x.price_flag != 'TR':
                raise ValueError(f'{day}: missing or nonpositive CRSP price/factor; do not substitute a quote')
            vals.append(x)
        x,y=vals
        if x.permno!=y.permno or float(x.cfacpr)!=float(y.cfacpr):
            raise ValueError(f'{event.accession}: security or price adjustment factor changed; review manually')
        pct=(float(y.prc)/float(x.prc)-1)*100
        rows.append({'ticker':args.ticker.upper(),'accession':event.accession,'sec_index':event.sec_index,'accepted_eastern':str(t.tz_convert('America/New_York')),'permno':int(x.permno),'before_date':str(b),'before_close':float(x.prc),'after_date':str(a),'after_close':float(y.prc),'reaction_pct':pct,'absolute_reaction_pct':abs(pct),'price_source':'WRDS CRSP dsf_v2 dlyprc; transaction flag TR'})
    out=pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    out.to_csv(args.output,index=False)
    print(out.to_string(index=False)); print(f'Median absolute reaction: {statistics.median(out.absolute_reaction_pct):.6f}%')
    print(f'Saved {args.output}; human must recompute one row independently.')
if __name__ == '__main__':
    main()
