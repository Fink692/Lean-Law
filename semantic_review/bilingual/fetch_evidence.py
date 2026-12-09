from pathlib import Path
import concurrent.futures,urllib.request,hashlib,json,datetime
OUT=Path(__file__).resolve().parent
URLS={
 'tobacco-consolidation.pdf':'https://laws-lois.justice.gc.ca/PDF/SOR-86-239.pdf',
 'tobacco-eng.html':'https://laws-lois.justice.gc.ca/eng/regulations/SOR-86-239/section-4.html?wbdisable=true',
 'tobacco-fra.html':'https://laws-lois.justice.gc.ca/fra/reglements/DORS-86-239/page-1.html',
 'g2-12006-collection2017.pdf':'https://publications.gc.ca/collections/collection_2017/spac-pspc/SP2-2-120-6.pdf',
 'g2-12006-collection2016.pdf':'https://publications.gc.ca/collections/collection_2016/spac-pspc/SP2-2-120-6.pdf',
 'g2-12006-gazette.pdf':'https://gazette.gc.ca/rp-pr/p2/1986/1986-03-12/pdf/g2-12006.pdf',
}
def get(item):
 name,url=item
 try:
  response=urllib.request.urlopen(url,timeout=45);raw=response.read()
  if name.endswith('.pdf') and not raw.startswith(b'%PDF'):raise ValueError('not PDF')
  (OUT/name).write_bytes(raw)
  return dict(name=name,url=url,final_url=response.url,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),status='saved',fetched_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 except Exception as e:return dict(name=name,url=url,status='failed',error=str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 items=list(ex.map(get,URLS.items()))
(OUT/'fetched_evidence.json').write_text(json.dumps(items,indent=2)+'\n')
for item in items:print(json.dumps(item))
