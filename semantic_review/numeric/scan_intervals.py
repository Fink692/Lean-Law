#!/usr/bin/env python3
"""Read-only lexical candidate screen. Results are NOT proved legal errors."""
import argparse
import collections
import json
import re
import sqlite3
from decimal import Decimal
from pathlib import Path

NUMBER = r"(?:\d{1,3}(?:[ ,]\d{3})+|\d+)(?:\.\d+)?"
UNIT = r"(?:per cent|percent|%|millimetres?|centimetres?|metres?|kilometres?|milligrams?|grams?|kilograms?|tonnes?|days?|months?|years?|hours?|minutes?|seconds?|mm|cm|km|kg|mg|m|g|°C|°F|kPa|MPa|psi|kW|MW)\b"
LO = r"(?:not less than|at least|greater than or equal to|more than|greater than|exceeds?)"
HI = r"(?:not more than|at most|less than or equal to|no more than|less than|not exceeding|does not exceed)"
PATTERNS = [
    ("lower_upper", re.compile(rf"(?P<lo>{LO})\s+(?P<a>{NUMBER})\s*(?P<ua>{UNIT})?\s*(?P<middle>[^.;:]{{0,100}}?)(?P<hi>{HI})\s+(?P<b>{NUMBER})\s*(?P<ub>{UNIT})?", re.I)),
    ("upper_lower", re.compile(rf"(?P<hi>{HI})\s+(?P<b>{NUMBER})\s*(?P<ub>{UNIT})?\s*(?P<middle>[^.;:]{{0,100}}?)(?P<lo>{LO})\s+(?P<a>{NUMBER})\s*(?P<ua>{UNIT})?", re.I)),
    ("between", re.compile(rf"between\s+(?P<a>{NUMBER})\s*(?P<ua>{UNIT})?\s+and\s+(?P<b>{NUMBER})\s*(?P<ub>{UNIT})?", re.I)),
]

def n(s):
    return Decimal(s.replace(",", "").replace(" ", ""))

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--db", default="data/canada-final.sqlite");ap.add_argument("--output",default="semantic_review/numeric/interval_candidates.json");args=ap.parse_args()
    conn=sqlite3.connect(f"file:{args.db}?mode=ro",uri=True);conn.row_factory=sqlite3.Row
    counts=collections.Counter();candidates=[]
    for row in conn.execute("SELECT node_id,doc_id,citation,region,status,own_text FROM nodes WHERE doc_id LIKE 'eng:%' AND status='present' AND region IN ('body','schedule')"):
        counts['nodes_screened']+=1
        for pattern_name,pattern in PATTERNS:
            for m in pattern.finditer(row['own_text']):
                counts['matched_intervals']+=1
                a,b=n(m['a']),n(m['b'])
                ua,ub=(m['ua'] or '').lower(),(m['ub'] or '').lower()
                # The screen has no unit-conversion inference or coreference model.
                if ua and ub and ua.rstrip('s')!=ub.rstrip('s'):continue
                strict=(pattern_name!='between' and (m['lo'].lower() in {'more than','greater than','exceed','exceeds'} or m['hi'].lower()=='less than'))
                if a>b or (a==b and strict):
                    d=dict(row);d.update(pattern=pattern_name,match=m.group(),span=m.span(),lower=str(a),upper=str(b),left_unit=ua,right_unit=ub,legal_error_confirmed=False)
                    candidates.append(d)
    Path(args.output).parent.mkdir(parents=True,exist_ok=True)
    Path(args.output).write_text(json.dumps({'status':'unreviewed_lexical_candidates','counts':dict(counts),'candidates':candidates},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'counts':dict(counts),'candidate_count':len(candidates),'output':args.output}))

if __name__=='__main__':main()
