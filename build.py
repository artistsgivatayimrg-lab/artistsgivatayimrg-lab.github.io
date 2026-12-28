#!/usr/bin/env python3
"""בונה את האתר מתוך data/site-data.xlsx והתיקייה images. שימוש: python3 build.py [--preview]"""
import sys,json,html,shutil,datetime as dt,re
from pathlib import Path
from urllib.parse import quote
import openpyxl
from PIL import Image,ImageOps
R=Path(__file__).parent;O=R/'dist';PRE='--preview' in sys.argv
BASE='https://artistsgivatayimrg-lab.github.io'
ORG='איגוד הציירים והפסלים גבעתיים–רמת גן';OIG='artists.givatayim.rg';IGU='https://www.instagram.com/'
FR={'זהב':'gold','שחור':'black','אגוז':'walnut'};WL={'פטרול':'petrol','כחול':'navy','ירוק':'green','חלודה':'rust'};KD={'ציור':'paint','פיסול':'sculpt','אחר':'other'}
e=lambda s:html.escape(str(s or ''),quote=True)
def rows(wb,n):
    ws=wb[n];h=[c.value for c in ws[1]]
    return [dict(zip(h,[('' if v is None else v) for v in r])) for r in ws.iter_rows(min_row=2,values_only=True) if r[0]]
wb=openpyxl.load_workbook(R/'data/site-data.xlsx')
ART={a['מזהה']:a for a in rows(wb,'אמנים') if a['סטטוס']=='מוכן' and (PRE or a['אישור לאתר']=='כן')}
SEO={p['כתובת']:p for p in rows(wb,'עמודים ו-SEO')}
if not any(w['מזהה האמן'] in ART for w in rows(wb,'יצירות')): sys.exit('אין אף אמן מאושר לאתר, ולכן לא נבנה דבר והאתר הקיים לא השתנה. לתצוגה מקדימה: python3 build.py --preview')
if O.exists(): shutil.rmtree(O)
(O/'img').mkdir(parents=True);shutil.copytree(R/'src/fonts',O/'fonts')
for f in ('main.js',): shutil.copy(R/'src'/f,O/f)
FF=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};font-display:swap;src:url(fonts/{k}-{s}-{w}-normal.woff2) format('woff2');unicode-range:{u}}}\n" for n,k,ws in (('Frank Ruhl Libre','frank-ruhl-libre',(300,400)),('Assistant','assistant',(400,600,700))) for w in ws for s,u in (('hebrew','U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F'),('latin','U+0000-00FF,U+2011-206F,U+2122')))
(O/'style.css').write_text(FF+(R/'src/style.css').read_text('utf8'),'utf8')
l=Image.open(R/'src/logo.png').convert('RGBA');l.resize((224,224),Image.LANCZOS).save(O/'img/logo.webp',quality=88);l.resize((64,64),Image.LANCZOS).save(O/'favicon.png')
WK=[]
cnt={}
for w in rows(wb,'יצירות'):
    a=ART.get(w['מזהה האמן'])
    if not a: continue
    k=w['מזהה האמן'];p=R/'images'/k/str(w['קובץ תמונה'])
    if not p.exists(): sys.exit(f'חסרה תמונה: {p}')
    im=ImageOps.exif_transpose(Image.open(p)).convert('RGB');cnt[k]=cnt.get(k,0)+1;b=f'{k}-{cnt[k]}'
    for s in (1200,640,200):
        t=im.copy();t.thumbnail((s,s),Image.LANCZOS);t.save(O/f'img/{b}-{s}.webp',quality=80 if s>200 else 70,method=6)
        if s==1200: W12=t.width
        if s==640: W64=t.width
    size=str(w['מידות (ס"מ)']).replace('x','×');size=size+' ס"מ' if size and 'אינץ' not in size else size
    name=a['שם'];title=str(w['שם היצירה']);sub=', '.join(x for x in ((w['טכניקה'] if w['טכניקה']!=title else ''),size) if x)
    al=str(w.get('תיאור התמונה') or '')
    ig=a['אינסטגרם'];q=f'את "{title}"' if title and not title.startswith('מסדרת') else 'יצירה'
    ds=f' ({al})' if al and q=='יצירה' else ''
    WK.append(dict(key=f"{k}/{w['קובץ תמונה']}",id=b,a=k,name=name,title=title,sub=sub,line=', '.join(x for x in (title,sub) if x),r=round(im.width/im.height,4),frame=FR.get(w['מסגרת'],'gold'),wall=WL.get(w['צבע קיר'],'petrol'),home=w['בעמוד הבית']=='כן',tech=w['טכניקה'],
      alt=', '.join(x for x in ((title if not title.startswith('מסדרת') else ''),str(w.get('תיאור התמונה') or ''),name) if x),ig=ig,dm='https://ig.me/m/'+(ig or OIG),profile=IGU+(ig or OIG)+'/',w12=W12,w64=W64,
      msg=f'היי, ראיתי באתר של איגוד האמנים {q} שלך{ds}, ואשמח לשמוע על היצירה.' if ig else f'היי, ראיתי באתר {q} של {name}{ds}, ואשמח ליצור קשר.'))
