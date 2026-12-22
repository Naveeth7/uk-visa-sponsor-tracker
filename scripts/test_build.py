import pathlib,tempfile,unittest,gzip,json
from build import read_register,build
CSV=b'Organisation Name,Town/City,County,Type & Rating,Route\nTest Ltd,London,,Worker (A rating),Skilled Worker\nTest Ltd,London,,Worker (A rating),Creative Worker\nTest Ltd,Leeds,,Worker (A rating),Skilled Worker\nUniversity X,London,,Worker (A rating),Skilled Worker\n'
class Tests(unittest.TestCase):
    def test_grouping(self):
        a=read_register(CSV);self.assertEqual(len(a),3);self.assertEqual(len(a[1][3]),2)
    def test_ambiguous_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            f=pathlib.Path(d)/'data.csv'; f.write_text('organisation,year,metric,route,soc,occupation,count,source\nTest Ltd,2024,assigned,Skilled Worker,,,1-5,https://example.org\nUniversity X,2024,assigned,Skilled Worker,,,10,https://example.org\n')
            a=build(CSV,'2026-12-17','test',pathlib.Path(d)/'out.json',f,1)
            self.assertNotIn('Test Ltd',a['evidence']);self.assertEqual(a['evidence']['University X'][0][4],'10')
    def test_primary_history(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d); f=root/'history.json.gz'
            f.write_bytes(gzip.compress(json.dumps({'Test Ltd':[[2,3,4,5],12,None,None],'University X':[['*',None,8,10],20,None,None]}).encode()))
            a=build(CSV,'2026-12-17','test',root/'out.json',root/'missing.csv',1,history_path=f)
            self.assertNotIn('Test Ltd',a['history'])
            self.assertEqual(a['history']['University X'],[['*',None,8,10],20,None,None])
            self.assertEqual(a['counts']['primaryNames'],1)
    def test_invalid(self):
        with self.assertRaises(ValueError):read_register(b'invalid\nabc')
if __name__=='__main__':unittest.main()
