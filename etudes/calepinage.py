"""Plan de découpe des barres de 12 m (premier ajustement décroissant).
Usage : python3 -I calepinage.py poutres.json"""
import json,sys,math
W={6:0.222,8:0.395,10:0.617,12:0.888,14:1.208,16:1.578,20:2.466,25:3.853,32:6.313}
def decoupe(beams,Lb=12.0):
    P={}
    for b in beams:
        for n,d,l in b['bars']: P.setdefault(d,[]).extend([l]*n*b.get('nb',1))
    R={}
    for d,p in sorted(P.items()):
        bins=[]
        for l in sorted(p,reverse=True):
            if l>Lb: raise SystemExit(f'HA{d} : barre de {l} m > {Lb} m, prévoir un recouvrement')
            for x in bins:
                if sum(x)+l<=Lb+1e-9: x.append(l);break
            else: bins.append([l])
        ml=sum(p);R[d]=dict(ml=ml,barres=len(bins),kg_net=ml*W[d],kg_achat=len(bins)*Lb*W[d],chute=1-ml/(len(bins)*Lb),plan=bins)
    return R
if __name__=='__main__':
    R=decoupe(json.load(open(sys.argv[1])))
    for d,r in R.items(): print(f"HA{d}: {r['barres']} barres de 12 m, {r['kg_net']:.0f} kg utiles, {r['kg_achat']:.0f} kg achetés, chute {r['chute']*100:.1f} %")
    print('Total acheté',round(sum(r['kg_achat'] for r in R.values())),'kg ; utile',round(sum(r['kg_net'] for r in R.values())),'kg')
