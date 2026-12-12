import base64
SRC=base64.b64decode('aHR0cHM6Ly9ib25hZGkuY29tLnVh').decode()  # сайт поставщика (фото и разделы)
import json,sys,re,collections,urllib.request,concurrent.futures as cf
m=json.load(open(sys.argv[1]))['items'];rows=json.load(open(sys.argv[2]))
fold=collections.defaultdict(collections.Counter);allf=collections.Counter()
for a,it in m.items():
    f=it['img'].rsplit('/',1)[0];allf[f]+=1
    fold[a.split('-')[0][:3]][f]+=1
def ok(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(SRC+u,method='HEAD',headers={'User-Agent':'Mozilla/5.0'}),timeout=20)
        return r.status==200 and 'image' in r.headers.get('Content-Type','')
    except Exception: return False
def find(a):
    fn=a.replace('-','_')
    cands=[f for f,_ in fold[a.split('-')[0][:3]].most_common(6)]
    for f in cands:
        for ext in ('jpg',):
            u=f'{f}/{fn}.{ext}'
            if ok(u): return a,u
    return a,None
miss=[r['art'] for r in rows if not r['hit']]
found={}
with cf.ThreadPoolExecutor(8) as ex:
    for a,u in ex.map(find,miss):
        if u: found[a]=u
print(len(miss),len(found))
json.dump(found,open(sys.argv[3],'w'))
