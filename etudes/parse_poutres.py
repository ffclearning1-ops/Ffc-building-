"""Lit un « cahier des poutres » (PDF du BET, une poutre par page) et produit poutres.json.
Usage : python3 -I parse_poutres.py plan.pdf sortie/poutres.json
Nécessite pdftotext (poppler-utils)."""
import re,json,sys,subprocess
W={6:0.222,8:0.395,10:0.617,12:0.888,14:1.208,16:1.578,20:2.466,25:3.853,32:6.313}
pdf,out=sys.argv[1],sys.argv[2]
txt=subprocess.run(['pdftotext','-raw',pdf,'-'],capture_output=True,text=True).stdout
beams=[]
for i,t in enumerate(txt.split('\f'),1):
    if 'Section' not in t or 'BETON' not in t: continue        # page de garde, plan de coffrage...
    name=re.search(r'^(.*?) : (\S+)\s*Nombre (\d+)',t,re.M)    # « Nombre » sur la même ligne ou la suivante
    sec=re.search(r'Section (\d+)x(\d+)',t).groups()
    bet=float(re.search(r'BETON\d* = ([\d.]+)',t).group(1))
    ac=[float(x) for x in re.findall(r'Acier HA \d+ = ([\d.]+) kg',t)]
    cof=float(re.search(r'coffrage = ([\d.]+)',t).group(1))
    bars=[]
    # « 6 2*4HA 12 l=1.30 » : multiplicateur facultatif ; longueur sans point et >= 10 = centimètres
    for m_,n,d,l in re.findall(r'(?:(\d+)\*)?\b(\d+)HA ?(\d+)\s+l=([\d.]+)',t):
        n=int(n)*(int(m_) if m_ else 1);d=int(d);L=float(l)
        if '.' not in l and L>=10: L=L/100
        bars.append((n,d,L))
    kg={}
    for n,d,L in bars: kg[d]=kg.get(d,0)+n*L*W[d]
    beams.append(dict(page=i,nom=name.group(2),groupe=name.group(1),nb=int(name.group(3)),b=int(sec[0]),h=int(sec[1]),
                      beton=bet,acier_plan=sum(ac),coffrage=cof,bars=bars,kg=kg))
for b in beams:   # contrôle : acier recalculé barre par barre = total du BET
    s=sum(b['kg'].values())
    flag='' if abs(s-b['acier_plan'])<=max(0.6,0.02*s) else '  <<< ÉCART : vérifier la nomenclature de cette page'
    print(f"p{b['page']:>2} {b['nom']:6} {b['b']}x{b['h']} béton {b['beton']:.3f} coff {b['coffrage']:.2f} acier BET {b['acier_plan']:.1f} calc {s:.1f}{flag}")
noms=[b['nom'] for b in beams]
for n in set(noms):
    if noms.count(n)>1: print('Attention : nom en double',n,'(gardé deux fois, vérifier)')
print(len(beams),'poutres ; béton',round(sum(b['beton']*b['nb'] for b in beams),3),'m³ ; acier BET',round(sum(b['acier_plan']*b['nb'] for b in beams),1),'kg')
json.dump(beams,open(out,'w'),ensure_ascii=False,indent=1)
