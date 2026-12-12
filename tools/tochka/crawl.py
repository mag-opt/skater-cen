import base64
SRC=base64.b64decode('aHR0cHM6Ly9ib25hZGkuY29tLnVh').decode()  # сайт поставщика (фото и разделы)
import re,html,json,sys,urllib.request,time,concurrent.futures as cf
B=SRC
def get(u):
    for k in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(B+u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode('utf8','ignore')
        except Exception as e: err=e; time.sleep(2)
    print('FAIL',u,err,file=sys.stderr); return ''
home=open(sys.argv[1],encoding='utf8').read()
cats={}
for m in re.finditer(r'<a[^>]*href="(/catalog/[a-z0-9-]+)"[^>]*>(.*?)</a>',home,re.S):
    n=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',m.group(2)))).strip()
    if m.group(1)!='/catalog/all' and (m.group(1) not in cats or (n and not cats[m.group(1)])): cats[m.group(1)]=n
print(len(cats),file=sys.stderr)
card=re.compile(r'class="product-list-item__img".*?src="([^"]+)".*?Артикул:\s*([^<]+?)\s*</div>.*?class="product-list-item__title">\s*(.*?)\s*</a>',re.S)
def crawl(c):
    out=[];seen=set();p=1
    while p<60:
        t=get(c+('' if p==1 else '/page/%d'%p))
        new=0
        for img,art,name in card.findall(t):
            if art in seen: continue
            seen.add(art);new+=1;out.append((art.strip(),img,html.unescape(name).strip()))
        if not new: break
        p+=1
    return c,out
res={}
with cf.ThreadPoolExecutor(6) as ex:
    for c,out in ex.map(crawl,cats):
        for a,img,n in out: res.setdefault(a,{'img':img,'name':n,'cats':[]})['cats'].append(cats[c] or c)
json.dump({'cats':cats,'items':res},open(sys.argv[2],'w'),ensure_ascii=False)
print(len(res),file=sys.stderr)
