"""Extract top ONS skill clusters by occupation, not visa sponsorship counts."""
import json,sys,collections
from pathlib import Path
import openpyxl
w=openpyxl.load_workbook(sys.argv[1],read_only=True,data_only=True)
s=w['Table 4'];rs=s.iter_rows(min_row=6,max_row=350,values_only=True)
titles=next(rs);codes=next(rs)
out={}
for i,c in enumerate(codes):
    if type(c)==int and 1000<=c<=9999:out[str(c)]=[titles[i],[]]
for r in rs:
    if not isinstance(r[2],str) or not r[2].startswith('SCO'):continue
    for i,c in enumerate(codes):
        if str(c) in out and isinstance(r[i],(int,float)) and r[i]>0:
            out[str(c)][1].append([r[3],round(r[i]*100,2)])
for v in out.values():v[1]=sorted(v[1],key=lambda a:-a[1])[:15]
Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
print(len(out),out.get('2134'));w.close()
