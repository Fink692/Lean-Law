import itertools,json,random,unittest
from pathlib import Path
from datetime import date
from canadalaw.semantic_v2 import *
from canadalaw.semantic_cases import run,holiday_extension,days_between,inclusive_period,taxable_income_identity
from canadalaw.semantic_inventory import classify

ROOT=Path(__file__).resolve().parents[1]
AT=date(2026,12,8)
SRC=(Source('eng:fixture','1','eng','0'*64,1,'https://example.invalid/fixture'),)
F=lambda x: Atom(Sort.FACT,'case',x)
X=Atom(Sort.ACTION,'actor','do_thing','case','day')
R=Atom(Sort.RIGHT,'actor','do_thing','case','day')
P=prop(F('p'));Q=prop(F('q'));A=prop(X)

class SemanticsTests(unittest.TestCase):
    def rule(self,id,effect,outcome=X,**kwargs):return Rule(id,effect,outcome,SRC,**kwargs)
    def test_satisfiable(self): self.assertEqual(solve([P|Q,~P])['status'],'sat')
    def test_unsatisfiable(self): self.assertEqual(solve([P,~P])['status'],'unsat')
    def test_budget(self): self.assertEqual(solve([P|Q],budget=0)['status'],'unknown')
    def test_empty_conjunction(self): self.assertEqual(solve([all_of()])['status'],'sat')
    def test_empty_disjunction(self): self.assertEqual(solve([any_of()])['status'],'unsat')
    def test_type_mismatch(self):
        with self.assertRaises(ValueError):self.rule('bad',Effect.DUTY,R)
    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):Model((self.rule('a',Effect.DUTY),self.rule('a',Effect.PROHIBITION)),AT)
    def test_invalid_source(self):
        with self.assertRaises(ValueError):Source('eng:fixture','1','eng','bad',1,'')
    def test_explicit_permission_does_not_force_conduct(self):
        m=Model((self.rule('allow',Effect.PERMISSION,R),),AT)
        self.assertEqual(query(m,prop(R)),'forced');self.assertEqual(query(m,A),'undetermined')
    def test_duty(self): self.assertEqual(query(Model((self.rule('d',Effect.DUTY,when=P),),AT),A,[P]),'forced')
    def test_no_converse(self): self.assertEqual(query(Model((self.rule('d',Effect.DUTY,when=P),),AT),A,[~P]),'undetermined')
    def test_exception(self): self.assertEqual(query(Model((self.rule('d',Effect.DUTY,when=P,exception=Q),),AT),A,[P,Q]),'undetermined')
    def test_scope(self): self.assertEqual(query(Model((self.rule('d',Effect.DUTY,scope=P),),AT),A,[~P]),'undetermined')
    def test_temporal_start(self):
        r=self.rule('d',Effect.DUTY,start=date(2027,1,1))
        self.assertEqual(query(Model((r,),AT),A),'undetermined');self.assertEqual(query(Model((r,),date(2027,1,1)),A),'forced')
    def test_temporal_end(self): self.assertEqual(query(Model((self.rule('d',Effect.DUTY,end=AT),),AT),A),'undetermined')
    def test_contradictory_facts(self):self.assertEqual(check_model(Model((),AT,(P,~P)))['status'],'invalid_or_unknown_background')
    def test_conflict(self):
        m=Model((self.rule('yes',Effect.DUTY),self.rule('no',Effect.PROHIBITION)),AT)
        self.assertEqual(check_model(m)['status'],'unsat');self.assertEqual(len(pair_conflicts(m)['pairs']),1)
    def test_no_conflict_if_disjoint(self):
        m=Model((self.rule('yes',Effect.DUTY,when=P),self.rule('no',Effect.PROHIBITION,when=~P)),AT)
        self.assertEqual(pair_conflicts(m)['pairs'],[])
    def test_conditional_conflict(self):
        m=Model((self.rule('yes',Effect.DUTY,when=P),self.rule('no',Effect.PROHIBITION,when=Q)),AT)
        self.assertEqual(check_model(m)['status'],'sat')
        w=pair_conflicts(m)['pairs'][0]['witness'];self.assertTrue(P.evaluate(w) and Q.evaluate(w))
        self.assertEqual(check_model(m,[P,Q])['status'],'unsat')
    def test_explicit_defeat(self):
        m=Model((self.rule('yes',Effect.DUTY,when=P),self.rule('no',Effect.PROHIBITION,when=Q,defeats=('yes',))),AT)
        self.assertEqual(query(m,A,[P,Q]),'excluded');self.assertEqual(pair_conflicts(m)['pairs'],[])
    def test_defeat_chain(self):
        m=Model((self.rule('first',Effect.DUTY),self.rule('middle',Effect.PROHIBITION,defeats=('first',)),self.rule('last',Effect.DUTY,defeats=('middle',))),AT)
        self.assertEqual(query(m,A),'forced');self.assertTrue(m.triggers()['first'].evaluate({}))
    def test_defeat_cycle(self):
        with self.assertRaises(ValueError):Model((self.rule('a',Effect.DUTY,defeats=('b',)),self.rule('b',Effect.PROHIBITION,defeats=('a',))),AT)
    def test_invalid_defeat(self):
        with self.assertRaises(ValueError):Model((self.rule('a',Effect.DUTY,defeats=('nonexistent',)),),AT)
    def test_compare_equivalent(self):self.assertEqual(compare_triggers(P|Q,Q|P)['status'],'unsat')
    def test_compare_divergent(self):self.assertEqual(compare_triggers(P,P|Q)['status'],'sat')
    def test_open_world(self):self.assertEqual(query(Model((),AT),P),'undetermined')
    def test_same_predicate_different_actor(self):
        y=Atom(Sort.ACTION,'other','do_thing','case','day')
        m=Model((self.rule('a',Effect.DUTY),self.rule('b',Effect.PROHIBITION,y)),AT)
        self.assertEqual(check_model(m)['status'],'sat')
    def test_grounded_cases(self):
        r=run(json.loads((ROOT/'results/semantic-v2-sources.json').read_text()));self.assertEqual(r['passed'],r['total']);self.assertEqual(r['synthetic_threshold_difference']['status'],'sat')
    def test_holiday(self):
        holidays={date(2026,12,25),date(2026,12,26)};first=min(holidays)
        self.assertEqual(holiday_extension(first,holidays.__contains__),date(2026,12,27));self.assertEqual(holiday_extension(first,holidays.__contains__,True),first)
    def test_holiday_bound(self):
        with self.assertRaises(ValueError):holiday_extension(AT,lambda _:True,max_days=2)
    def test_clear_days(self):self.assertEqual(days_between(date(2026,12,1),date(2026,12,10),True),8)
    def test_ordinary_days(self):self.assertEqual(days_between(date(2026,12,1),date(2026,12,10)),9)
    def test_inclusive(self):self.assertEqual(inclusive_period(AT,AT),1)
    def test_tax_identity(self):self.assertEqual(str(taxable_income_identity('100.25','10.00','5.10')),'105.15')
    def test_quoted_context(self):self.assertEqual(classify('quoted_amendment','present','Paragraph','shall pay')[0],'excluded_context')
    def test_repealed(self):self.assertEqual(classify('body','repealed','Section','shall pay')[0],'excluded_status')
    def test_no_text(self):self.assertEqual(classify('body','present','Section','')[0],'structural_container')
    def test_candidate_not_verified(self):self.assertEqual(classify('body','present','Section','shall pay')[0],'candidate')
    def test_unknown_text(self):self.assertEqual(classify('body','present','Paragraph','Red car')[0],'unclassified_text')
    def test_solver_against_exhaustive_oracle(self):
        rng=random.Random(20261208);atoms=[F(str(i)) for i in range(6)];ps=[prop(x) for x in atoms]
        def expr(depth):
            if depth==0 or rng.random()<0.3:return rng.choice([*ps,TRUE,FALSE])
            x=expr(depth-1)
            if rng.random()<0.3:return ~x
            y=expr(depth-1);return (x&y) if rng.random()<0.5 else (x|y)
        for i in range(500):
            fs=tuple(expr(4) for _ in range(rng.randrange(1,5)))
            oracle=any(all(f.evaluate(dict(zip(atoms,bits))) for f in fs) for bits in itertools.product((False,True),repeat=len(atoms)))
            self.assertEqual(solve(fs)['status'],'sat' if oracle else 'unsat',f'case {i}')

if __name__=='__main__':unittest.main()
