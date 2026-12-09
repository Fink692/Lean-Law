"""Grounded semantic IR and bounded satisfiability. No automatic interpretation.
Atoms distinguish actual conduct from legal status, entitlements and powers.
UNSAT is computational, not a Lean proof. Unknown is never reported as UNSAT.
"""
from dataclasses import dataclass
from datetime import date
from enum import Enum

class Sort(str, Enum):
    FACT='fact'; ACTION='action'; STATUS='status'; RIGHT='right'; POWER='power'

@dataclass(frozen=True)
class Atom:
    sort: Sort
    subject: str
    predicate: str
    object: str=''
    time: str=''
    def __post_init__(self):
        if not isinstance(self.sort,Sort) or not self.subject or not self.predicate: raise ValueError('invalid atom')
    @property
    def key(self): return (self.sort.value,self.subject,self.predicate,self.object,self.time)

@dataclass(frozen=True)
class Formula:
    op: str
    args: tuple=()
    def __post_init__(self):
        if self.op not in ('atom','true','false','not','and','or'): raise ValueError('invalid operator')
        if self.op=='atom':
            if len(self.args)!=1 or not isinstance(self.args[0],Atom): raise ValueError('invalid atom formula')
        elif self.op in ('true','false'):
            if self.args: raise ValueError('constant has arguments')
        elif (self.op=='not' and len(self.args)!=1) or not all(isinstance(x,Formula) for x in self.args): raise ValueError('invalid arguments')
    def __invert__(self): return Formula('not',(self,))
    def __and__(self,y): return all_of(self,y)
    def __or__(self,y): return any_of(self,y)
    def implies(self,y): return ~self|y
    def evaluate(self,values):
        if self.op=='true': return True
        if self.op=='false': return False
        if self.op=='atom': return values[self.args[0]]
        if self.op=='not': return not self.args[0].evaluate(values)
        if self.op=='and': return all(x.evaluate(values) for x in self.args)
        return any(x.evaluate(values) for x in self.args)

def prop(a): return Formula('atom',(a,))
def all_of(*xs): return Formula('and',xs)
def any_of(*xs): return Formula('or',xs)
TRUE=Formula('true'); FALSE=Formula('false')

class Effect(str, Enum):
    DUTY='duty'; PROHIBITION='prohibition'; CONSTITUTIVE='constitutive'; EXCLUSION='exclusion'; ENTITLEMENT='entitlement'; POWER='power'; PERMISSION='permission'

@dataclass(frozen=True)
class Source:
    document: str
    citation: str
    language: str
    text_sha256: str
    node_id: int
    url: str
    def __post_init__(self):
        if self.language not in ('eng','fra') or not self.document or not self.citation: raise ValueError('missing provenance')
        if len(self.text_sha256)!=64 or any(x not in '0123456789abcdef' for x in self.text_sha256): raise ValueError('invalid hash')

@dataclass(frozen=True)
class Rule:
    id: str
    effect: Effect
    outcome: Atom
    sources: tuple[Source,...]
    when: Formula=TRUE
    scope: Formula=TRUE
    exception: Formula=FALSE
    start: date|None=None
    end: date|None=None # exclusive
    defeats: tuple[str,...]=()
    notes: str=''
    def __post_init__(self):
        if not self.id or not self.sources: raise ValueError('rule needs source')
        if self.start and self.end and self.start>=self.end: raise ValueError('empty interval')
        allowed={Effect.DUTY:{Sort.ACTION},Effect.PROHIBITION:{Sort.ACTION},Effect.CONSTITUTIVE:{Sort.STATUS,Sort.FACT},Effect.EXCLUSION:{Sort.STATUS,Sort.FACT,Sort.RIGHT,Sort.POWER},Effect.ENTITLEMENT:{Sort.RIGHT},Effect.PERMISSION:{Sort.RIGHT},Effect.POWER:{Sort.POWER}}
        if self.outcome.sort not in allowed[self.effect]: raise ValueError('incompatible effect and atom')
    @property
    def consequence(self):
        p=prop(self.outcome)
        return ~p if self.effect in (Effect.PROHIBITION,Effect.EXCLUSION) else p
    def raw_trigger(self,at):
        if (self.start and at<self.start) or (self.end and at>=self.end): return FALSE
        return self.scope & self.when & ~self.exception

@dataclass(frozen=True)
class Model:
    rules: tuple[Rule,...]
    at: date
    assumptions: tuple[Formula,...]=()
    scope_note: str=''
    def __post_init__(self):
        ids={r.id:r for r in self.rules}
        if len(ids)!=len(self.rules): raise ValueError('duplicate rules')
        visiting=set(); done=set()
        def visit(i):
            if i in visiting: raise ValueError('cyclic defeat')
            if i in done:return
            visiting.add(i)
            for t in ids[i].defeats:
                if t not in ids or ids[i].outcome!=ids[t].outcome or ids[i].consequence==ids[t].consequence: raise ValueError('invalid explicit defeat')
                visit(t)
            visiting.remove(i);done.add(i)
        for i in ids: visit(i)
    def triggers(self):
        rules={r.id:r for r in self.rules}; superior={i:[] for i in rules}
        for r in self.rules:
            for t in r.defeats: superior[t].append(r.id)
        cache={}
        def get(i):
            if i not in cache:cache[i]=rules[i].raw_trigger(self.at)&~any_of(*(get(j) for j in superior[i]))
            return cache[i]
        return {i:get(i) for i in rules}
    def constraints(self):
        t=self.triggers();return (*self.assumptions,*(t[r.id].implies(r.consequence) for r in self.rules))

