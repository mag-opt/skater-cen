import base64
SRC=base64.b64decode('aHR0cHM6Ly9ib25hZGkuY29tLnVh').decode()  # сайт поставщика (фото и разделы)
import json,sys,re,collections,hashlib,os,io,urllib.request,concurrent.futures as cf
from PIL import Image
mp=json.load(open('src/map.json'))['items'];rows=json.load(open('rows.json'));gs=json.load(open('src/guess.json'))
OUT=sys.argv[1];os.makedirs(OUT+'/ph',exist_ok=True)
# папка фото -> раздел поставщика
fc=collections.defaultdict(collections.Counter)
for it in mp.values(): fc[it['img'].rsplit('/',1)[0]][it['cats'][0]]+=1
SECT=[('figurky','Новорічні фігурки',['фігур','Фігур','ляльки','Янголи','Дітки','анімаційні','статуетки']),('kuli','Ялинкові кулі',['кулі']),
 ('prykrasy','Ялинкові прикраси',['Ялинкові прикраси','Прикраси з дерева']),
 ('svitlo','Гірлянди та LED',['освітлення','Гірлянд','LED']),
 ('yalynky','Ялинки, гілки, вінки',['Ялинки','гілки','вінки']),
 ('dekor','Новорічний декор',['Новорічні квіти','Новорічні кашпо','Новорічні прикраси','Новорічний декор','Стрічки','пакети','Вироби для декорації','птахи']),
 ('svichky','Свічки та свічники',['свічк','Свічники','Свічки']),
 ('servirovka','Новорічна сервіровка',['Новорічне сервірування']),
 ('posud','Посуд',['Блюдо','Тарілки','Чайн','Кухлі','склянки','Глечики','Цукорниці','Піали','Фруктовниці','Маслянки','Жароміцний','Заварн','Чайники','Медівниці','кавові','чашок','Посуд','Серветниці','спецій','тістечок']),
 ('vazy','Вази та кашпо',['Вази','кашпо','Кашпо']),
 ('kvity','Квіти та флористика',['Квіти','Букети','флорист','Флорист','Фрукти','Осіння']),
 ('dim','Для дому',['Рамки','Ємності','Кошики','Скриньки','ванн','Текстиль','Серветки','меблі','підставки','Аксесуари']),
 ('velykden','Великдень',['Великод']),
 ('inshe','Інше',[])]
KW=[('velykden',['яєць','Кролик','Великод','гарбуз']),('svichky',['свічник','Свічник']),('kuli',['куль','куля','кулі','Куля']),('posud',['Чайник','Чашк','чашк','Набір','Етажерка','Фрукт','Медовниця','Тортівниця','Банка','кільце','Підставка під ложку']),('dekor',['пакет','підвіска']),('kuli',['куля','кулі','Куля']),('svitlo',['Гірлянд','LED']),('yalynky',['Гілка','гілка','Вінок','Ялинка']),('svichky',['Свічк','свічк','Свічник']),('vazy',['Ваза','Кашпо']),('kvity',['квітка','Букет','Квітка']),('posud',['Блюдо','Тарілк','Чашк','Кухоль','Салатник','Глечик','Піала','чайник']),('dekor',['Бант','бант','Декор','декор','Будиночок']),('figurky',['Фігур','фігур','Санта'])]
def sect_of_cat(c):
    for k,_,ws in SECT:
        if any(w in c for w in ws): return k
    return None
def sect(r,cat):
    s=sect_of_cat(cat) if cat else None
    if not s:
        for k,ws in KW:
            if any(w in r['name'] for w in ws): return k
    return s or 'inshe'
# stable codes keyed by hashed barcode
cf_path=OUT+'/codes.json'
codes=json.load(open(cf_path)) if os.path.exists(cf_path) else {}
def key(r): return hashlib.sha256(('tch:'+str(r['bc'])+':'+r['art']).encode()).hexdigest()[:16]
nxt=max([int(v) for v in codes.values()]+[0])+1
prev={}  # папки товарів, які вже є на сайті, не міняти (перевірені очима)
if os.path.exists(OUT+'/catalog.json'):
    prev={e['c']:e['s'] for e in json.load(open(OUT+'/catalog.json',encoding='utf8'))['items']}
items=[];private=[];jobs=[]
for r in rows:
    k=key(r)
    if k not in codes: codes[k]=nxt;nxt+=1
    code=codes[k]
    it=mp.get(r['art'])
    img=it['img'] if it else gs.get(r['art'])
    cat=it['cats'][0] if it else (fc[img.rsplit('/',1)[0]].most_common(1)[0][0] if img and fc.get(img.rsplit('/',1)[0]) else None)
    name=(it['name'] if it else re.sub(r'^[*+\-\s]+','',r['name'])).strip()
    name=re.sub(r'\s+оптом$','',name);name=re.sub(r'^[*+\-\s]+','',name);name=name.replace(r['art'],'');name=re.sub(r'\s+',' ',name).rstrip('.').strip()
    p=r['p'];d=r['d'] if r['d'] and r['d']<p else None
    if not p: continue
    sc=prev.get(code) or sect(r,cat)
    if sc=='velykden': continue
    e={'c':code,'n':name,'s':sc,'p':round(p,2)}
    if d: e['d']=round(d,2)
    bcs=re.sub(r'\D','',str(r['bc'] or ''))
    if bcs: e['h']=hashlib.sha256(('tch-bc:'+bcs).encode()).hexdigest()[:10]
    if bcs: e['b']=bcs  # штрихкод у тексті замовлення (рішення Елени 13.12.2026)
    if img: e['i']=1;jobs.append((img,code))
    elif os.path.exists(f'{OUT}/ph/{code}.webp'): e['i']=1  # фото вже є (напр. знайдене раніше guess.py) — не губити
    items.append(e);private.append((code,r['art'],r['bc'],name,p,d))
