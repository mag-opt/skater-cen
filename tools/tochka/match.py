import base64
SRC=base64.b64decode('aHR0cHM6Ly9ib25hZGkuY29tLnVh').decode()  # сайт поставщика (фото и разделы)
import openpyxl,sys,json,re
m=json.load(open(sys.argv[2]))['items']
ws=openpyxl.load_workbook(sys.argv[1],data_only=True).active
def num(v):
    if v in (None,''): return None
    if isinstance(v,(int,float)): return float(v)
    return float(str(v).replace('\xa0','').replace(' ','').replace(',','.'))
rows=[];miss=[]
for r in ws.iter_rows(values_only=True):
    if not r[3]: continue
    a=str(r[9] or '').strip()
    it=m.get(a)
    rows.append(dict(bc=r[2],name=r[3],art=a,p=num(r[11]),d=num(r[13]),hit=bool(it)))
    if not it: miss.append((a,r[3]))
print(len(rows),sum(x['hit'] for x in rows));print(miss[:25])
json.dump(rows,open(sys.argv[3],'w'),ensure_ascii=False)
