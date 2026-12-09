"""Bounded statute models; assumptions are explicit and source hashes are pinned.
These are interpretations for engineering review, not authoritative legal opinions.
No converse is inferred from a sufficient condition. Each case has its own grounding.
"""
from dataclasses import asdict
from datetime import date,timedelta
from decimal import Decimal
import argparse,hashlib,json,sqlite3
from pathlib import Path
from .semantic_v2 import *

AT=date(2026,12,8)
# Labels identify source units, not a claim of full interpretation.
CITATIONS={
 'election_3':('act:E-2.01','3'),'election_6':('act:E-2.01','6'),
 'crime_13':('act:C-46','13'),'crime_16':('act:C-46','16(1)'),
 'interpretation_3':('act:I-21','3(1)'),'interpretation_26':('act:I-21','26'),
 'interpretation_27a':('act:I-21','27(1)'),'interpretation_27b':('act:I-21','27(2)'),
 'interpretation_27c':('act:I-21','27(3)'),
 'tax_2a':('act:I-3.3','2(1)'),'tax_2b':('act:I-3.3','2(2)'),
 'pension_13':('act:P-36','13.1(1)'),
 'pension_62':('regulation:C.R.C.,_c._1358','62(b)'),
 'pension_64':('regulation:C.R.C.,_c._1358','64(b)'),
 'pension_66a':('regulation:C.R.C.,_c._1358','66(1)'),
 'pension_66b':('regulation:C.R.C.,_c._1358','66(2)'),
 'pension_66ba':('regulation:C.R.C.,_c._1358','66(2)(a)'),
 'pension_66bb':('regulation:C.R.C.,_c._1358','66(2)(b)')}


def sources_from_db(db):
    c=sqlite3.connect(f'file:{Path(db).resolve()}?mode=ro',uri=True);out={}
    for key,(inst,cit) in CITATIONS.items():
        rows=c.execute('''SELECT n.doc_id,n.citation,d.language,n.text_sha256,n.node_id,d.source_url,n.own_text FROM nodes n JOIN documents d ON d.doc_id=n.doc_id WHERE n.doc_id IN (?,?) AND n.citation=? AND n.region='body' AND n.status='present' ''',('eng:'+inst,'fra:'+inst,cit)).fetchall()
        if len(rows)!=2 or {r[2] for r in rows}!={'eng','fra'}:raise ValueError(f'missing/ambiguous source {key}')
        for row in rows:
            if hashlib.sha256(row[6].encode()).hexdigest()!=row[3]:raise ValueError('source hash mismatch')
        out[key]=[asdict(Source(*row[:6])) for row in sorted(rows)]
    c.close();return out


