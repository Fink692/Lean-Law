"""Read-only discovery heuristic; differing tokens are leads, not legal findings."""
from pathlib import Path
import sqlite3,json,re,collections,hashlib,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
DB=ROOT/'data/canada-final.sqlite'
number_re=re.compile(r'(?<![A-Za-zÀ-ÿ0-9])\d+(?:(?:[,\.]\d+)|(?:[\u00a0\u202f ]\d{3}(?!\d)))*(?![0-9])')
def numbers(text,lang):
    result=[]
    for m in number_re.finditer(text):
        value=m.group().replace(' ','').replace('\u00a0','').replace('\u202f','')
        value=value.replace(',','') if lang=='eng' else value.replace(',','.')
        try: value=str(float(value)).removesuffix('.0')
        except ValueError: pass
        result.append(value)
    return collections.Counter(result)

def main():
    c=sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True);c.row_factory=sqlite3.Row
    docs={r['doc_id']:dict(r) for r in c.execute('SELECT * FROM documents')}
    lk={json.loads(d['attributes_json']).get('lookup',{}).get('lookup_id'):i for i,d in docs.items()}
    stats=collections.Counter();leads=[]
    query="SELECT node_id,doc_id,parent_id,kind,label,citation,section_label,region,status,own_text,text_sha256,source_xpath,source_line FROM nodes WHERE doc_id=? AND region='body' AND status IN ('present','present_in_consolidation') AND length(own_text)>0"
    for enid,d in docs.items():
        if d['language']!='eng': continue
        frid=enid.replace('eng:','fra:',1)
        if frid not in docs: frid=lk.get(json.loads(d['attributes_json']).get('lookup',{}).get('other_language_id'))
        if not frid:stats['no_paired_doc']+=1;continue
        en=list(c.execute(query,(enid,)));fr=list(c.execute(query,(frid,)))
        dfr=collections.defaultdict(list)
        for n in fr:dfr[(n['citation'],n['kind'])].append(n)
        den=collections.Counter((n['citation'],n['kind']) for n in en)
        for a in en:
            key=(a['citation'],a['kind'])
            if den[key]!=1 or len(dfr[key])!=1:stats['not_unique_aligned_node']+=1;continue
            b=dfr[key][0];stats['aligned_node_pairs']+=1
            ta,tb=a['own_text'],b['own_text'];na,nb=numbers(ta,'eng'),numbers(tb,'fra')
            if na==nb:continue
            stats['numeric_token_difference']+=1
            ea,eb=na-nb,nb-na
            score=0
            if ea and eb:score+=10
            if len(ta)<800 and len(tb)<900:score+=5
            if sum(na.values())==sum(nb.values()):score+=4
            if len(ea)==len(eb)==1:score+=3
            if re.search(r'days?|months?|years?|hours?|weeks?|%|kg|mm|cent|metres?|litres?|than|exceed|least|maximum|minimum|dollars',ta,re.I):score+=5
            if a['kind'] in ('Paragraph','Subparagraph','Clause','Subsection'):score+=2
            if re.search(r'latitude|longitude|north|south|lot |concession|CAN/|ISO |[A-Za-z] ?\d{2}\b',ta,re.I):score-=8
            leads.append(dict(score=score,english_only=dict(ea),french_only=dict(eb),english=dict(a),french=dict(b),title=d['title'],english_source_path=d['source_path'],french_source_path=docs[frid]['source_path'],english_source_sha256=d['source_sha256'],french_source_sha256=docs[frid]['source_sha256'],english_source_url=d['source_url'],french_source_url=docs[frid]['source_url']))
        stats['paired_documents']+=1
    leads.sort(key=lambda x:-x['score'])
    (OUT/'numeric_leads.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in leads))
    (OUT/'numeric_scan_statistics.json').write_text(json.dumps(dict(stats),indent=2)+'\n')
    print(json.dumps(dict(stats)))
    for n in leads[:100]:
        print('\n',n['score'],n['english']['doc_id'],n['english']['citation'],n['title'],n['english_only'],n['french_only'])
        print('EN:',n['english']['own_text'])
        print('FR:',n['french']['own_text'])
if __name__=='__main__':main()
