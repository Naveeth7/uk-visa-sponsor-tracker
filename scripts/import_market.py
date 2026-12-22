"""Aggregate official matched entry clearance grants from the Home Office SOC 2020 workbook."""
import json,sys,collections
from pathlib import Path
import openpyxl
def run(path,out):
    w=openpyxl.load_workbook(path,data_only=True,read_only=True)
    s=w['Data_Occ_D02']; rows=s.iter_rows(min_row=4,values_only=True)
    assert next(rows)[-1]=='Grants'
    periods=['2025 Q4','2026 Q1','2026 Q2','2026 Q3']
    previous=['2024 Q4','2025 Q1','2025 Q2','2025 Q3']
    groups={k:collections.Counter() for k in ['minor','unit','industry','previous_minor']}
    totals=collections.Counter()
    for year,q,nat,region,typ,route,industry,major,sub,minor,unit,count in rows:
        if route!='Skilled Worker':continue
        if not isinstance(count,int):raise ValueError(count)
        if q in periods:
            totals[q]+=count
            for k,v in [('minor',minor),('unit',unit),('industry',industry)]:groups[k][v or '*']+=count
        if q in previous:groups['previous_minor'][minor or '*']+=count
    w.close()
    assert sum(totals.values())>20000
    result={'period':'Year ending September 2026','source':'https://www.gov.uk/government/statistical-data-sets/immigration-system-statistics-data-tables','quarterTotals':dict(totals),'groups':{k:v.most_common() for k,v in groups.items()}}
    out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')))
    print(totals,groups['minor'].most_common(5),groups['unit'].most_common(5))
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