# Ручні товари (order.json → manual): Елена каже «є в наявності», фото її (ph/<№>.webp), у прайсі їх немає
_op=OUT+'/order.json'
for m in (json.load(open(_op,encoding='utf8')).get('manual',[]) if os.path.exists(_op) else []):
    k='manual:'+str(m['b'])
    if k not in codes: codes[k]=nxt;nxt+=1
    code=codes[k];bcs=re.sub(r'\D','',str(m['b']))
    e={'c':code,'n':m['n'],'s':m['s'],'p':round(m['p'],2),'h':hashlib.sha256(('tch-bc:'+bcs).encode()).hexdigest()[:10],'b':str(m['b'])}  # штрихкод як на ценнику, один в один
    if os.path.exists(f'{OUT}/ph/{code}.webp'): e['i']=1
    items.append(e);private.append((code,'',m['b'],m['n'],m['p'],None))
json.dump(codes,open(cf_path,'w'))
def dl(j):
    img,code=j;fn=f'{OUT}/ph/{code}.webp'
    if os.path.exists(fn): return 1
    try:
        b=urllib.request.urlopen(urllib.request.Request(SRC+img,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()
        im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((720,720))
        im.save(fn,'WEBP',quality=78,method=6);return 1
    except Exception as e: print('ERR',img,e);return 0
with cf.ThreadPoolExecutor(8) as ex: ok=sum(ex.map(dl,jobs))
for e in items:
    if e.get('i') and not os.path.exists(f"{OUT}/ph/{e['c']}.webp"): del e['i']
import datetime
oc_path=OUT+'/order.json'
oc=json.load(open(oc_path)) if os.path.exists(oc_path) else {"section_order":[],"cover":{},"pin":{},"new":[],"new_days":30,"baseline":"","seen":{}}
today=datetime.date.today().isoformat()
for e in items: oc['seen'].setdefault(str(e['c']),today)
lim=(datetime.date.today()-datetime.timedelta(days=oc.get('new_days',30))).isoformat()
for e in items:
    f=oc['seen'][str(e['c'])]
    if e['c'] in oc.get('new',[]) or (f!=oc.get('baseline') and f>=lim): e['nw']=1
for e in items:
    k=str(e['c'])
    if k in oc.get('names',{}): e['n']=oc['names'][k]
    if k in oc.get('move',{}): e['s']=oc['move'][k]
    if e['c'] in oc.get('noimg',[]): e.pop('i',None)
    if e.get('i') and k in oc.get('img_v',{}): e['i']=oc['img_v'][k]  # версія фото
    if e['c'] in oc.get('per_piece',[]): e['u']=1
items=[e for e in items if e['c'] not in oc.get('hide',[])]
for k,n in oc.get('extra_sections',[]):
    if not any(x[0]==k for x in SECT): SECT.append((k,n,[]))
sg=oc.get('sort_groups',{})
def grp(e):
    ws=sg.get(e['s'])
    if not ws: return (0,'')
    # sort_price: у цих папках всередині групи — від дорогих до дешевих (Елена 14.12.2026)
    t=(-e['p'],e['n'].lower()) if e['s'] in oc.get('sort_price',[]) else e['n'].lower()
    for i,w in enumerate(ws):
        # '#1238' — конкретний №; 'Вівц|Овеч' — кілька слів в одній групі
        if w.startswith('#'):
            if e['c']==int(w[1:]): return (i,t)
        elif any(x.lower() in e['n'].lower() for x in w.split('|')): return (i,t)
    return (len(ws),t)
pinpos={}
for sk,lst in oc.get('pin',{}).items():
    for i,c in enumerate(lst): pinpos[c]=(sk,i)
for e in items:
    if e['c'] in pinpos: e['s']=pinpos[e['c']][0]
bot=oc.get('bottom',[])
items.sort(key=lambda e:(0,pinpos[e['c']][1],'') if e['c'] in pinpos else ((1,0,'') if e.get('nw') else ((3,0,e['n'].lower()) if e['c'] in bot else (2,)+grp(e))))
json.dump(oc,open(oc_path,'w'),ensure_ascii=False,indent=0)
so=oc.get('section_order') or []
SECT=sorted(SECT,key=lambda x:so.index(x[0]) if x[0] in so else 99)
used=[k for k,_,_ in SECT if any(e['s']==k for e in items)]
cover={}
for k in used:
    ph=[e for e in items if e['s']==k and e.get('i')]
    ph.sort(key=lambda e:-e['p']);cover[k]=ph[len(ph)//5]['c'] if ph else None
    cc=oc.get('cover',{}).get(k)
    if cc and any(e['c']==cc and e.get('i') for e in items): cover[k]=cc
json.dump({'sections':[[k,n,cover[k]] for k,n,_ in SECT if k in used],'items':items},open(OUT+'/catalog.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(private,open('private_map.json','w'),ensure_ascii=False)
c=collections.Counter(e['s'] for e in items);print(len(items),ok,sum(1 for e in items if 'i' in e),c)
