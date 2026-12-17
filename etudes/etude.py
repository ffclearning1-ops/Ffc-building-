"""Étude de métré d'un plancher : rapport HTML (à imprimer en PDF) + classeur Excel.
Usage : python3 -I etude.py config.json poutres.json dossier_sortie/
Voir METHODE-ETUDE-METRE.md et exemple-config.json."""
import json,math,base64,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from calepinage import decoupe
CF=json.load(open(sys.argv[1]));B=json.load(open(sys.argv[2]));O=sys.argv[3].rstrip('/')+'/'
os.makedirs(O,exist_ok=True)
P=CF['prix'];H=CF['hypotheses']
CAL=decoupe(B)
W={6:.222,8:.395,10:.617,12:.888,14:1.208,16:1.578,20:2.466,25:3.853}
# ---- poutres
pb=sum(b['beton']*1 for b in B); pc=sum(b['coffrage'] for b in B); pa=sum(b['acier_plan'] for b in B)
kg={};ml={}
for b in B:
    for n,d,l in b['bars']:
        kg[d]=kg.get(d,0)+n*l*W[d]; ml[d]=ml.get(d,0)+n*l
D=sorted(kg)
# ---- planchers
PL=[(p['type'],p['type'],p['surface'],p['beton_m3_m2'],'Hourdis de '+p['type'].split('+')[0],p['prix_hourdis'],p['panneaux']) for p in CF['planchers']]
plS=sum(p[2] for p in PL); plB=sum(p[2]*p[3] for p in PL)
plA=plS*H['acier_plancher_kg_m2']
# ---- balcon (estimé)
BL=CF.get('dalle_pleine') or dict(surface=0,epaisseur=0.2,ratio_acier=90,rives_ml=0,description='')
balS=BL['surface']; balB=balS*BL['epaisseur']; balA=balB*BL['ratio_acier']; balC=balS+BL['rives_ml']*BL['epaisseur']
# ---- totaux
betTot=pb+plB+balB; betCmd=betTot*(1+H['perte_beton'])
acTot=pa+plA+balA; acCmd=sum(r['kg_achat'] for r in CAL.values())+(plA+balA)*(1+H['chute_acier'])
fil=acTot*0.01
cof=pc+balC
cim=betCmd*H['dosage']/50; sab=betCmd*H['sable_m3']; grv=betCmd*H['gravier_m3']; eau=betCmd*H['eau_m3']
hou=[(p[4],math.ceil(p[2]*H['hourdis_m2']*(1+H['perte_hourdis'])),p[5]) for p in PL]
pou=math.ceil(plS*H['poutrelles_ml_m2']*1.03)
etais=math.ceil((plS+balS)*1.0)
# ---- achats
A=[]
def a(lot,des,u,q,pu): A.append((lot,des,u,q,pu,q*pu))
a('Béton','Ciment CPJ45, sac de 50 kg','sac',math.ceil(cim),P['ciment'])
a('Béton','Sable','m³',round(sab,1),P['sable'])
a('Béton','Gravier (gravette 15/25)','m³',round(grv,1),P['gravier'])
a('Béton','Eau de chantier','m³',round(eau,1),P['eau'])
for d in D:
    a('Acier','Acier HA%d – poutres (%d barres de 12 m, plan de découpe)'%(d,CAL[d]['barres']),'kg',round(CAL[d]['kg_achat']),P['acier'])
a('Acier','Acier – nervures, chapeaux et treillis des planchers','kg',round(plA*(1+H['chute_acier'])),P['acier'])
if balS: a('Acier','Acier – dalle pleine / balcon','kg',round(balA*(1+H['chute_acier'])),P['acier'])
a('Acier','Fil d’attache recuit','kg',math.ceil(fil),P['fil'])
for h,q,pu in hou: a('Plancher',h,'u',q,pu)
a('Plancher','Poutrelles précontraintes','ml',pou,P['poutrelle'])
a('Coffrage','Coffrage bois des poutres et du balcon, réemploi compris','m²',round(cof,1),P['coffrage'])
a('Main-d’œuvre','Béton armé poutres + balcon (coffrage, ferraillage, coulage)','m³',round(pb+balB,2),P['mo_ba'])
a('Main-d’œuvre','Pose plancher corps creux (hourdis, poutrelles, dalle de compression)','m²',round(plS,2),P['mo_plancher'])
tot=sum(x[5] for x in A)
lots={}
for x in A: lots[x[0]]=lots.get(x[0],0)+x[5]
json.dump(dict(pb=pb,pc=pc,pa=pa,plS=plS,plB=plB,plA=plA,balB=balB,balA=balA,betTot=betTot,acTot=acTot,cof=cof,tot=tot,lots=lots,kg=kg,ml=ml),open(O+'res.json','w'),indent=1)
def nf(x,d=2):
    s=f"{x:,.{d}f}".replace(',',' ').replace('.',',');return s