class CNF:
    def __init__(self):self.ids={};self.atoms={};self.clauses=[];self.n=0
    def new(self):self.n+=1;return self.n
    def encode(self,f):
        if f in self.ids:return self.ids[f]
        if f.op=='not':return -self.encode(f.args[0])
        if f.op=='atom':
            v=self.new();self.atoms[v]=f.args[0]
        else:
            vs=[self.encode(x) for x in f.args];v=self.new()
            if f.op=='true':self.clauses.append((v,))
            elif f.op=='false':self.clauses.append((-v,))
            elif f.op=='and':self.clauses.extend((-v,x) for x in vs);self.clauses.append((v,*(-x for x in vs)))
            elif f.op=='or':self.clauses.extend((v,-x) for x in vs);self.clauses.append((-v,*vs))
        self.ids[f]=v;return v
    def add(self,f):self.clauses.append((self.encode(f),))

class BudgetExceeded(Exception):pass

def solve(formulas,budget=100000):
    fs=tuple(formulas);cnf=CNF()
    try:
        for f in fs:cnf.add(f)
    except RecursionError:return {'status':'unknown','reason':'formula depth'}
    remaining=budget
    def simplify(cs,lit):return [tuple(x for x in c if x!=-lit) for c in cs if lit not in c]
    def search(cs,values):
        nonlocal remaining
        while True:
            remaining-=1
            if remaining<0:raise BudgetExceeded
            if not cs:return values
            if any(not c for c in cs):return None
            unit=next((c[0] for c in cs if len(c)==1),None)
            if unit is None:break
            if abs(unit) in values and values[abs(unit)]!=(unit>0):return None
            values[abs(unit)]=unit>0;cs=simplify(cs,unit)
        lit=min(cs,key=len)[0]
        for l in (lit,-lit):
            trial=dict(values);trial[abs(l)]=l>0
            out=search(simplify(cs,l),trial)
            if out is not None:return out
        return None
    try:values=search(cnf.clauses,{})
    except (RecursionError,BudgetExceeded):return {'status':'unknown','reason':'resource limit'}
    if values is None:return {'status':'unsat','steps':budget-remaining}
    witness={a:values.get(v,False) for v,a in cnf.atoms.items()}
    if not all(f.evaluate(witness) for f in fs):raise AssertionError('invalid SAT witness')
    return {'status':'sat','witness':witness,'steps':budget-remaining}

def check_model(model,extra=(),budget=100000):
    extra=tuple(extra);background=solve((*model.assumptions,*extra),budget)
    if background['status']!='sat':return {'status':'invalid_or_unknown_background','background':background['status']}
    return solve((*model.constraints(),*extra),budget)

def query(model,p,extra=(),budget=100000):
    extra=tuple(extra);base=check_model(model,extra,budget)
    if base['status']=='unsat':return 'inconsistent'
    if base['status']!='sat':return 'unknown'
    yes=solve((*model.constraints(),*extra,p),budget)['status'];no=solve((*model.constraints(),*extra,~p),budget)['status']
    if 'unknown' in (yes,no):return 'unknown'
    if yes=='sat' and no=='unsat':return 'forced'
    if no=='sat' and yes=='unsat':return 'excluded'
    if yes==no=='sat':return 'undetermined'
    raise AssertionError('inconsistent query')

def compare_triggers(left,right,assumptions=(),budget=100000):
    assumptions=tuple(assumptions)
    if solve(assumptions,budget)['status']!='sat':return {'status':'invalid_or_unknown_background'}
    return solve((*assumptions,(left&~right)|(~left&right)),budget)

def pair_conflicts(model,budget=100000):
    triggers=model.triggers();facts=[r for r in model.rules if r.outcome.sort in (Sort.STATUS,Sort.FACT)]
    base=(*model.assumptions,*(triggers[r.id].implies(r.consequence) for r in facts))
    if solve(base,budget)['status']!='sat':return {'status':'invalid_or_unknown_background','pairs':[]}
    groups={}
    for r in model.rules:groups.setdefault(r.outcome,[]).append(r)
    pairs=[];unknown=0
    for group in groups.values():
        if group[0].outcome.sort in (Sort.STATUS,Sort.FACT):continue
        for i,r in enumerate(group):
            for s in group[i+1:]:
                if r.consequence==s.consequence:continue
                result=solve((*base,triggers[r.id],triggers[s.id]),budget)
                if result['status']=='sat':pairs.append({'rules':[r.id,s.id],'witness':result['witness']})
                elif result['status']=='unknown':unknown+=1
    return {'status':'complete_for_pairs' if not unknown else 'partial','pairs':pairs,'unknown_pairs':unknown}