def case_models(registry):
    def src(*keys):return tuple(Source(**s) for k in keys for s in registry[k])
    def a(sort,subject,pred,obj='',time='case'):return Atom(sort,subject,pred,obj,time)
    def f(subject,pred,obj='',time='case'):return prop(a(Sort.FACT,subject,pred,obj,time))
    citizen=f('person','canadian_citizen');age16=f('person','age_at_least_16',time='polling_day');age18=f('person','age_at_least_18',time='polling_day')
    qualified=a(Sort.STATUS,'person','qualified_elector');vote=a(Sort.RIGHT,'person','vote','ordinary_residence_polling_division');listed=a(Sort.RIGHT,'person','listed_as_elector','ordinary_residence_polling_division');other_conditions=f('case','other_election_act_conditions_satisfied')
    eligibility=Rule('CEA.3',Effect.CONSTITUTIVE,qualified,src('election_3'),citizen&age18,notes='Sufficient condition only; no converse silently imposed.')
    other=(Rule('CEA.6.vote',Effect.ENTITLEMENT,vote,src('election_6'),prop(qualified)&other_conditions),Rule('CEA.6.list',Effect.ENTITLEMENT,listed,src('election_6'),prop(qualified)&other_conditions))
    election=Model((eligibility,*other),AT,(age18.implies(age16),),'Grounded elector; other Act conditions supplied. Rights do not imply actual conduct.')
    proposed=Model((Rule('hypothetical.CEA.3',Effect.CONSTITUTIVE,qualified,src('election_3'),citizen&age16,notes='Synthetic change to threshold, not enacted text.'),*other),AT,election.assumptions,'Synthetic lowering to 16; not an assertion about an enacted bill.')
    minor=f('person','under_12',time='act_or_omission');convict=a(Sort.ACTION,'court','convict','person','case');mental=f('person','mental_disorder_at_event');appreciate=f('person','incapable_of_appreciating_nature_quality');wrong=f('person','incapable_of_knowing_wrong');responsible=a(Sort.STATUS,'person','criminally_responsible')
    crime=Model((Rule('CC.13',Effect.PROHIBITION,convict,src('crime_13'),minor),Rule('CC.16.1',Effect.EXCLUSION,responsible,src('crime_16'),mental&(appreciate|wrong))),AT,(),'One act/omission. Causal legal tests preclassified. No converse or ultimate verdict implied.')
    resident=f('person','resident_at_any_time',time='tax_year');as_required=f('case','payment_required_under_other_ITA_rules');pay=a(Sort.ACTION,'person','pay_income_tax_as_required',time='tax_year')
    tax=Model((Rule('ITA.2.1',Effect.DUTY,pay,src('tax_2a'),resident&as_required),),AT,(),'Other ITA payment conditions supplied; no amount or residency classification inferred.')
    married=f('contributor','married_to_partner');conjugal=f('contributor','cohabited_conjugally_at_least_one_year');not_other=f('partner','not_otherwise_entitled_to_immediate_allowance');other_gate=f('case','all_unmodelled_election_requirements_met');cert=f('case','truthful_civil_marriage_evidence_available');substitute=f('case','truthful_prescribed_substitute_available')
    rel=a(Sort.STATUS,'contributor','relationship_branch_eligible');elect=a(Sort.POWER,'contributor','make_optional_election');evidence=cert|substitute
    pension=Model((Rule('PSSA.13.1.relationship',Effect.CONSTITUTIVE,rel,src('pension_13'),(married|conjugal)&not_other),Rule('PSSA.13.1.power.gated',Effect.POWER,elect,src('pension_13','pension_62','pension_64','pension_66a','pension_66b','pension_66ba','pension_66bb'),prop(rel)&other_gate&evidence),Rule('PSSR.truthful_evidence_gate',Effect.EXCLUSION,elect,src('pension_62','pension_64','pension_66a','pension_66b','pension_66ba','pension_66bb'),~evidence,notes='Literal prescribed-procedure model only, not a declaration of invalidity or statutory right denial.')),AT,(cert.implies(married),substitute.implies(married)),'Treasury Board acknowledged gap; marriage evidence treated as necessary for this bounded procedure. No judicial reading-in modeled.')
    repaired=Model((pension.rules[0],Rule('hypothetical.PSSA.13.1.power',Effect.POWER,elect,src('pension_13'),prop(rel)&other_gate,notes='Hypothetical sufficient replacement evidence; not enacted.'),),AT,pension.assumptions,'Synthetic repaired gate, assume all other prerequisites satisfied.')
    tests=[
      ('CEA eligible 18-year-old',election,prop(qualified),(citizen,age18),'forced'),
      ('CEA right to vote under stated conditions',election,prop(vote),(citizen,age18,other_conditions),'forced'),
      ('CEA right to be listed',election,prop(listed),(citizen,age18,other_conditions),'forced'),
      ('CEA under-age case, no converse inferred',election,prop(qualified),(citizen,age16,~age18),'undetermined'),
      ('hypothetical age-16 amendment',proposed,prop(vote),(citizen,age16,~age18,other_conditions),'forced'),
      ('baseline same 16-year-old',election,prop(vote),(citizen,age16,~age18,other_conditions),'undetermined'),
      ('CC s13 conviction excluded under twelve',crime,prop(convict),(minor,),'excluded'),
      ('CC s13 no conclusion on older person',crime,prop(convict),(~minor,),'undetermined'),
      ('CC s16(1) responsibility excluded with incapacity',crime,prop(responsible),(mental,appreciate),'excluded'),
      ('CC s16(1) alternative incapacity limb',crime,prop(responsible),(mental,wrong),'excluded'),
      ('CC s16(1) no converse',crime,prop(responsible),(~mental,),'undetermined'),
      ('ITA resident duty under other requirements',tax,prop(pay),(resident,as_required),'forced'),
      ('ITA no amount or positive liability inferred',tax,prop(pay),(resident,),'undetermined'),
      ('PSSA common-law relationship branch',pension,prop(rel),(~married,conjugal,not_other,other_gate),'forced'),
      ('PSSR common-law evidence gate blocks modeled election',pension,prop(elect),(~married,conjugal,not_other,other_gate),'excluded'),
      ('PSSR married certificate control',pension,prop(elect),(married,cert,not_other,other_gate),'forced'),
      ('PSSR married substitute control',pension,prop(elect),(married,~cert,substitute,not_other,other_gate),'forced'),
      ('hypothetical evidence repair',repaired,prop(elect),(~married,conjugal,not_other,other_gate),'forced')]
    return tests, (eligibility.when,proposed.rules[0].when,election.assumptions)


