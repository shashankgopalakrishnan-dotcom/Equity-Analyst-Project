Added daily volume extraction using LSEG field TR.Volume in WEEK_3/lseg_reader/read_lseg.py.
Updated WEEK_3/week3_process_demo/src/week3_process_demo/closes_reader.py to parse and normalize volume for close rows and CSV exports.
Omits volume from any row where volume is missing, nonpositive, nonfinite, or zero.
Added 9 unit tests in WEEK_3/week3_process_demo/tests/test_closes_reader.py with made-up data.
Test suite ran 18 tests in WEEK_3/week3_process_demo/tests with 0 failures and 0 errors.
