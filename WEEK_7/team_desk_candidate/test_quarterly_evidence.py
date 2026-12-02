"""Offline regressions for real mixed quarter/year release-table patterns."""
from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from quarterly_evidence import quarter_records,QUARTER_IDS
from research_roles import SourceBundle,FINANCIAL,PARTS,check_claim,peer_pe_supported
from team_runtime import Coordinator,ReportCompiler
from desk_verifier import SavedEvidence,report_numbers
import test_research_roles as fixtures


def release_sample():
    # Saved Step 6 pattern: a 16-week quarter alongside a 52-week year.
    rows={1:'Fourth quarter release',25:'Net income for the fourth quarter was $2.998 billion, $6.75 per diluted share, compared to $2.610 billion, $5.87 per diluted share, last year. Net income for the fiscal year was $9.226 billion, $20.76 per diluted share.',
          41:'CONSOLIDATED STATEMENTS OF INCOME',42:'(dollars in millions, except per share data) (unaudited)',
          44:'| 16 Weeks Ended | | 52 Weeks Ended',
          45:'| August 30, 2026 | | August 31, 2025 | | August 30, 2026 | | August 31, 2025',
          49:'Total revenue | 95,723 | | | 86,156 | | | 303,154 | | | 275,235 |',
          63:'NET INCOME PER COMMON SHARE:',64:'Basic | 6.75 | 5.88 | 20.78 | 18.24',
          65:'Diluted | $ | 6.75 | | | $ | 5.87 | | | $ | 20.76 | | | $ | 18.21 |',
          67:"Shares used in calculation (000's):",69:'Diluted | 444,364 | 444,803 | 444,427 | 444,803'}
    return '\n'.join(rows.get(i,'') for i in range(1,70))


def anchors(text):
    lines=text.splitlines()
    return {'revenue':[{'line':49,'text':lines[48]}], 'diluted_eps':[{'line':25,'text':lines[24]}]}


