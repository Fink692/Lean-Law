"""Narrow, reproducible screening of parenthetical metric/imperial quantities.

This is an arithmetic screen, not a legal rule translator. Nominal dimensions,
rounding and legal choice of controlling units still require reading. It does
not inspect tables, tolerances, mathematical formulae or arbitrary quantities.
"""
from __future__ import annotations
import json
import re
from fractions import Fraction

NUMBER = r"(?<![\w.,])(?:\d{1,3}(?:[ ,\u00a0\u202f]\d{3})+|\d+)(?:[.,]\d(?:[\d \u00a0\u202f]*\d)?)?"
PAIR = re.compile(
    rf"(?P<a>{NUMBER})\s*(?P<u>millimetres?|millimètres?|centimetres?|centimètres?|metres?|mètres?|kilograms?|kilogrammes?|mm|cm|kg|m)\s*"
    rf"\(\s*(?P<b>{NUMBER})\s*(?P<v>inches|inch|in\.?|pouces?|po\.?|feet|foot|ft\.?|pieds?|pi\.?|pounds?|lbs?\.?|livres?)\.?\s*\)",
    re.I)
APPROX = re.compile(r"\b(?:nominal|nominale|nominales|nominally|approximately|approximate|environ|approximatif|approximative)\b",re.I)


def parse_number(value,language):
    compact=re.sub(r"\s", "",value)
    if language=="fra" and "," in compact and "." not in compact:
        compact=compact.replace(",", ".")
    else:
        compact=compact.replace(",", "")
    decimals=len(compact.split(".")[1]) if "." in compact else 0
    return Fraction(compact),Fraction(1,10**decimals)


def factor(unit):
    u=unit.lower().rstrip(".")
    if u in {"mm","millimetre","millimetres","millimètre","millimètres"}:return "length_mm",Fraction(1)
    if u in {"cm","centimetre","centimetres","centimètre","centimètres"}:return "length_mm",Fraction(10)
    if u in {"m","metre","metres","mètre","mètres"}:return "length_mm",Fraction(1000)
    if u in {"inch","inches","in","pouce","pouces","po"}:return "length_mm",Fraction(127,5)
    if u in {"ft","feet","foot","pied","pieds","pi"}:return "length_mm",Fraction(1524,5)
    if u in {"kg","kilogram","kilograms","kilogramme","kilogrammes"}:return "mass_kg",Fraction(1)
    if u in {"pound","pounds","lb","lbs","livre","livres"}:return "mass_kg",Fraction(45359237,100000000)
    raise ValueError(unit)


def rational(q):
    return {"numerator":q.numerator,"denominator":q.denominator,"decimal":float(q)}


def screen_text(text,language):
    results=[]
    for m in PAIR.finditer(text):
        a,aq=parse_number(m["a"],language);b,bq=parse_number(m["b"],language)
        dimension,af=factor(m["u"]);bdimension,bf=factor(m["v"])
        if dimension!=bdimension:continue
        left,right=a*af,b*bf
        rounding_tolerance=(aq*af+bq*bf)/2
        difference=abs(left-right)
        relative=difference/max(abs(left),abs(right),Fraction(1,10**12))
        if left==right:classification="exact_equality"
        elif difference<=rounding_tolerance:classification="rounding_intervals_overlap"
        elif APPROX.search(text):classification="explicitly_nominal_or_approximate"
        elif relative<Fraction(1,10):classification="small_discrepancy_requires_precision_review"
        else:classification="large_unequal_unit_pair_candidate"
        results.append({"matched_text":m.group(0),"span":[m.start(),m.end()],"dimension":dimension,
            "left_value":m["a"],"left_unit":m["u"],"right_value":m["b"],"right_unit":m["v"],
            "left_base_units":rational(left),"right_base_units":rational(right),
            "absolute_difference":rational(difference),"relative_difference":rational(relative),
            "rounding_tolerance":rational(rounding_tolerance),"classification":classification,
            "legal_contradiction_proved":False})
    return results


def screen_corpus(conn,output):
    from .audit import insert_finding
    import collections
    counts=collections.Counter();rows=[]
    for n in conn.execute("SELECT n.node_id,n.doc_id,n.citation,n.own_text,d.language FROM nodes n JOIN documents d USING(doc_id) WHERE n.region='body' AND n.status='present' AND n.own_text LIKE '%(%'"):
        for item in screen_text(n["own_text"],n["language"]):
            counts[item["classification"]]+=1
            item.update({"node_id":n["node_id"],"doc_id":n["doc_id"],"citation":n["citation"]})
            rows.append(item)
            if item["classification"]=="large_unequal_unit_pair_candidate":
                insert_finding(conn,"numeric_pair_discrepancy",n["doc_id"],n["node_id"],
                    "Paired metric/imperial quantities differ by more than 10% and their displayed rounding intervals do not overlap.",
                    {**item,"context":n["own_text"],"qualification":"An exact arithmetic inequality is not itself an inconsistent duty. Nominal dimensions, controlling units and legal effect require review.","causal_amendment":"NOT_ESTABLISHED"},
                    evidence="exact_arithmetic_screen_candidate")
    output.mkdir(parents=True,exist_ok=True)
    (output/"numeric_screen.json").write_text(json.dumps({"method":"Narrow parenthetical scalar metric/imperial screen; exact rational arithmetic; >=10% candidate threshold", "counts":dict(counts),"pairs":rows,
        "unit_sources":["https://www.nist.gov/system/files/documents/2024/01/14/NIST%20HB%2044%202024%20Appendix%20C%20General%20Tables%20of%20Units%20of%20Measurement.pdf"]},ensure_ascii=False,indent=2)+"\n")
    return dict(counts)
