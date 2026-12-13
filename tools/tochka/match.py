import base64
SRC=base64.b64decode('aHR0cHM6Ly9ib25hZGkuY29tLnVh').decode()  # сайт поставщика (фото и разделы)
# Excel из 1С → rows.json (только товары в наличии).
# Запуск: python3 match.py <Excel> src/map.json rows.json [sales.json]
# Колонки: C штрихкод, D название, J артикул, L цена, N остаток.
# Акционные цены (d) берутся из sales.json (по штрихкоду+артикулу), пока 1С не выгружает их отдельной колонкой.
import openpyxl,sys,json,os
m=json.load(open(sys.argv[2]))['items']
ws=openpyxl.load_workbook(sys.argv[1],data_only=True).active
sales={}
if len(sys.argv)>4 and os.path.exists(sys.argv[4]):
    for r in json.load(open(sys.argv[4])):
        if r.get('d'): sales[(str(r['bc']),r['art'])]=r['d']
def num(v):
    if v in (None,''): return None
    if isinstance(v,(int,float)): return float(v)
    try: return float(str(v).replace('\xa0','').replace(' ','').replace(',','.'))
    except ValueError: return None
rows=[];miss=[];skip=0
for r in ws.iter_rows(values_only=True):
    if len(r)<14 or not r[3] or num(r[11]) is None: continue
    if (num(r[13]) or 0)<=0: skip+=1; continue
    a=str(r[9] or '').strip()
    it=m.get(a)
    rows.append(dict(bc=r[2],name=r[3],art=a,p=num(r[11]),d=sales.get((str(r[2]),a)),hit=bool(it)))
    if not it: miss.append((a,r[3]))
print('в наличии:',len(rows),'нет в наличии:',skip,'найдено у поставщика:',sum(x['hit'] for x in rows),'акций:',sum(1 for x in rows if x['d']))
print('нет у поставщика (первые 25):',miss[:25])
json.dump(rows,open(sys.argv[3],'w'),ensure_ascii=False)
