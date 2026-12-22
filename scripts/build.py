"""Build a static dashboard snapshot from a Home Office CSV and optional evidence."""
import argparse, csv, gzip, io, json, re, collections, pathlib, urllib.request, html, datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
URL='https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers'
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'UKSponsorTracker/1.0 (public register refresh)'})
    with urllib.request.urlopen(req,timeout=90) as response:
        return response.read(40_000_000)
def download():
    page=get(URL).decode()
    links=re.findall(r'href="([^"]+\.csv(?:\?[^"]*)?)"',page,re.I)
    urls=[html.unescape(x) for x in links if x.startswith('https://assets.publishing.service.gov.uk/')]
    if len(set(urls))!=1: raise ValueError('Expected one official CSV attachment; inspect register page')
    url=urls[0]
    matches=re.search(r'(\d{4}-\d{2}-\d{2})',url)
    if not matches: raise ValueError('No publication date in attachment URL; check source manually')
    return get(url),matches.group(1),url
def read_register(raw):
    if raw[:2]==b'\x1f\x8b': raw=gzip.decompress(raw)
    rows=csv.DictReader(io.StringIO(raw.decode('utf-8-sig',errors='replace'),newline=''))
    required=['Organisation Name','Town/City','County','Type & Rating','Route']
    if not rows.fieldnames or not set(required)<=set(rows.fieldnames): raise ValueError('Unexpected source columns')
    records={}
    for r in rows:
        if None in r or any(r[k] is None for k in required): raise ValueError('Malformed CSV row')
        n,t,c,rate,route=(r[k].strip() for k in required)
        if not n or not route or not rate: raise ValueError('Missing required sponsor field')
        records.setdefault((n,t,c),set()).add((route,rate))
    return [[n,t,c,sorted(routes)] for (n,t,c),routes in sorted(records.items(),key=lambda x:tuple(v.casefold() for v in x[0]))]
def evidence(path):
    if not path.exists():return {}
    out=collections.defaultdict(list)
    seen=set()
    with path.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            name,year,metric,route,soc,occupation,count,source=(r[k].strip() for k in ('organisation','year','metric','route','soc','occupation','count','source'))
            if not name or not re.fullmatch(r'20\d{2}(?:-20\d{2})?',year) or metric not in ('assigned','used','granted','applications') or route not in ('Skilled Worker','Skilled Worker / Tier 2') or not source.startswith('https://') or not re.fullmatch(r'\d+\+?|1-5|0-5',count) or (soc and not re.fullmatch(r'\d{4}',soc)) or bool(soc)!=bool(occupation):
                raise ValueError('Invalid evidence row: '+str(r))
            key=(name,year,metric,route,soc)
            if key in seen: raise ValueError('Duplicate evidence row: '+str(key))
            seen.add(key)
            out[name].append([year,metric,soc,occupation,count,source,route])
    return out
def build(raw,date,source,output,evidence_path,minimum=10000,history_path=None):
    rows=read_register(raw)
    if len(rows)<minimum:raise ValueError('Register unexpectedly small')
    counts=collections.Counter(r[0] for r in rows)
    ev=evidence(evidence_path)
    matched={name:items for name,items in ev.items() if counts[name]==1}
    history_raw=json.loads(gzip.decompress(history_path.read_bytes())) if history_path and history_path.exists() else {}
    history={name:items for name,items in history_raw.items() if counts[name]==1}
    doc={'history':history,'date':date,'source':source,'records':rows,'evidence':matched,'counts':{'locations':len(rows),'names':len({r[0].casefold() for r in rows}),'skilledNames':len({r[0].casefold() for r in rows if any(a[0]=='Skilled Worker' for a in r[3])}),'skilledLocations':sum(any(a[0]=='Skilled Worker' for a in r[3]) for r in rows),'evidenceNames':len(set(matched)|set(history)),'primaryNames':len(history),'skilledHistoryNames':sum(v[0] is not None or v[1] is not None for v in history.values())}}
    output.parent.mkdir(parents=True,exist_ok=True)
    tmp=output.with_suffix('.tmp')
    tmp.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    tmp.replace(output)
    print(doc['counts'])
    return doc
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--refresh',action='store_true');p.add_argument('--input',type=pathlib.Path,default=ROOT/'data/register.csv.gz');p.add_argument('--date',default='2026-12-17');p.add_argument('--output',type=pathlib.Path,default=ROOT/'site/register.json');p.add_argument('--evidence',type=pathlib.Path,default=ROOT/'data/evidence.csv');a=p.parse_args()
    raw,date,source=download() if a.refresh else (a.input.read_bytes(),a.date,URL)
    datetime.date.fromisoformat(date)
    build(raw,date,source,a.output,a.evidence,history_path=ROOT/'data/history.json.gz')
