"""Build src/idx.js: maps every problem in the Learner's Manual (26th ed., 2026) to its
location in the problem pages and its answer's location in the key.

Usage:
  pdftotext -bbox Learners_Manual_2026.pdf bbox.html
  python3 tools/build_index.py bbox.html
"""
import re,html,json,sys
src=open(sys.argv[1],encoding='utf-8').read()
pages=re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>',src,re.S)
H=float(pages[0][1])
pat=re.compile(r'^(\*?)(\d{1,2}R?)[-.](\d{1,2})\.?\d?$')
wpat=re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
order=['1','2','3','3R','4','5','5R','6','7','7R','8','8R','9','10','10R','11','12','12R','13','13R','14','15']
bottom={};top={}
marks=[]
for pi,(w,h,body) in enumerate(pages,1):
    ws=[(float(a),float(b),float(c),float(d),html.unescape(t)) for a,b,c,d,t in wpat.findall(body)]
    content=[x for x in ws if x[3]<H-60]  # exclude footer page number
    bottom[pi]=max([x[3] for x in content],default=0); top[pi]=min([x[1] for x in content],default=0)
    prev=None
    for x0,y0,x1,y1,t in ws:
        sep_star=bool(prev and prev[4]=='*' and abs(prev[1]-y0)<3 and x0-prev[2]<20)
        prev=(x0,y0,x1,y1,t)
        if x0>110 or t.endswith(',') or t.startswith('('): continue
        m=pat.match(t)
        if not m: continue
        star,s,n=m.groups()
        star=star or ('*' if sep_star else '')
        if s not in order: continue
        marks.append(dict(p=pi,y=round(y0,1),s=s,n=int(n),star=bool(star),t=t))
QS=dict(zip(order,[8,16,24,30,32,40,46,48,56,64,68,74,76,82,90,94,98,102,106,116,120,124]))
KS=dict(zip(order,[132,138,146,150,152,158,164,166,173,182,186,194,196,202,211,213,216,220,222,230,234,238]))
def rng(d,s,end):
    i=order.index(s); a=d[s]; b=d[order[i+1]] if i+1<len(order) else end+1
    return a,b
def seq(sec):
    d,end=(QS,130) if sec=='q' else (KS,240)
    out=[];last={}
    for m in marks:
        a,b=rng(d,m['s'],end)
        lo=a-1 if sec=='a' else a
        if not (lo<=m['p']<b): continue
        if m['n']<=last.get(m['s'],-1): continue
        out.append(m);last[m['s']]=m['n']
    out.sort(key=lambda m:(m['p'],m['y']))
    return out
Q=seq('q');A=seq('a')
# fix 1-5 footnote: token "*1-5" fine
qd={(m['s'],m['n']):m for m in Q}; ad={(m['s'],m['n']):m for m in A}
def segs(i,lst,endpage):
    m=lst[i]; nxt=lst[i+1] if i+1<len(lst) else None
    if nxt and nxt['s']!=m['s']: endp=nxt['p']-1; endy=None
    elif nxt: endp=nxt['p']; endy=nxt['y']
    else: endp=endpage; endy=None
    out=[];p=m['p'];y=m['y']-4
    while True:
        if p==endp and endy is not None:
            if endy-y>8: out.append([p,round(y,1),round(endy-3,1)])
            break
        b=bottom[p]
        if b-y>8: out.append([p,round(y,1),round(b+3,1)])
        if p>=endp: break
        p+=1; y=max(top[p]-4,30)
    return out
asegs={(m['s'],m['n']):segs(i,A,240) for i,m in enumerate(A)}
qsegs={(m['s'],m['n']):segs(i,Q,128) for i,m in enumerate(Q)}
sets=[]
for s in order:
    keys=sorted({k for k in list(qd)+list(ad) if k[0]==s},key=lambda k:k[1])
    probs=[]
    for k in keys:
        q=qd.get(k);a=ad.get(k)
        probs.append(dict(n=k[1],star=bool(q and q['star']),q=[q['p'],q['y']] if q else None,qs=qsegs.get(k),a=asegs.get(k)))
    sets.append(dict(id=s,probs=probs))
for st in sets:
    miss=[f"{st['id']}-{p['n']}{'(noQ)' if not p['q'] else ''}{'(noA)' if not p['a'] else ''}" for p in st['probs'] if not p['q'] or not p['a']]
    print(st['id'],len(st['probs']),miss)

TITLES={'1':'Bacterial growth & components of macromolecules','2':'Protein structure & separation methods','3':'Enzyme kinetics; pathways & feedback inhibition','3R':'Review: protein structure & function','4':'Energy transfer, anaerobic metabolism & the Krebs cycle','5':'Aerobic energy metabolism','5R':'Review: energy metabolism & regulation','6':'Nucleic acid structure & DNA synthesis','7':'Protein synthesis, RNA synthesis & the genetic code','7R':'Review: replication, transcription & translation','8':'Meiosis & mitosis','8R':'Review: chromosomes & DNA','9':'Eukaryotic genetics I: single-gene crosses & sex linkage','10':'Eukaryotic genetics II: multiple-gene crosses, crossing over & linkage','10R':'Review: eukaryotic genetics','11':'Bacterial & viral genetics','12':'Regulation of prokaryotic protein synthesis','12R':'Review: regulation & bacterial genetics','13':'Restriction enzymes, genetic engineering & eukaryotic gene expression','13R':'Review: restriction enzymes & genetic engineering methods','14':'Population genetics & evolution','15':'Review: regulation, genetics & population genetics'}
QSL=[QS[k] for k in order]+[130]; KSL=[KS[k] for k in order]+[241]
out=[]
for i,st in enumerate(sets):
    q1=128 if st['id']=='15' else QSL[i+1]-1
    out.append(dict(id=st['id'],t=TITLES[st['id']],q=[QSL[i],q1],k=[KSL[i],KSL[i+1]-1],
        p=[[p['n'],1 if p['star'] else 0,p['q'],p['qs'],p['a']] for p in st['probs']]))
from pathlib import Path
dest=Path(__file__).resolve().parent.parent/'src/idx.js'
dest.write_text('const IDX='+json.dumps(out,separators=(',',':'))+';')
print('wrote',dest)