for k in ART:  # כל אמן מופיע ברשימה, גם אם לא סומנה לו יצירה לעמוד הבית
    v=[w for w in WK if w['a']==k]
    if v and not any(w['home'] for w in v): v[0]['home']=True
HOME=[w for w in WK if w['home']]
PAGES=[k for k in ART if (k=='iris-moalem' if '--stage3' in sys.argv else any(w['a']==k for w in WK))]
IX='index.html' if PRE else ''
CF=R/'data/comments.txt';CURL=CF.read_text('utf8').strip() if CF.exists() and not PRE else ''  # כתובת שירות התגובות; ריק = אין תגובות באתר
CM='' if not (CURL or PRE) else f'''<section class="cm" data-url="{e(CURL)}" aria-label="תגובות"><h3>תגובות</h3><ul class="cl"></ul><p class="cn"></p><form><label>השם שלכם<input name="n" maxlength="40" autocomplete="name" required></label><label>התגובה<textarea name="t" maxlength="300" rows="3" required></textarea></label><input class="hp" name="site" tabindex="-1" autocomplete="off" aria-hidden="true"><button class="btn">לשלוח תגובה</button><p class="cs" role="status"></p><p class="cp">השם והתגובה יופיעו באתר לכולם.</p></form></section>'''
def works_js(ws,up): return [{**{k:w[k] for k in ('key','name','title','sub','line','r','frame','wall','alt','ig','dm','profile','msg')},'src':f"{up}img/{w['id']}-1200.webp",'set':f"{up}img/{w['id']}-640.webp {w['w64']}w, {up}img/{w['id']}-1200.webp {w['w12']}w",'small':f"{up}img/{w['id']}-200.webp"} for w in ws]
def frame(w,up,attr='',sizes='(max-width:760px) 62vw, 500px',lazy=True,small=False):
    src=f'<img src="{up}img/{w["id"]}-640.webp" srcset="{up}img/{w["id"]}-640.webp {w["w64"]}w, {up}img/{w["id"]}-1200.webp {w["w12"]}w" sizes="{sizes}" alt="{e(w["alt"])}"{" loading=lazy" if lazy else " fetchpriority=high"} draggable="false">'
    return f'<button type="button" class="w fr {w["frame"]}" style="--r:{w["r"]}" {attr}>{src}<i class="t"></i><i class="b"></i><i class="l"></i><i class="r"></i><i class="s"></i></button>'