class QuarterParserTests(unittest.TestCase):
    def parse(self,text=None,matches=None):
        text=text or release_sample()
        return quarter_records(text,matches or anchors(text),'0000000001-26-000003')

    def test_three_sequential_quarters_use_same_quarter_prior_year(self):
        from equity_desk import release_lines
        text=('Condensed Consolidated Statements of Operations\n(Unaudited)\n'
              '(In millions, except per share amounts)\n'
              '| Three Months Ended | Nine Months Ended |\n'
              '| October 31, 2026 | August 1, 2026 | November 1, 2025 | October 31, 2026 | November 1, 2025 |\n'
              'Net revenue | 3155.2 | 2739.3 | 2074.5 | 8312.3 | 5975.9 |\n'
              'Net income per share — diluted | 0.75 | 0.33 | 2.20 | 1.14 | 2.61 |\n'
              'Quarterly Revenue Trend (Unaudited)\n'
              'Total Net Revenue | 3155.2 | 2739.3 | 2074.5 | 52 | 15 |\n')
        rows=quarter_records(text,release_lines(text),'0000000001-26-000003')
        self.assertEqual([rows[k]['value'] for k in QUARTER_IDS[:3]],['3155.2','2074.5','0.75'])
        self.assertEqual(rows[QUARTER_IDS[1]]['column'],2)
        for altered in (text.replace('November 1, 2025 | October 31, 2026','October 1, 2025 | October 31, 2026'),
                        text.replace('Total Net Revenue | 3155.2','Total Net Revenue | 3155.3'),
                        text.replace('Condensed Consolidated Statements','Adjusted Consolidated Statements')):
            out=quarter_records(altered,release_lines(altered),'0000000001-26-000003')
            self.assertTrue(all(r['value'] is None for r in out.values()))

    def test_actual_mixed_duration_pattern_uses_quarter_not_annual(self):
        rows=self.parse();a,b,eps,growth=(rows[k] for k in QUARTER_IDS)
        self.assertEqual([a['value'],b['value'],eps['value']],['95723','86156','6.75'])
        self.assertEqual(growth['value'],'11.104276')
        self.assertEqual(growth['arithmetic'],'(95723 / 86156 - 1) * 100 = 11.104276')
        self.assertEqual(a['duration'],'16 weeks');self.assertEqual(b['duration'],'16 weeks')
        self.assertEqual((a['period_start'],a['period_end']),('2026-05-11','2026-08-30'))
        self.assertEqual((b['period_start'],b['period_end']),('2025-05-12','2025-08-31'))
        self.assertEqual(a['unit'],'USD millions');self.assertEqual(eps['unit'],'USD/share')
        self.assertEqual([a['line'],b['line'],eps['line']],[49,49,65])
        self.assertEqual([s['line'] for s in a['period_evidence']],[41,42,44,45])
        self.assertIn(25,[s['line'] for s in eps['period_evidence']])
        self.assertEqual([i['value'] for i in growth['inputs']],['95723','86156'])

    def test_explicit_quarter_dates_and_gaap_eps_not_adjusted(self):
        from equity_desk import release_lines
        text=('First quarter fiscal results\n'
              '| · | Total revenue was $827.0 million, an increase of 3.7% versus prior year.\n'
              '| · | GAAP earnings per diluted share were $0.53 compared to a loss of ($1.10) in the prior year.\n'
              'CONDENSED CONSOLIDATED INCOME STATEMENT\n(Unaudited)\n'
              '(In thousands, except share and per share amounts,\npercentages and ratios)\n'
              '| First Quarter Ended |\n| 10/30/26 | 10/31/25 | Percentage Change |\n'
              'Total revenue | $ | 826,974 | $ | 797,188 | 4 | %\n'
              'Earnings (loss) per share – Diluted: | $ | 0.53 | $ | (1.10 | ) | 148 |\n'
              'Weighted average shares:\n')
        rows=quarter_records(text,release_lines(text),'0000000001-26-000003')
        self.assertEqual([rows[k]['value'] for k in QUARTER_IDS],['826974','797188','0.53','3.736383'])
        self.assertEqual(rows[QUARTER_IDS[0]]['period_end'],'2026-10-30')
        self.assertEqual(rows[QUARTER_IDS[1]]['period_end'],'2025-10-31')
        from equity_desk import save_json
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder);(p/'earnings_release_99_1.txt').write_text(text)
            save_json(p/'verification_facts.json',{'documents':{'earnings_release_99_1':'0000000001-26-000003'}})
            compiler=ReportCompiler(SimpleNamespace(bundle=SimpleNamespace(sources=rows,required_quarter_metrics=list(QUARTER_IDS))))
            entries=report_numbers('\n'.join(compiler.metric(r) for r in rows.values()))
            self.assertEqual(len(entries),4)
            self.assertTrue(all(SavedEvidence(p).code_check(entry)[0]=='correct' for entry in entries))
        for modified in (text.replace('826,974 | $ | 797,188 | 4 | %','826,974 | $ | 797,188 | 40 | %'),
                         text.replace('GAAP earnings per diluted share were $0.53','GAAP earnings per diluted share were $0.60'),
                         text.replace('GAAP earnings per diluted share were $0.53','non-GAAP earnings per diluted share were $0.53'),
                         text.replace('$827.0 million','$900.0 million'),
                         text.replace('CONDENSED CONSOLIDATED INCOME STATEMENT','ADJUSTED CONSOLIDATED INCOME STATEMENT')):
            out=quarter_records(modified,release_lines(modified),'0000000001-26-000003')
            self.assertTrue(all(r['value'] is None for r in out.values()))

    def test_shared_month_and_change_column_are_bound_to_two_quarters(self):
        text = ('For the three months ended October 31, 2026, fully diluted earnings per share was $0.35 compared to $0.41 last year.\n'
                'Consolidated Statements of Income\n(In thousands, except per share amounts)\n'
                '| Three Months Ended October 31, |\n| 2026 | 2025 | % Change |\n'
                'Total service revenues and vehicle sales | 1,210,944 | 1,155,030 | 4.8 | %\n'
                'Diluted net income per common share | 0.35 | 0.41 | (14.6 | )%')
        lines=text.splitlines()
        anchors={'revenue':[{'line':6,'text':lines[5]}], 'diluted_eps':[{'line':1,'text':lines[0]}]}
        rows=self.parse(text,anchors)
        self.assertEqual([rows[k]['value'] for k in QUARTER_IDS[:3]],['1210944','1155030','0.35'])
        self.assertEqual(rows[QUARTER_IDS[0]]['period_end'],'2026-10-31')
        self.assertEqual(rows[QUARTER_IDS[1]]['period_end'],'2025-10-31')
        self.assertEqual(rows[QUARTER_IDS[0]]['unit'],'USD thousands')
        from equity_desk import save_json
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/'earnings_release_99_1.txt').write_text(text)
            save_json(p/'verification_facts.json',{'documents':{'earnings_release_99_1':'0000000001-26-000003'}})
            compiler=ReportCompiler(SimpleNamespace(bundle=SimpleNamespace(sources=rows,required_quarter_metrics=list(QUARTER_IDS))))
            entries=report_numbers('\n'.join(compiler.metric(r) for r in rows.values()))
            self.assertEqual(len(entries),4)
            self.assertTrue(all(SavedEvidence(p).code_check(entry)[0]=='correct' for entry in entries))
        changed=text.replace('was $0.35 compared','was $0.36 compared')
        bad={'revenue':[{'line':6,'text':changed.splitlines()[5]}], 'diluted_eps':[{'line':1,'text':changed.splitlines()[0]}]}
        self.assertTrue(all(r['value'] is None for r in self.parse(changed,bad).values()))
        for changed in (text.replace('4.8 | %','40.8 | %'),
                        text.replace('Consolidated Statements of Income','Adjusted Consolidated Statements of Income'),
                        text.replace('2026 | 2025 | % Change','% Change | 2026 | 2025')):
            bad={'revenue':[{'line':6,'text':changed.splitlines()[5]}], 'diluted_eps':[{'line':1,'text':changed.splitlines()[0]}]}
            self.assertTrue(all(r['value'] is None for r in self.parse(changed,bad).values()))

    def test_annual_first_column_is_not_mistaken_for_quarter(self):
        text=release_sample().replace('16 Weeks Ended | | 52 Weeks Ended','52 Weeks Ended | | 16 Weeks Ended')
        text=text.replace('95,723 | | | 86,156 | | | 303,154 | | | 275,235','303,154 | | | 275,235 | | | 95,723 | | | 86,156')
        text=text.replace('6.75 | | | $ | 5.87 | | | $ | 20.76 | | | $ | 18.21','20.76 | | | $ | 18.21 | | | $ | 6.75 | | | $ | 5.87')
        rows=self.parse(text)
        self.assertEqual(rows[QUARTER_IDS[0]]['value'],'95723')
        self.assertEqual(rows[QUARTER_IDS[0]]['column'],2)
        self.assertEqual(rows[QUARTER_IDS[2]]['value'],'6.75')

    def test_ambiguous_missing_and_adjusted_evidence_has_no_annual_fallback(self):
        for text in [release_sample().replace('16 Weeks Ended','52 Weeks Ended'),
                     release_sample().replace('Total revenue |','Net sales |'),
                     release_sample().replace('CONSOLIDATED STATEMENTS OF INCOME','ADJUSTED CONSOLIDATED STATEMENTS OF INCOME'),
                     release_sample().replace('August 31, 2025','August 1, 2026')]:
            with self.subTest(text=text[:30]):
                rows=self.parse(text)
                self.assertTrue(all(r['value'] is None for r in rows.values()))
                self.assertTrue(all('unavailable' in r['quote'] for r in rows.values()))

    def test_forged_step_six_anchor_is_rejected(self):
        matches=anchors(release_sample());matches['revenue'][0]['text']='Total revenue | 999 | 888'
        self.assertIsNone(self.parse(matches=matches)[QUARTER_IDS[0]]['value'])

    def test_annual_eps_in_narrative_is_not_quarter_confirmation(self):
        text=release_sample().replace('Diluted | $ | 6.75','Diluted | $ | 20.76')
        rows=self.parse(text)
        self.assertIsNone(rows[QUARTER_IDS[2]]['value'])
        self.assertEqual(rows[QUARTER_IDS[0]]['value'],'95723')

    def test_zero_prior_revenue_does_not_produce_growth(self):
        rows=self.parse(release_sample().replace('86,156 |','0 |'))
        self.assertEqual(rows[QUARTER_IDS[1]]['value'],'0')
        self.assertIsNone(rows[QUARTER_IDS[3]]['value'])

    def test_quarter_evidence_is_usable_by_existing_code_verifier(self):
        from equity_desk import save_json
        from team_runtime import ReportCompiler
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder);text=release_sample();rows=self.parse(text)
            (p/'earnings_release_99_1.txt').write_text(text)
            save_json(p/'verification_facts.json',{'documents':{'earnings_release_99_1':'0000000001-26-000003'}})
            bundle=SimpleNamespace(sources=rows,required_quarter_metrics=list(QUARTER_IDS))
            compiler=ReportCompiler(SimpleNamespace(bundle=bundle))
            rendered='\n'.join(compiler.metric(r) for r in rows.values())
            entries=report_numbers(rendered)
            self.assertEqual(len(entries),4)
            evidence=SavedEvidence(p)
            self.assertTrue(all(evidence.code_check(e)[0]=='correct' for e in entries))
            self.assertIn('duration=16 weeks',rendered)
            self.assertIn('period=2025-08-31',rendered)
            self.assertIn('earnings_release_99_1:L42',rendered)


