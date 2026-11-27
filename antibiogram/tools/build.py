import json, sys
R = json.load(open('rows.json'))
code = open('tools/parse.py').read()
PER = {'Q4':'ต.ค.–ธ.ค.','Q1':'ม.ค.–มี.ค.','Q2':'เม.ย.–มิ.ย.','H2':'ก.ค.–ธ.ค.'}
ORD = {'Q4':4,'Q1':1,'Q2':2,'H2':3}
ast = [dict(year=r['y'], period=r['p'], specimen=r['s'], organism=r['o'], antibiotic=r['a'], tested=r['n'], susceptible=r['S'], pct=r['pct']) for r in R if r['a']!='__ISO__']
iso = [dict(year=r['y'], period=r['p'], specimen=r['s'], organism=r['o'], isolates=r['n']) for r in R if r['a']=='__ISO__']
src = 'SCH_Antibiogram_Oct-Dec_2024.xls, _Jan-Mar_2025.xls, _Apr-Jun_2025.xls, _Jul-Dec_2025.xls, _Jan-Jun_2026.xls, _All_specimen_July-Dec2026.xls'
json.dump({'rows': ast, 'meta': [{'label':'parse.py','value':code,'type':'code','lang':'python'},{'label':'Input','value':src}]}, open('ast.json','w'), ensure_ascii=False, separators=(',',':'))
json.dump({'rows': iso, 'meta': [{'label':'parse.py','value':code,'type':'code','lang':'python'},{'label':'Input','value':src}]}, open('isolates.json','w'), ensure_ascii=False, separators=(',',':'))
print(len(ast), len(iso))