AR={'p':'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M9 4l8 8-8 8"/></svg>','n':'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M15 4l-8 8 8 8"/></svg>'}
def hero(ws,up,art=False):
    return f'''<section class="hero" aria-label="{'היצירות' if art else 'יצירות נבחרות'}"><div class="rail">{''.join(frame(w,up,lazy=j>0) for j,w in enumerate(ws))}</div>
<div class="cap need"><button type="button" class="arr prev" aria-label="היצירה הקודמת">{AR['p']}</button><div aria-live="polite"><p class="n">{e(ws[0]['title'] or ws[0]['name']) if art else e(ws[0]['name'])}</p><p class="d">{e(ws[0]['sub'] if art else ws[0]['line'])}</p></div><button type="button" class="arr next" aria-label="היצירה הבאה">{AR['n']}</button></div>
<button type="button" class="btn go need">להוריד מהקיר ולסובב</button></section>'''
def box(w,h='h3'):
    g=w['ig'];n=e(w['name'])
    return f'''<div class="box{'' if g else ' via'}"><{h}>{'לדבר עם '+n if g else 'רוצים לשאול על היצירה?'}</{h}><p class="m">{e(w['msg'])}</p><a class="btn cta" href="{w['dm']}" target="_blank" rel="noopener">{'לשלוח הודעה באינסטגרם' if g else 'לפנות לאיגוד'}</a><p class="ok" aria-live="polite"></p><a class="pf" href="{w['profile']}" target="_blank" rel="noopener">לפרופיל של <span class="pn1">{n}</span> <bdi class="hd">{'@'+g if g else ''}</bdi></a></div>'''
def viewer(w,up): return f'''<dialog aria-label="היצירה מקרוב"><button type="button" class="tx shut">להחזיר לקיר</button><div class="v"><div><div class="stage"><div class="sh"></div><div class="fr bx {w['frame']}" role="img" style="--r:{w['r']}"><div class="fc ft"><img src="{up}img/{w['id']}-200.webp" sizes="(max-width:760px) 60vw, 700px" alt="" draggable="false"><i class="s"></i><i class="t"></i><i class="b"></i><i class="l"></i><i class="r"></i><div class="gl" style="position:absolute"></div></div><div class="fc bk"><div><p><b></b><span></span></p></div></div><div class="sl"></div><div class="sr"></div><div class="st"></div><div class="sb"></div></div></div>
<div class="ctl"><button type="button" class="tx flip">להפוך לצד השני</button><button type="button" class="tx zoom">להתקרב</button><span>גוררים כדי לסובב</span></div></div>
<div class="pn"><div aria-live="polite"><h2></h2><p class="d"></p></div>{box(w)}{'<button type="button" class="tx tocm">לכתוב תגובה</button>' if CM else ''}</div>
<div class="th"><button type="button" class="arr prev" aria-label="היצירה הקודמת">{AR['p']}</button><div class="ts"></div><button type="button" class="arr next" aria-label="היצירה הבאה">{AR['n']}</button></div></div>{CM}</dialog>'''
NV=(('/artists/','האמנים'),('/events/','תערוכות'),('/about/','על האיגוד'),('/join/','הצטרפות'))
def NAV(path,up): return ''.join(f'<a href="{up}{u[1:]}{IX}"'+(' aria-current="page"' if path==u else '')+f'>{t}</a>' for u,t in NV)
def page(path,title,desc,body,ws,ld,og,up='',artist=False,home=False,wall=''):
    url=BASE+path;h1='h1' if home else 'a'
    data=json.dumps({'artist':artist,'works':works_js(ws,up)},ensure_ascii=False).replace('<','\\u003c')
    doc=f'''<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><title>{e(title)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(desc)}">{'<meta name="robots" content="noindex"><meta name="claude:search" content="תצוגה מקדימה של אתר גלריה לאיגוד ציירים ופסלים: קיר של יצירות ממוסגרות שמחליקים ביניהן, צפייה בתלת־ממד עם סיבוב, ועמוד אמן. Art gallery website preview, Hebrew.">' if PRE else ''}
<link rel="canonical" href="{url}"><meta property="og:type" content="{'profile' if artist else 'website'}"><meta property="og:locale" content="he_IL"><meta property="og:site_name" content="{ORG}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/img/{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#17383f"><link rel="icon" href="{up}favicon.png"><link rel="preload" href="{up}fonts/frank-ruhl-libre-hebrew-300-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{up}style.css">
<script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@graph':ld},ensure_ascii=False).replace('<',chr(92)+'u003c')}</script></head>
<body data-wall="{wall or ws[0]['wall']}"><a class="skip" href="#main">לדלג לתוכן</a>
<header class="top"><a class="seal" href="{up or './'}{IX}" aria-label="לעמוד הבית"><img src="{up}img/logo.webp" alt="לוגו איגוד אמני רמת גן – גבעתיים" width="100" height="100"></a><{h1} class="org"{'' if home else f' href="{up}{IX}"'}>איגוד הציירים והפסלים<br>גבעתיים–רמת גן</{h1}>
<nav aria-label="ניווט ראשי">{NAV(path,up)}<a href="{IGU}{OIG}/" target="_blank" rel="noopener">אינסטגרם</a></nav></header>
<main id="main">{body}</main>
<p class="toast" role="status"></p><footer><span>{ORG} (ע"ר)</span><a href="{IGU}{OIG}/" target="_blank" rel="noopener">אינסטגרם</a></footer>
{(viewer(ws[0],up)+f'<script type="application/json" id="data">{data}</script>') if ws else ''}<script src="{up}main.js"></script></body></html>'''
    f=O/path.strip('/')/'index.html' if path!='/' else O/'index.html';f.parent.mkdir(parents=True,exist_ok=True);f.write_text(doc,'utf8')
