// Умный поиск каталогов: русский, украинский, английский, транслит, чужая раскладка, опечатки, сокращения.
var SS=(function(){
var CY={'а':'a','б':'b','в':'v','г':'g','ґ':'g','д':'d','е':'e','ё':'e','є':'e','э':'e','ж':'zh','з':'z','и':'i','і':'i','ї':'i','ы':'i','й':'i','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'h','ц':'ts','ч':'ch','ш':'sh','щ':'sh','ъ':'','ь':'','ю':'iu','я':'ia'};
var EN='qwertyuiop[]asdfghjkl;\'zxcvbnm,.`', RU='йцукенгшщзхъфывапролджэячсмитьбюё';
var C2L={'а':'a','в':'b','е':'e','к':'k','м':'m','н':'h','о':'o','р':'p','с':'c','т':'t','у':'y','х':'x','і':'i'},L2C={'a':'а','b':'в','e':'е','k':'к','m':'м','h':'н','o':'о','p':'р','c':'с','t':'т','y':'у','x':'х','i':'і'};
function lay(w,a,b){var o='',k,c;for(k=0;k<w.length;k++){c=a.indexOf(w.charAt(k));o+=c<0?w.charAt(k):b.charAt(c)}return o}
// слово, где смешаны русские и латинские буквы (в 1С так бывает), приводим к одному алфавиту
function mix(w){var l=(w.match(/[a-z]/g)||[]).length,c=(w.match(/[а-яіїєґ]/g)||[]).length;if(!l||!c)return w;
  if(w.charAt(0)==='я'&&c===1&&l>2)return w.slice(1);
  return w.split('').map(function(x){return l>=c?(C2L[x]||x):(L2C[x]||x)}).join('')}
function norm(s){s=' '+s.toLowerCase().replace(/ё/g,'е').replace(/[’'`"«»“”]/g,'')+' ';
  s=s.replace(/h\s?&\s?sh?(?![a-z])/g,' head shoulders ').replace(/([^а-яіїєґ])т\s?[\/.]\s?б(?![а-яіїєґ])/g,'$1туалетная бумага ').replace(/([^а-яіїєґ])ж\s?[\/.]\s?м(?![а-яіїєґ])/g,'$1жидкое мыло ').replace(/([^а-яіїєґ])[зз]\s?\/\s?п(?![а-яіїєґ])/g,'$1зубная паста ').replace(/([^а-яіїєґ])ш-нь/g,'$1шампунь ').replace(/([^а-яіїєґ])тб(?![а-яіїєґ])/g,'$1туалетная бумага ');
  return s.replace(/(\d),(\d)/g,'$1.$2').replace(/([a-zа-яіїєґ])(\d)/g,'$1 $2').replace(/(\d)([a-zа-яіїєґ])/g,'$1 $2').replace(/\.(?=\D|$)/g,' ').replace(/(\D)\./g,'$1 ')}
function sk(w){var o='',k,c,t;for(k=0;k<w.length;k++){c=w.charAt(k);t=CY[c];o+=t===undefined?c:t}
  return o.replace(/ea/g,'e').replace(/o[ou]/g,'u').replace(/ph/g,'f').replace(/ck/g,'k').replace(/q/g,'k').replace(/c(?!h)/g,'k').replace(/w/g,'v').replace(/x/g,'ks').replace(/[yj]/g,'i').replace(/kh/g,'h').replace(/ts/g,'c').replace(/(.)\1+/g,'$1')}
function toks(s){return norm(s).split(/[^0-9a-zа-яіїєґ.]+/).map(function(x){return mix(x.replace(/^\.+|\.+$/g,''))}).filter(function(x){return x})}
function ped(q,t,m){var n=q.length,L=Math.min(t.length,n+m),i,j,prev=[],cur,best=99,mn;for(j=0;j<=L;j++)prev[j]=j;
  for(i=1;i<=n;i++){cur=[i];mn=i;for(j=1;j<=L;j++){cur[j]=Math.min(prev[j]+1,cur[j-1]+1,prev[j-1]+(q.charAt(i-1)===t.charAt(j-1)?0:1));if(cur[j]<mn)mn=cur[j]}if(mn>m)return 99;prev=cur}
  for(j=Math.max(0,n-m);j<=L;j++)if(prev[j]<best)best=prev[j];return best}
// одно понятие = одна строка; «=» — только слово целиком
var CON=('салфет серветк =салф =серв =вл.салф napkin wipe tissue serviette|влаж волог =вл =вол =волог =wet moist|туалетн =туал =туалет toilet =wc|бумаг папір папер =бум paper|платк платоч хустк хустин =плат handkerchief hanky|полотен рушник =полот towel|'+
'шампун =шамп =шам shampoo|бальзам =бальз balsam balm|кондиционер кондиціонер =конд =кондиц ополаск ополіск =опол conditioner softener|мыло =мыла =мылом =мило =мила soap|жидк рідк рідин liquid|хозяйств господарськ =хоз =госп household|'+
'порош =пор powder|стирк стирал прання пральн =стир =стирки laundry washing detergent|капсул =капс =подс capsul =pods|гель =геля =гелі =gel|отбелив відбілю =белизна =білизна bleach|пятновывод плямовивід =пятн stain|'+
'посуд =посуды dish|средств засіб засоб чист =ср cleaner cleaning|чищен чистящ очищен очисн очиститель|унитаз унітаз =унит|стекл скла =скло =стек =скл =стекла =стекол glass window|пола =пол =полов підлог =підлоги floor|кухн =кух kitchen|ванн =ван bath bathroom|'+
'освежит освіжу =освеж =осв =освіж freshener|воздух повітр =air|аромат парфум духи =парф perfume parfum fragrance|диффузор дифузор diffuser|туалетнаявода туалетнавода =edt =edp|мусор сміт =мус trash garbage rubbish|пакет =пак мешк мішк мішок bag|'+
'перчат рукавич рукавиц =рукав glove|губк спонж sponge|тряпк ганчір мікрофібр микрофибр cloth rag microfiber microfibre|швабр =моп mop|щетк щітк =щет brush|ведр відр =відро bucket|таз =тазик =миска basin|веник мітл метл broom|совок dustpan|корзин кошик basket|'+
'прокладк =прокл pads|ежеднев щоденн =ежед =щоден panty liners pantyliner|тампон tampon|подгузн підгуз памперс pampers diaper diapers nappy|труси =трусы =трус pants|пеленк пелюшк|ватн =ват cotton|палочк палич =палоч buds swabs|диск =диски disks discs|'+
'зубн =зуб tooth dental|паст =паста paste toothpaste|крем =крема cream|лосьон лосьйон lotion|маск =маска mask|спрей spray|аэрозол аерозол =аэр =аэроз aerosol|пена =пены піна =піни foam|брит гоління =бр shaving shave|станок станк верстат =лезо razor|лезви леза =лезвия blade blades|дезодорант =дез =дезод deodorant антиперсп antiperspirant|'+
'волос =вол =волосся hair|краск фарб =краска dye|помад lipstick|туш =тушь mascara|карандаш олівец =каранд =олівець pencil|рук =рук =рука =hand =hands|лиц обличч =лица =лицо =face|тел =тела =тіла =тіло =body|ног =ног =ніг foot feet|губ =губ =губы =lip =lips|душ =душа =душу =душ shower|'+
'детск дитяч =дет =детс =діт baby kids children child|женск жіноч =женс =жен =жін woman women female|мужск чоловіч =муж =мужс =чол =men =man male|'+
'комар mosquito mosquitoes|тарган таракан cockroach roach|мух =мухи =муха =fly flies|мыш миш =миша крыса крысы крысин крысол криса криси крисин щур mouse mice rat rats|моль =молі moth|насеком комах insect bugs|дихлоф дихлофос|'+
'фольг foil|пленк плівк wrap film|пергамент parchment baking|рукав =рукав sleeve|запекан запікан baking|стакан склянк =стак cup cups|тарел таріл =тарел plate plates|вилк виделк fork forks|ложк ложк spoon spoons|нож ніж =нож =ножі knife knives|трубоч трубк =труб straw straws|контейнер судоч container|крышк кришк lid lids|одноразов =однор =одн disposable|'+
'свеч свіч =свечка candle candles|батарейк =батар battery batteries|клей =клея =glue|скотч клейкая =лента adhesive|изолент ізолент|зажигал запальн lighter|спичк сірник matches|обув взутт =взуття shoe shoes|полирол поліроль =полірол polish|мебел меблі =меблів furniture|пластик =plastic|'+
'омыват омивач washer|соль =соли =сіль =солі salt|таблет =табл tablet tablets|ополіскув|накип вапн limescale|труб =труб зливу =pipe drain|жир =жира =жиру grease|запах =odor smell|набор набір =набор set =sets gift|запаск запасн =запаска refill|'+
'лимон lemon|апельсин orange|яблок яблук apple|клубник полуниц strawberry|вишн cherry|малин raspberry|персик peach|лаванд lavender|роз троянд =роза =rose =roses|ромашк chamomile camomile|кокос coconut|ванил ваніл vanilla|алоэ алое =алоэ =алое aloe|мят мят =мята =мʼята mint menthol|мед =мед =медовый honey|мор океан =море =морской =морська ocean sea|оливк olive|дын диня =диня melon|манго mango|виноград grape|огур огірк cucumber|черничн чорниц blueberry|молок milk|шоколад chocolate|кофе кава =кава coffee|'+
'черн чорн =чер black|бел біл =бел white|красн червон red|син =синий =синя =синій blue|зелен green|желт жовт yellow|розов рожев pink|фиолет фіолет =фиол purple violet|сер =серый =сірий =серая =сіра grey gray|золот gold|серебр срібн silver|head хед хэд|shoulders шолдерс шоулдерс').split('|').map(function(s){return s.split(' ').map(function(x){var e=x.charAt(0)==='=';x=sk(e?x.slice(1):x);return {s:x,e:e||x.length<4}})});
function inCon(c,s,typing){if(s.length>3&&s.charAt(s.length-1)==='s'&&inCon(c,s.slice(0,-1)))return true;for(var k=0;k<c.length;k++){var x=c[k];if(s===x.s)return true;if(!x.e&&s.indexOf(x.s)===0)return true;if(typing&&!x.e&&s.length>=4&&x.s.indexOf(s)===0)return true}return false}
var IX=null,SRC=null,V=[],VI={},VC=[];
function ids(s){var r=[];toks(s).forEach(function(t){var x=sk(t);if(!x)return;if(VI[x]===undefined){VI[x]=V.length;V.push(x)}if(r.indexOf(VI[x])<0)r.push(VI[x])});return r}
function build(I,path){SRC=I;V=[];VI={};var P={};IX=I.map(function(i){var g=path?(P[i.g]||(P[i.g]=ids(path(i.g)))):[];return {raw:norm(i.n),b:i.b||'',v:ids(i.n),g:g}});
  VC=V.map(function(t){var r=[];CON.forEach(function(c,k){if(inCon(c,t))r.push(k)});return r})}
function base(s){return s.length>=5?s.replace(/(iami|ami|iah|ah|ov|oi|ii|[aeiou])$/,''):s}
function tab(w){var s=sk(mix(w)),al=[s,sk(lay(w,EN,RU)),sk(lay(w,RU,EN))],T=new Float32Array(V.length),k,j,t,hit=false,con=[],num=/^\d/.test(s);
  if(!s)return T;
  function cons(x,ty){CON.forEach(function(c,n){if(con.indexOf(n)<0&&inCon(c,x,ty))con.push(n)})}
  if(!num){cons(s,false);if(!con.length)cons(s,true);if(!con.length)for(j=1;j<3;j++)if(al[j]&&al[j]!==s)cons(al[j],false)}
  var bs=base(s);
  for(k=0;k<V.length;k++){t=V[k];var v=0;
    if(num)v=t===s||(s.indexOf('.')<0&&s.length>2&&t.indexOf(s)===0)?3:0;
    else if(t===s)v=3.5;else if(t.indexOf(s)===0&&(!con.length||!VC[k].length||VC[k].some(function(c){return con.indexOf(c)>=0})))v=con.length&&!VC[k].length?1.2:3;
    else{if(VC[k].length)for(j=0;j<con.length;j++)if(VC[k].indexOf(con[j])>=0){v=2.5;break}
      if(!v&&bs.length>=4&&t.indexOf(bs)===0)v=2.5;
      if(!v&&!con.length&&t.length>=5&&s.indexOf(t)===0&&s.length-t.length<=4)v=2.5;
      if(!v)for(j=1;j<3;j++)if(al[j]!==s&&al[j].length>=3&&t.indexOf(al[j])===0)v=2.5}
    if(v){hit=true;T[k]=v}}
  if(!hit&&!num&&s.length>=4){var m=s.length>=7?2:1,best=[];
    for(j=0;j<CON.length;j++)for(k=0;k<CON[j].length;k++){var x=CON[j][k];if(x.s.length>=4&&(ped(s,x.s,m)<=m||ped(x.s,s,m>1&&x.s.length>=6?m:1)<=(m>1&&x.s.length>=6?m:1))){best.push(j);break}}
    for(k=0;k<V.length;k++){if(V[k].length>=4&&V[k].length>=s.length-m&&ped(s,V[k],m)<=m)T[k]=1.5;else for(j=0;j<best.length;j++)if(VC[k].indexOf(best[j])>=0){T[k]=1;break}}}
  return T}
function wscore(w,x,T){var k,b=0,p;if(w.u){if(x.raw.indexOf(' '+w.n+' '+w.u)>=0||x.raw.indexOf('*'+w.n+' '+w.u)>=0)return 4;return new RegExp('(^|[^0-9.])'+w.n.replace('.','\\.')+'([^0-9.]|$)').test(x.raw)?.3:0}
  if(/^\d+$/.test(w)&&w.length>=4&&x.b.indexOf(w)>=0)return 5;
  p=x.raw.indexOf(w);if(p>0&&w.length>1&&!/[0-9a-zа-яіїєґ.]/.test(x.raw.charAt(p-1))&&(!/^\d/.test(w)||!/[\d.]/.test(x.raw.charAt(p+w.length))))return 4;
  for(k=0;k<x.v.length;k++)if(T[x.v[k]]>b)b=T[x.v[k]];
  if(!b&&p>0&&w.length>=4&&!/^\d/.test(w))b=2;
  if(!b&&!/^\d/.test(w))for(k=0;k<x.g.length;k++)if(T[x.g[k]]>=2.5){b=.7;break}
  return b}
var STOP={'для':1,'и':1,'і':1,'з':1,'с':1,'в':1,'на':1,'та':1,'д':1,'от':1,'від':1,'for':1,'the':1,'and':1,'of':1,'with':1,'a':1,'мл':1,'ml':1,'л':1,'l':1,'г':1,'гр':1,'кг':1,'шт':1};
function find(I,q,path){if(SRC!==I)build(I,path);var ws=toks(q),ws2=ws.filter(function(w){return !STOP[w]}),out=[],soft=false,k,j,sc,tot,miss,TT;if(ws2.length)ws=ws2;var all=toks(q),UN={'мл':'мл','ml':'мл','л':'л','l':'л','г':'г','гр':'г','g':'г','кг':'кг','kg':'кг','шт':'шт','pcs':'шт','см':'см','cm':'см','м':'м','m':'м'},un=[];for(k=0;k+1<all.length;k++)if(/^\d/.test(all[k])&&UN[all[k+1]])un.push({n:all[k],u:UN[all[k+1]]});un.forEach(function(o){var p=ws.indexOf(o.n);if(p>=0)ws[p]=o;ws=ws.filter(function(w){return !UN[w]||w.u})});
  if(!ws.length)return {r:[],soft:false,n:0};TT=ws.map(function(w){return w.u?null:tab(w)});
  for(k=0;k<IX.length;k++){tot=0;miss=0;for(j=0;j<ws.length;j++){sc=wscore(ws[j],IX[k],TT[j]);if(!sc){miss++;if(miss>1||ws.length<2)break}tot+=sc}
    if(miss===0)out.push([tot,k,0]);else if(ws.length>=2&&miss===1)out.push([tot,k,1])}
  var ex=out.filter(function(a){return !a[2]});if(!ex.length&&out.length){ex=out;soft=true}
  var n=ex.length;if(!soft&&n<12&&ws.length>1)ex=out;
  // сначала то, что есть на складе; потом точность совпадения; при равенстве — товары с фото
  ex.forEach(function(a){var i=I[a[1]];a[3]=(soft||!a[2]?1e5:0)+(i.x?0:1000)+Math.round(a[0]*2/ws.length)*10+(i.f?1:0)});
  ex.sort(function(a,b){return b[3]-a[3]||a[1]-b[1]});
  return {r:ex.slice(0,ex.length>n?n+200:n).map(function(a){return I[a[1]]}),soft:soft,n:n}}
return {find:find,build:build};
})();
