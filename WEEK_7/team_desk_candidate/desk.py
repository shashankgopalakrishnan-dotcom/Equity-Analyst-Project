"""Unified desk CLI. A model never selects a pipeline transition."""
import argparse,json,math,sys,time
from datetime import date
from pathlib import Path
from integrated_desk.pipeline import Desk,PartFailure,PROJECT

def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('target',nargs='?',help='Ticker or screen')
 p.add_argument('--replay',type=Path,help='Replay a sealed desk run with no network or model calls')
 p.add_argument('--mode',choices=['auto','annual','quarterly'],default='auto')
 p.add_argument('--price',type=float);p.add_argument('--output',type=Path)
 p.add_argument('--registry',type=Path);p.add_argument('--team-run',type=Path,help='Import an already verified saved team run, without model or SEC requests')
 p.add_argument('--worksheet-source',type=Path,help='Saved Lab 07 evidence directory');p.add_argument('--reviewed-worksheet',type=Path,help='Reviewed Lab 07 Markdown to carry unchanged')
 p.add_argument('--reuse-sec-inputs',type=Path);p.add_argument('--start-date',type=date.fromisoformat)
 p.add_argument('--discovery-start',type=date.fromisoformat,default=date(1994,1,1));a=p.parse_args(argv)
 if bool(a.target)==bool(a.replay):p.error('Supply one ticker/screen or --replay SAVED_DESK_RUN')
 if a.price is not None and (not math.isfinite(a.price) or a.price<=0):p.error('--price must be finite and positive')
 if bool(a.worksheet_source)!=bool(a.reviewed_worksheet):p.error('Supply both --worksheet-source and --reviewed-worksheet')
 if a.replay and (a.worksheet_source or a.reviewed_worksheet or a.team_run or a.reuse_sec_inputs or a.registry or a.price is not None):p.error('Offline replay uses its frozen saved inputs')
 if a.target and a.target.lower()=='screen' and a.team_run:p.error('screen selects a fresh ticker and cannot import an unrelated team run')
 start=time.perf_counter();key=ua=''
 if not a.replay and not a.team_run:
  from dotenv import dotenv_values
  config=dotenv_values(PROJECT/'.env');key=(config.get('API_KEY') or '').strip();ua=(config.get('SEC_USER_AGENT') or '').strip()
  # Credential errors occur inside the responsible part, after preserving its
  # run folder. They never trigger another provider or a missing-data fallback.
 desk=Desk(a.output or PROJECT/('runs/replay' if a.replay else 'runs/live'),key=key,ua=ua,forbidden=[key] if key else [])
 try:
  if a.replay:folder=desk.replay(a.replay)
  else:folder=desk.execute(a.target,mode=a.mode,price=a.price,registry=a.registry,team_run=a.team_run,reuse=a.reuse_sec_inputs,start=a.start_date,discovery_start=a.discovery_start,worksheet_source=a.worksheet_source,reviewed_worksheet=a.reviewed_worksheet)
  return 0
 except PartFailure as e:
  print(e.part+' failed: '+e.error,file=sys.stderr);print('Run folder kept: '+str(e.folder.resolve()),file=sys.stderr);return 1
 except Exception as e:print('Desk failed: '+desk.redact(e),file=sys.stderr);return 1
 finally:print(f'Desk elapsed seconds: {time.perf_counter()-start:.6f}',flush=True)

if __name__=='__main__':raise SystemExit(main())