WC={'petrol':(23,56,63),'navy':(16,38,58),'green':(43,67,52),'rust':(91,39,23)}
def og(ws,fn):
    c=Image.new('RGB',(1200,630),WC[ws[0]['wall']]);x=0;ims=[]
    for w in ws[:3]:
        t=Image.open(O/f"img/{w['id']}-640.webp");h=430;t=t.resize((round(t.width*h/t.height),h),Image.LANCZOS);ims.append(ImageOps.expand(ImageOps.expand(t,14,(180,143,75)),2,(77,56,23)))
    while sum(i.width for i in ims)+40*(len(ims)-1)>1140 and len(ims)>1: ims.pop()
    x=(1200-sum(i.width for i in ims)-40*(len(ims)-1))//2
    for i in ims: c.paste(i,(x,(630-i.height)//2));x+=i.width+40
    c.save(O/'img'/fn,quality=86);return fn
ORGLD={'@type':'Organization','@id':BASE+'/#org','name':ORG,'alternateName':'איגוד אמני רמת גן – גבעתיים','url':BASE+'/','logo':BASE+'/img/logo.webp','areaServed':['רמת גן','גבעתיים'],'sameAs':[IGU+OIG+'/']}
def art_ld(w,url): 
    d={'@type':'VisualArtwork','image':f"{BASE}/img/{w['id']}-1200.webp",'creator':{'@type':'Person','name':w['name']},'artform':w['tech']}
    if w['title']: d['name']=w['title']
    if url: d['url']=url
    return d
# home
def SR(up,home=False): return f'''<form class="find need" role="search" data-go="{up}artists/{IX if home else ''}"{' data-home' if home else ''}><label for="q">חיפוש אמן או אמנית</label><div><svg class="mg" aria-hidden="true" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg><input id="q" type="search" autocomplete="off" enterkeyhint="search" placeholder="למשל: גולד"><button type="button" class="x" aria-label="לנקות את החיפוש" hidden><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5 5l14 14M19 5L5 19"/></svg></button><button class="fb">חיפוש</button></div><p class="fs" role="status"></p></form>'''
def card(w,up,H):
    a=ART[w['a']];ks=[KD[x.strip()] for x in a['תחום'].split(',') if x.strip()]
    nm=f'<a href="{up}artists/{w["a"]}/{IX}">{e(a["שם"])}</a>' if w['a'] in PAGES else e(a['שם'])
    return f'<li data-n="{e(a["שם"])} {e(w["ig"])} {e(w["a"].replace("-"," "))}" data-k="{",".join(ks)}"><div class="h">{frame(w,up,f"data-open={H.index(w)}","190px")}</div><h3>{nm}</h3><p>{e(a["טכניקה"] or a["תחום"])}</p>'+(f'<a class="dm" href="{w["dm"]}" target="_blank" rel="noopener" data-msg="{e(w["msg"])}">הודעה באינסטגרם</a>' if w['ig'] else '')+'</li>'
FIRST=[w for i,w in enumerate(HOME) if w['a'] not in [x['a'] for x in HOME[:i]]]
ev=evf='';today=dt.date.today();evld=[]
E_=[x for x in rows(wb,'אירועים') if x['להציג']=='כן' and x['התחלה']]
for x in sorted(E_,key=lambda x:x['התחלה'],reverse=True):
    s,t=[d.date() if isinstance(d,dt.datetime) else d for d in (x['התחלה'],x['סיום'] or x['התחלה'])]
    when=f'{s.day}.{s.month}.{s.year}' if s==t else (f'{s.day}–{t.day}.{t.month}.{t.year}' if (s.month,s.year)==(t.month,t.year) else f'{s.day}.{s.month}–{t.day}.{t.month}.{t.year}')
    
    ev+=f'<article><h3>{e(x["שם"])}</h3><p>{e(x["מקום"])}</p><p data-s="{s}" data-e="{t}">{when}{", "+e(x["שעות"]) if x["שעות"] else ""}</p>{f"""<p><a href="{e(x["קישור"])}" target="_blank" rel="noopener">לפוסט על התערוכה</a></p>""" if x["קישור"] else ""}</article>'
    evf+=f'<article><h2>{e(x["שם"])}</h2><p>{e(x["מקום"])}</p><p data-s="{s}" data-e="{t}">{when}{", "+e(x["שעות"]) if x["שעות"] else ""}</p>'+(f'<p>{e(x["תיאור"])}</p>' if x['תיאור'] else '')+(f'<p><a href="{e(x["קישור"])}" target="_blank" rel="noopener">לפוסט על התערוכה</a></p>' if x['קישור'] else '')+'</article>'
    evld.append({'@type':'ExhibitionEvent','name':x['שם'],'startDate':s.isoformat(),'endDate':t.isoformat(),'eventStatus':'https://schema.org/EventScheduled','location':{'@type':'Place','name':x['מקום'],'address':x['מקום']}})
NXT=f'<article><h3>מה הלאה?</h3><p>תערוכות, ערבי רישום ומפגשים חדשים מתפרסמים קודם <a href="{IGU}{OIG}/" target="_blank" rel="noopener">באינסטגרם של האיגוד</a>.</p></article>'
S=SEO['/']
page('/',S['כותרת לגוגל (title)'],S['תיאור לגוגל (description)'],hero(HOME,'')+f'''
<section class="sec dark" id="artists"><div class="bar"><h2>האמנים</h2></div>{SR("",True)}<ul class="grid">{"".join(card(w,"",HOME) for w in FIRST[:10])}</ul><p class="more"><a class="btn" href="artists/{IX}">לכל האמנים</a></p></section>
<section class="sec light" id="events"><h2 data-ev>תערוכות ואירועים</h2><div class="evs">{ev}{NXT}</div></section>
<section class="join" id="join"><h2>יש עוד מקום על הקיר</h2><p>יוצרים ברמת גן או בגבעתיים? בואו להכיר.</p><a class="btn cta" href="join/{IX}">איך מצטרפים</a></section>''',HOME,[ORGLD,{'@type':'WebSite','url':BASE+'/','name':ORG,'inLanguage':'he','publisher':{'@id':BASE+'/#org'}}]+evld,og(HOME,'og-home.jpg'),home=True)
urls=['/']+[u for u,_ in NV]
HD=lambda h,p='':f'<div class="name lead"><h1{" data-ev" if h=="תערוכות ואירועים" else ""}>{h}</h1>{f"<p>{p}</p>" if p else ""}</div>'
def crumb(t,u): return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'בית','item':BASE+'/'},{'@type':'ListItem','position':2,'name':t,'item':BASE+u}]}
def sub(u,t,body,ld,ws=[],wall='petrol'): p=SEO[u];page(u,p['כותרת לגוגל (title)'],p['תיאור לגוגל (description)'],body,ws,[ORGLD,crumb(t,u)]+ld,'og-home.jpg',up='../',wall=wall)
kb=lambda v,t,on='false':f'<button type="button" value="{v}" aria-pressed="{on}">{t}</button>'
has={KD[x.strip()] for w in FIRST for x in ART[w['a']]['תחום'].split(',') if x.strip()}
flt=kb('','הכל','true')+''.join(kb(v,t) for t,v in KD.items() if v in has)
sub('/artists/','האמנים',HD('האמנים','ציירים ופסלים מרמת גן ומגבעתיים')+f'''<section class="sec dark"><h2 class="vh">כל האמנים</h2>{SR("../")}<div class="flt need" role="group" aria-label="סינון לפי תחום">{flt}</div><ul class="grid">{''.join(card(w,'../',FIRST) for w in FIRST)}</ul></section>''',[{'@type':'CollectionPage','url':BASE+'/artists/','name':'האמנים','inLanguage':'he'},{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i+1,'name':w['name'],'url':f"{BASE}/artists/{w['a']}/"} for i,w in enumerate(FIRST)]}],ws=FIRST,wall='')
nx=NXT.replace('h3>','h2>')
sub('/events/','תערוכות ואירועים',HD('תערוכות ואירועים')+f'<section class="sec light"><div class="evs">{evf}{nx}</div></section>',[{'@type':'CollectionPage','url':BASE+'/events/','name':'תערוכות ואירועים','inLanguage':'he'}]+evld,wall='navy')
sub('/about/','על האיגוד',HD('על האיגוד')+f'''<section class="sec dark"><div class="txt"><p class="big">איגוד הציירים והפסלים גבעתיים–רמת גן הוא עמותה רשומה של אמנים ואמניות. המטרה: לקדם את האמנות בישראל ולהביא את היוצרים לקדמת הבמה.</p>
<h2>מי אנחנו</h2><p>קהילה של אמנים ואמניות מתחומים שונים: ציור, פיסול, צילום, וידאו ארט, אמנות דיגיטלית, ספרות ושירה.</p>
<h2>מה אנחנו עושים</h2><p>תערוכות ואירועי אמנות, מפגשי אמנים, הרצאות וסדנאות, ושיתופי פעולה עם מוסדות תרבות, עם רשויות מקומיות ועם הקהילה.</p>
<p class="acts"><a class="btn" href="../artists/{IX}">להכיר את האמנים</a><a class="pf" href="../events/{IX}">לתערוכות ולאירועים</a></p></div></section>''',[{'@type':'AboutPage','url':BASE+'/about/','name':'על האיגוד','inLanguage':'he','about':{'@id':BASE+'/#org'}}],wall='green')
if CURL:  # עמוד מחיקת תגובה. מגיעים אליו רק מהקישור במייל לאיגוד
    (O/'delete').mkdir();(O/'delete/index.html').write_text(f'''<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><title>מחיקת תגובה</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="referrer" content="no-referrer"><link rel="icon" href="../favicon.png"><link rel="stylesheet" href="../style.css"></head>
<body data-wall="petrol"><main class="del" data-url="{e(CURL)}"><h1>מחיקת תגובה</h1><p class="ds" role="status">טוענים את התגובה.</p><blockquote hidden><b></b><p></p></blockquote><button type="button" class="btn" hidden>למחוק מהאתר</button><p><a href="../">לאתר</a></p></main><script src="../delete.js"></script></body></html>''','utf8');shutil.copy(R/'src/delete.js',O/'delete.js')
JM='היי, אני אמן/ית מהאזור ואשמח לשמוע איך מצטרפים לאיגוד.'
sub('/join/','הצטרפות',HD('יש עוד מקום על הקיר','הצטרפות לאיגוד ויצירת קשר')+f'''<section class="sec dark"><div class="who solo"><div><div class="box"><h2>לכתוב לאיגוד</h2><p class="m">{JM}</p><a class="btn cta" href="https://ig.me/m/{OIG}" target="_blank" rel="noopener" data-msg="{JM}">לשלוח הודעה באינסטגרם</a></div><p class="note">רוצים לדבר על יצירה מסוימת? בעמוד של כל אמן יש כפתור הודעה. <a href="../artists/{IX}">לכל האמנים</a></p></div></div></section>''',[{'@type':'ContactPage','url':BASE+'/join/','name':'הצטרפות וקשר','inLanguage':'he'}],wall='rust')
for k in PAGES:
    a=ART[k];ws=[w for w in WK if w['a']==k];u=f'/artists/{k}/';up='../../';urls.append(u)
    dom=a['תחום'];q=str(a['הטקסט של האמן']).replace('[...]','…')
    txt=f'<h2>כמה מילים</h2><p class="q">{e(q)}</p>' if q else ''
    li=''.join(f'<li>{frame(w,up,f"data-open={j}","300px")}<h3>{e(w["title"] or w["name"])}</h3><p>{e(w["sub"])}</p></li>' for j,w in enumerate(ws))
    post=f'<a class="pf" href="{a["הפוסט שלנו"]}" target="_blank" rel="noopener">הפוסט שלנו על {e(a["שם"])}</a>' if a['הפוסט שלנו'] else ''
    body=f'''<div class="name"><h1>{e(a['שם'])}</h1><p>{e(a['טכניקה'] or dom)}</p></div>{hero(ws,up,True)}
<section class="sec dark"><div class="who{'' if q else ' solo'}">{f'<div>{txt}{post}</div>' if q else ''}<div>{box(ws[0])}{'' if q else post}</div></div></section>
<section class="sec"><h2>כל היצירות</h2><ul class="list">{li}</ul></section>
<section class="join dark"><h2>להמשיך לאורך הקיר</h2><p>עוד ציירים ופסלים מרמת גן ומגבעתיים.</p><a class="btn" href="{up}artists/{IX}">לכל האמנים</a></section>'''
    person={'@type':'Person','@id':BASE+u+'#person','name':a['שם'],'url':BASE+u,'memberOf':{'@id':BASE+'/#org'}}
    if a['אינסטגרם']: person['sameAs']=[IGU+a['אינסטגרם']+'/']
    page(u,a['כותרת לגוגל'] or f"{a['שם']}, {dom} | אמני רמת גן–גבעתיים",a['תיאור לגוגל'] or f"{a['שם']}, {a['טכניקה'] or dom}. צפו ביצירות מקרוב בגלריית איגוד הציירים והפסלים גבעתיים–רמת גן.",body,ws,[ORGLD,person,{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'בית','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'האמנים','item':BASE+'/artists/'},{'@type':'ListItem','position':3,'name':a['שם'],'item':BASE+u}]}]+[art_ld(w,BASE+u) for w in ws],og(ws,f'og-{k}.jpg'),up=up,artist=True)
(O/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{u}</loc><lastmod>{today}</lastmod></url>' for u in urls)+'</urlset>','utf8')
(O/'robots.txt').write_text(('User-agent: *\nDisallow: /\n' if PRE else f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n'),'utf8');(O/'.nojekyll').touch()
if (R/'google').exists():  # קובץ האימות של גוגל
    for f in (R/'google').glob('google*.html'): shutil.copy(f,O/f.name)
print('אמנים',len(ART),'יצירות',len(WK),'עמודים',len(urls))
