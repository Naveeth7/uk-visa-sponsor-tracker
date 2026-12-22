"""Normalize the original Home Office FOI annexes without reconstructing suppression."""
import argparse, gzip, json
from pathlib import Path
import openpyxl
def parse(path, sheet, header, years):
    w=openpyxl.load_workbook(path,read_only=True,data_only=True)
    try:
        s=w[sheet]; h=next(s.iter_rows(min_row=header,max_row=header,values_only=True))
        assert 'organisation name' in str(h[2]).lower()
        if years==4: assert list(map(str,h[3:7]))==['2021','2022','2023','2024']
        result={}
        for r in s.iter_rows(min_row=header+1,values_only=True):
            if not isinstance(r[2],str) or not r[2].strip() or r[2].strip().lower()=='grand total':continue
            name=r[2].strip()
            vals=list(r[3:3+years])
            if any(v is not None and v!='*' and (type(v)!=int or v<0) for v in vals):raise ValueError((name,vals))
            if name in result:raise ValueError('Duplicate '+name)
            result[name]=vals if years==4 else vals[0]
        return result
    finally:w.close()
def run(assigned,used,out):
    a=parse(assigned,'FOI Data - Skilled Worker',26,4)
    b=parse(used,'FOI Data -  Skilled Worker ',33,1)
    c=parse(assigned,'FOI Data - GBM',28,4)
    d=parse(used,'FOI Data -  ICT GBM',33,1)
    print('FOI rows:',*[len(x) for x in (a,b,c,d)])
    all_names=set(a)|set(b)|set(c)|set(d)
    payload={n:[a.get(n),b.get(n),c.get(n),d.get(n)] for n in sorted(all_names)}
    out.write_bytes(gzip.compress(json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('assigned',type=Path);p.add_argument('used',type=Path);p.add_argument('--output',type=Path,default=Path('data/history.json.gz'));a=p.parse_args();run(a.assigned,a.used,a.output)