class FinancialCoverageTests(unittest.TestCase):
    setUp=fixtures.RoleTests.setUp
    tearDown=fixtures.RoleTests.tearDown

    def coordinator(self):
        bundle=SourceBundle(self.desk);calls=fixtures.FakeCalls()
        c=Coordinator(self.desk,bundle,calls,[])
        for role in fixtures.CATALOGUE: c.visit(role)
        return c,calls

    def test_quarter_is_required_in_packet_metrics_and_claim_citations(self):
        c,calls=self.coordinator();packet=next(p for role,p in calls.requests if role==FINANCIAL)
        self.assertEqual(packet['expected_output']['required_quarter_metric_ids'],list(QUARTER_IDS))
        self.assertFalse(c.validation()[PARTS[2]])
        output=c.outputs[FINANCIAL];output['parts'][0]['claims']=output['parts'][0]['claims'][:1]
        self.assertTrue(any('quarterly analysis citations' in i for i in c.validation()[PARTS[2]]))
        del output['metrics'][QUARTER_IDS[0]]
        self.assertTrue(any('Missing required facts' in i for i in c.validation()[PARTS[2]]))

    def test_report_has_quarter_block_with_dates_units_and_growth(self):
        c,_=self.coordinator()
        with contextlib.redirect_stdout(io.StringIO()): report=ReportCompiler(c).compile(c.validation())
        text=Path(report).read_text();quarter=text.split('### Latest-quarter results',1)[1].split('### Statement facts',1)[0]
        for label in ['Latest-quarter total revenue','Comparable prior-year quarter total revenue',
                      'Latest-quarter GAAP diluted EPS','quarter_revenue_growth_pct','USD millions','USD/share',
                      'duration=3 months','period=2025-12-31','period=2024-12-31']:
            self.assertIn(label,quarter)
        self.assertTrue((self.folder/'quarterly_facts.json').exists())

    def test_unsupported_saved_style_peer_pe_assertion_is_withheld(self):
        c,_=self.coordinator();claim=deepcopy(c.outputs[FINANCIAL]['parts'][0]['claims'][0])
        text='Revenue increased, with a high price to earnings multiple relative to peers.'
        claim['text']=text;c.outputs[FINANCIAL]['parts'][0]['claims'].append(claim)
        self.assertFalse(peer_pe_supported(claim,c.bundle.sources))
        self.assertTrue(any('Peer P/E comparison' in i for i in c.validation()[PARTS[2]]))
        with contextlib.redirect_stdout(io.StringIO()): report=ReportCompiler(c).compile(c.validation())
        self.assertNotIn(text,Path(report).read_text())
        self.assertIn('peer P/E comparison withheld',Path(report).read_text())

    def test_peer_eps_and_margins_alone_do_not_support_pe_comparison(self):
        c,_=self.coordinator()
        for text in ['P/E is high compared with peers.','The price\u2011to\u2011earnings multiple is low relative to competitors.']:
            self.assertFalse(peer_pe_supported({'text':text,'evidence':[]},c.bundle.sources))
        self.assertTrue(peer_pe_supported({'text':'Peer P/E is unavailable.','evidence':[]},c.bundle.sources))

    def test_bad_pe_claim_is_removed_before_advisor_and_audited(self):
        text='P/E is high relative to peers.'
        class BadPeerPE(fixtures.FakeCalls):
            def call(self,role,packet,schema,calculator=None):
                output=super().call(role,packet,schema,calculator)
                if role==FINANCIAL: output['parts'][0]['claims'][0]['text']=text
                return output
        calls=BadPeerPE();c=Coordinator(self.desk,SourceBundle(self.desk),calls,[])
        for role in fixtures.CATALOGUE: c.visit(role)
        advisor=next(p for role,p in calls.requests if role==fixtures.ADVISOR)
        self.assertNotIn(text,json.dumps(advisor))
        self.assertTrue((self.folder/'financial_analyst_peer_pe_withheld_initial.json').exists())
        self.assertFalse(c.validation()[PARTS[2]])

    def test_comparison_requires_cited_peers_with_prices_and_annual_eps(self):
        c,_=self.coordinator();sources=c.bundle.sources
        subject=sources['ratio:subject:price_to_earnings']
        peer=deepcopy(subject);peer['source_id']='ratio:peer:price_to_earnings'
        sources[peer['source_id']]=peer
        claim={'text':'Peer P/E values are compared on the cited basis.','evidence':[
            {'source_id':subject['source_id'],'quote':subject['quote']},
            {'source_id':peer['source_id'],'quote':peer['quote']}]}
        self.assertFalse(peer_pe_supported(claim,sources)) # Reusing subject inputs is not peer evidence.
        for operand in peer['inputs']:
            if operand['kind']=='fact': operand['source_id']=operand['source_id'].replace('fact:subject:','fact:peer:')
            if operand['kind']=='price': operand.update(entity='peer',source_id='input:peer:price')
        self.assertTrue(peer_pe_supported(claim,sources))
        peer['inputs']=[i for i in peer['inputs'] if i['kind']!='price']
        self.assertFalse(peer_pe_supported(claim,sources))