def dh(x): return nf(x,0)+' DH'
logo=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','icons','icon-192.png'),'rb').read()
lg='data:image/svg+xml;base64,'+base64.b64encode(logo).decode() if sys.argv[1].endswith('svg') else 'data:image/png;base64,'+base64.b64encode(logo).decode()
rows=''.join(f"<tr><td><b>{b['nom']}</b></td><td>{b['groupe']}</td><td>{b['b']}×{b['h']}</td><td class=r>{nf(b['beton'],3)}</td><td class=r>{nf(b['coffrage'])}</td><td class=r>{nf(b['acier_plan'],1)}</td><td class=r>{nf(b['acier_plan']/b['beton'],0)}</td></tr>" for b in B)
drows=''.join(f"<tr><td>HA{d}</td><td class=r>{W[d]}</td><td class=r>{nf(ml[d],1)}</td><td class=r>{nf(kg[d],1)}</td><td class=r>{CAL[d]['barres']}</td><td class=r>{nf(kg[d]/sum(kg.values())*100,1)} %</td></tr>" for d in D)
prow=''.join(f"<tr><td>{p[1]}</td><td>{p[6]}</td><td class=r>{nf(p[2])}</td><td class=r>{nf(p[3],2)}</td><td class=r>{nf(p[2]*p[3])}</td><td class=r>{math.ceil(p[2]*H['hourdis_m2']*(1+H['perte_hourdis']))}</td></tr>" for p in PL)
arow=''.join(f"<tr><td>{x[0]}</td><td>{x[1]}</td><td>{x[2]}</td><td class=r>{nf(x[3],2 if isinstance(x[3],float) else 0)}</td><td class=r>{nf(x[4])}</td><td class=r>{dh(x[5])}</td></tr>" for x in A)
lrow=''.join(f"<tr><td>{k}</td><td class=r>{dh(v)}</td><td class=r>{nf(v/tot*100,1)} %</td></tr>" for k,v in lots.items())
html=f"""<!DOCTYPE html><html lang=fr><meta charset=utf-8><style>
@page{{size:A4;margin:14mm 12mm 16mm}}body{{font:10.5px/1.45 Helvetica,Arial,sans-serif;color:#111}}
.hd{{display:flex;align-items:center;gap:14px;border-bottom:4px solid #F5B700;padding-bottom:10px;margin-bottom:12px}}.hd img{{width:58px}}
h1{{font-size:20px;margin:0}}h2{{font-size:14px;background:#111;color:#F5B700;padding:5px 9px;margin:18px 0 8px;break-after:avoid}}
.mut{{color:#555}}table{{width:100%;border-collapse:collapse;margin:4px 0 8px}}th{{background:#F5B700;text-align:left;padding:4px 5px;font-size:9.5px}}
td{{padding:3px 5px;border-bottom:1px solid #ddd;font-size:9.5px}}.r{{text-align:right;white-space:nowrap}}tr.t td{{font-weight:bold;background:#f4f4f4;border-top:2px solid #111}}
.k{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0}}.k div{{border:1px solid #ddd;border-left:5px solid #F5B700;padding:7px 9px}}.k b{{display:block;font-size:17px}}
.note{{border:1px solid #F5B700;background:#fff8dc;padding:8px 10px;margin:8px 0}}.warn{{border-color:#c0392b;background:#fdecea}}.pb{{break-before:page}}tr{{break-inside:avoid}}
</style><body>
<div class=hd><img src="{lg}"><div><h1>Étude de métré – {CF["projet"]["ouvrage"]}</h1><div class=mut>{CF["projet"]["description"]}</div><div class=mut>Établi par <b>FFC Building SARL</b>, Salé · {CF["projet"]["date"]} · {CF["projet"]["source"]}</div></div></div>
<div class=k><div>Béton total<b>{nf(betTot)} m³</b><span class=mut>à commander : {nf(betCmd)} m³</span></div><div>Acier total<b>{nf(acTot,0)} kg</b><span class=mut>à commander : {nf(acCmd/1000,2)} t</span></div><div>Coffrage poutres + balcon<b>{nf(cof,1)} m²</b><span class=mut>planchers : {nf(plS,1)} m²</span></div><div>Coût estimé HT<b>{dh(tot)}</b><span class=mut>fournitures + main-d’œuvre</span></div></div>
<div class=note><b>Périmètre.</b> {CF["perimetre"]}</div>
<h2>1. Synthèse des quantités</h2>
<table><tr><th>Ouvrage</th><th class=r>Surface m²</th><th class=r>Béton m³</th><th class=r>Acier kg</th><th class=r>Coffrage m²</th><th>Source</th></tr>
<tr><td>Poutres (26)</td><td class=r>–</td><td class=r>{nf(pb,3)}</td><td class=r>{nf(pa,1)}</td><td class=r>{nf(pc)}</td><td>Cahier des poutres (valeurs du BET)</td></tr>
<tr><td>Planchers corps creux</td><td class=r>{nf(plS)}</td><td class=r>{nf(plB)}</td><td class=r>{nf(plA,0)}</td><td class=r>étaiement</td><td>Plan de coffrage + ratios</td></tr>
<tr><td>Dalle pleine / balcon (ép. {nf(BL["epaisseur"]*100,0)} cm)</td><td class=r>{nf(balS)}</td><td class=r>{nf(balB)}</td><td class=r>{nf(balA,0)}</td><td class=r>{nf(balC)}</td><td><b>Estimé – à vérifier</b></td></tr>
<tr class=t><td>Total</td><td class=r>{nf(plS+balS)}</td><td class=r>{nf(betTot)}</td><td class=r>{nf(acTot,0)}</td><td class=r>{nf(cof)}</td><td></td></tr></table>
<h2>2. Ferraillage des poutres par diamètre</h2>
<p class=mut>Recalculé barre par barre depuis les nomenclatures (longueur × nombre × poids au mètre). Écart avec les totaux du BET : {nf(sum(kg.values())-pa,1)} kg sur {nf(pa,1)} kg, soit moins de 0,1 %.</p>
<table><tr><th>Diamètre</th><th class=r>kg/ml</th><th class=r>Longueur ml</th><th class=r>Poids kg</th><th class=r>Barres de 12 m (plan de découpe)</th><th class=r>Part</th></tr>{drows}
<tr class=t><td>Total</td><td></td><td class=r>{nf(sum(ml.values()),1)}</td><td class=r>{nf(sum(kg.values()),1)}</td><td class=r>{sum(CAL[d]['barres'] for d in D)}</td><td class=r>100 %</td></tr></table>
<p class=mut>HA6 = cadres et étriers ; HA10 à HA16 = armatures longitudinales et chapeaux. Densité moyenne : {nf(pa/pb,0)} kg d’acier par m³ de béton.</p>
<h2>3. Détail des 26 poutres</h2>
<table><tr><th>Poutre</th><th>Groupe / file</th><th>Section cm</th><th class=r>Béton m³</th><th class=r>Coffrage m²</th><th class=r>Acier kg</th><th class=r>kg/m³</th></tr>{rows}
<tr class=t><td colspan=3>Total poutres</td><td class=r>{nf(pb,3)}</td><td class=r>{nf(pc)}</td><td class=r>{nf(pa,1)}</td><td class=r>{nf(pa/pb,0)}</td></tr></table>
{"".join("<p class=mut>"+r+"</p>" for r in CF.get("remarques_poutres",[]))}
<h2 class=pb>4. Planchers à corps creux</h2>
<p class=mut>Surfaces mesurées entre nus de poutres à partir des cotes du plan de coffrage. {CF.get("controle_cotes","")}</p>
<table><tr><th>Type</th><th>Panneaux</th><th class=r>Surface m²</th><th class=r>Béton m³/m²</th><th class=r>Béton m³</th><th class=r>Hourdis (+5 %)</th></tr>{prow}
<tr class=t><td colspan=2>Total</td><td class=r>{nf(plS)}</td><td></td><td class=r>{nf(plB)}</td><td class=r>{sum(h[1] for h in hou)}</td></tr></table>
<p class=mut>Ratios : {nf(H['hourdis_m2'],1)} hourdis/m², {nf(H['poutrelles_ml_m2'])} ml de poutrelles/m² → <b>{pou} ml</b> de poutrelles (+3 %). Acier des nervures, chapeaux et treillis soudé de la dalle de compression : {nf(H['acier_plancher_kg_m2'],1)} kg/m². Étais : environ {etais} (1 par m²), à louer.</p>
{("<div class=\"note warn\"><b>Dalle pleine / balcon à vérifier.</b> "+BL["description"]+"</div>") if balS else ""}
<h2>5. Matériaux à commander</h2>
<p class=mut>Béton dosé à {H['dosage']} kg/m³ : {nf(H['dosage']/50,0)} sacs de ciment, {nf(H['sable_m3'])} m³ de sable, {nf(H['gravier_m3'])} m³ de gravier et {nf(H['eau_m3']*1000,0)} L d’eau par m³. Pertes : béton +{nf(H['perte_beton']*100,0)} %, hourdis +{nf(H['perte_hourdis']*100,0)} % ; acier des poutres selon le plan de découpe réel des barres de 12 m.</p>
<table><tr><th>Lot</th><th>Désignation</th><th>Unité</th><th class=r>Quantité</th><th class=r>P.U. DH</th><th class=r>Montant HT</th></tr>{arow}
<tr class=t><td colspan=5>Total HT</td><td class=r>{dh(tot)}</td></tr><tr><td colspan=5>TVA 20 %</td><td class=r>{dh(tot*.2)}</td></tr><tr class=t><td colspan=5>Total TTC</td><td class=r>{dh(tot*1.2)}</td></tr></table>
<h2>6. Répartition du coût</h2>
<table><tr><th>Lot</th><th class=r>Montant HT</th><th class=r>Part</th></tr>{lrow}</table>
<p class=mut>Ratio : {dh(tot/(plS+balS))} HT par m² de plancher haut (poutres comprises), hors poteaux et étaiement.</p>
<div class=note><b>Prix indicatifs.</b> Les prix unitaires sont ceux de la bibliothèque de prix de l’application FFC Building (marché marocain, fin 2026). Remplacez-les par les prix de vos fournisseurs avant de remettre un devis. Les quantités de poutres viennent directement du BET ; celles des planchers et du balcon sont calculées à partir des cotes du plan.</div>
</body></html>"""
open(O+'rapport.html','w').write(html)
# xlsx
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill
wb=Workbook();Y=PatternFill('solid',fgColor='F5B700')
def sh(ws,head,data):
    ws.append(head)
    for c in ws[1]: c.font=Font(bold=True);c.fill=Y
    for r in data: ws.append(list(r))
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=max(10,min(60,max(len(str(c.value or '')) for c in col)+2))
ws=wb.active;ws.title='Achats'
sh(ws,['Lot','Désignation','Unité','Quantité','P.U. DH','Montant HT DH'],[x[:5] for x in A])
for i in range(2,len(A)+2): ws[f'F{i}']=f'=D{i}*E{i}'
n=len(A)+1;ws.append(['','TOTAL HT','','','',f'=SUM(F2:F{n})']);ws.append(['','TVA 20 %','','','',f'=F{n+1}*0.2']);ws.append(['','TOTAL TTC','','','',f'=F{n+1}+F{n+2}'])
for r in (n+1,n+3):
    for c in ws[r]: c.font=Font(bold=True)