def holiday_extension(expiry,holiday,contrary_intention=False,max_days=366):
    """IA ss3(1),26: caller supplies the legally applicable holiday predicate.
    Returns expiry if contrary intention or no holiday. Does not infer holidays.
    """
    if contrary_intention:return expiry
    for _ in range(max_days+1):
        if not holiday(expiry):return expiry
        expiry+=timedelta(days=1)
    raise ValueError('no non-holiday within bound')


def days_between(first,second,clear=False):
    """IA s27(1)-(2), distinct ordered event dates; contrary intention excluded."""
    if second<=first:raise ValueError('requires distinct ordered event dates')
    return (second-first).days-int(clear)


def inclusive_period(first,last):
    """IA s27(3), specified start and end days; caller resolves applicability."""
    if last<first:raise ValueError('invalid period')
    return (last-first).days+1


def taxable_income_identity(income,additions,deductions):
    """ITA s2(2) algebraic identity, not a tax return or statutory floor."""
    return Decimal(str(income))+Decimal(str(additions))-Decimal(str(deductions))


def run(registry):
    tests,comparison=case_models(registry);results=[]
    for name,model,p,extra,expected in tests:
        observed=query(model,p,extra)
        results.append({'case':name,'observed':observed,'expected':expected,'pass':observed==expected,'scope':model.scope_note,'rule_ids':[r.id for r in model.rules]})
    diff=compare_triggers(*comparison)
    return {'cases':results,'passed':sum(r['pass'] for r in results),'total':len(results),'synthetic_threshold_difference':{'status':diff['status'],'witness':[{'atom':a.key,'value':v} for a,v in diff.get('witness',{}).items()]},'source_units':len(registry)*2,'scope':'Bounded executable clause models; no complete statute or independent bilingual legal validation claimed.'}


def main():
    p=argparse.ArgumentParser();p.add_argument('--database');p.add_argument('--sources',required=True);p.add_argument('--report',required=True);a=p.parse_args()
    registry=sources_from_db(a.database) if a.database else json.loads(Path(a.sources).read_text())
    if a.database:Path(a.sources).write_text(json.dumps(registry,indent=2,ensure_ascii=False)+'\n')
    r=run(registry);Path(a.report).write_text(json.dumps(r,indent=2)+'\n');print(f"{r['passed']}/{r['total']} case checks")
    if r['passed']!=r['total'] or r['synthetic_threshold_difference']['status']!='sat':raise SystemExit(1)
if __name__=='__main__':main()