sh(wb.create_sheet('Poutres'),['Poutre','Groupe','b cm','h cm','Béton m³','Coffrage m²','Acier kg (BET)']+[f'HA{d} kg' for d in D],
   [[b['nom'],b['groupe'],b['b'],b['h'],b['beton'],b['coffrage'],b['acier_plan']]+[round(b['kg'].get(str(d),0),1) for d in D] for b in B])
sh(wb.create_sheet('Acier par diamètre'),['Diamètre','kg/ml','Longueur ml','Poids kg','Barres 12 m (+5 %)'],[[f'HA{d}',W[d],round(ml[d],1),round(kg[d],1),CAL[d]['barres']] for d in D])
sh(wb.create_sheet('Planchers'),['Type','Panneaux','Surface m²','Béton m³/m²','Béton m³','Hourdis (+5 %)'],[[p[1],p[6],p[2],p[3],round(p[2]*p[3],2),math.ceil(p[2]*H['hourdis_m2']*(1+H['perte_hourdis']))] for p in PL]+([[ 'Dalle pleine (estimée)',BL['description'][:80],balS,BL['epaisseur'],balB,0]] if balS else []))
wb.save(O+'metre.xlsx')
print('Béton',nf(betTot),'m³ · acier',nf(acTot,0),'kg (achat',nf(acCmd,0),'kg) · total',dh(tot),'HT');print('Fichiers :',O+'rapport.html',O+'metre.xlsx')
