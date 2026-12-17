# Méthode FFC Building : étude de métré à partir des plans du BET

Fiche de référence pour refaire, sur un autre projet ou dans une autre application, l'étude « béton, ferraillage, coffrage, planchers, achats et coûts » faite en décembre 2026 sur le plancher haut d'une villa R+1 (test réussi : acier recalculé à moins de 0,1 % des totaux du BET).

## 1. Ce qu'il faut recevoir
| Document | Usage |
|---|---|
| Cahier des poutres (PDF texte, une poutre par page : section, BETON25 m³, coffrage m², « Acier HA 500 = … kg », nomenclature `nHA d l=…`) | Quantités exactes des poutres |
| Plan de coffrage du niveau (souvent dessin vectoriel sans texte) | Surfaces de planchers, types (16+4, 12+4, 25+5…), trémies, balcons |
| Idéalement : plans des fondations, poteaux, escaliers, autres niveaux, ferraillage des dalles pleines | Étude complète du gros œuvre |

Le plan reçu par e-mail se télécharge depuis la boîte Gmail de l'entreprise (pièce jointe PDF).

## 2. Étapes
1. **Extraire les poutres** : `python3 -I parse_poutres.py plan.pdf poutres.json`
   - Le script lit chaque page, recalcule l'acier barre par barre (nombre × longueur × poids au mètre) et le compare au total du BET. Toute ligne marquée « ÉCART » doit être relue à la main.
   - Pièges déjà rencontrés et gérés :
     - « Nombre » est tantôt sur la même ligne que le nom, tantôt sur la suivante ;
     - multiplicateur `2*4HA 12` (= 8 barres) ;
     - longueur écrite sans point et ≥ 10 = centimètres ;
     - deux poutres portant le même nom (les compter toutes les deux).
2. **Lire le plan de coffrage** (image : `pdftoppm -r 200 -png`). Relever les cotes entre nus de poutres, par panneau et par type de plancher. Contrôler que les cotes s'additionnent (portées + largeurs de poutres = longueur totale dans chaque sens). Déduire les trémies. Repérer les dalles pleines et les balcons, et les signaler comme « à vérifier » si le ferraillage n'est pas fourni.
3. **Remplir la configuration** : copier `exemple-config.json`, puis saisir le projet, le périmètre, les planchers, la dalle pleine, les hypothèses et les prix.
4. **Plan de découpe de l'acier** : `python3 -I calepinage.py poutres.json`. On achète des barres de 12 m : les barres longues (7 à 8 m) laissent de grosses chutes. Sur le test, il fallait 23 barres de HA16 au lieu de 17 avec un simple +5 %. Toujours chiffrer l'acier des poutres sur ce plan de découpe.
5. **Générer l'étude** : `python3 -I etude.py config.json poutres.json sortie/` produit `rapport.html` et `metre.xlsx`.
   - Le classeur Excel a 4 feuilles : Achats (avec formules), Poutres, Acier par diamètre, Planchers.
   - PDF : ouvrir `rapport.html` dans Chrome, puis Imprimer, puis Enregistrer en PDF (A4, graphiques d'arrière-plan cochés). On peut aussi utiliser Playwright `page.pdf()`.
6. **Relire et livrer**, en signalant toujours :
   - ce que le plan ne couvre pas ;
   - les éléments estimés ;
   - que les prix sont indicatifs.

## 3. Hypothèses par défaut (identiques à la bibliothèque de prix de l'application)
- **Béton armé dosé à 350 kg/m³**, par m³ de béton :
  - 7 sacs de ciment de 50 kg ;
  - 0,4 m³ de sable ;
  - 0,8 m³ de gravier ;
  - 180 L d'eau.
- **Pertes** :
  - béton +3 % ;
  - hourdis +5 % ;
  - poutrelles +3 % ;
  - acier hors poutres +5 % ;
  - fil d'attache = 1 % du poids d'acier.
- **Plancher à corps creux** :
  - 8,3 hourdis par m² ;
  - 1,67 ml de poutrelles par m² ;
  - acier (nervures, chapeaux, treillis) 2,5 kg/m² ;
  - béton 0,07 m³/m² en 16+4, 0,06 en 12+4, 0,11 en 25+5.
- **Ratios d'acier quand le ferraillage manque (kg par m³ de béton)** :
  - semelles 70 ;
  - longrines 110 ;
  - poteaux 140 ;
  - poutres 130 ;
  - dalles pleines 90 ;
  - escaliers 100.
- **Poids de l'acier au mètre (kg/ml)** : HA6 0,222 · HA8 0,395 · HA10 0,617 · HA12 0,888 · HA14 1,208 · HA16 1,578 · HA20 2,466 · HA25 3,853.
- **Prix indicatifs (DH HT)** :
  - ciment 78 le sac ;
  - sable 260 le m³ ;
  - gravier 230 le m³ ;
  - acier 9,8 le kg ;
  - fil d'attache 18 le kg ;
  - hourdis de 16 : 7,5 l'unité ;
  - poutrelle 24 le ml ;
  - coffrage 45 le m² ;
  - main-d'œuvre béton armé 750 le m³ ;
  - main-d'œuvre plancher 90 le m².

## 4. Analyse d'optimisation (toujours dans le respect des normes)
- **Sans toucher à la structure (FFC décide)** :
  - plan de découpe des barres ;
  - acier coupé et façonné par le fournisseur (on paie le poids utile) ;
  - réemploi des chutes longues pour les poteaux et chaînages ;
  - organisation du réemploi du coffrage entre poutres de même hauteur.
- **À soumettre au BET (lui seul décide, il signe et engage l'assurance décennale ; norme sismique RPS 2000)** :
  - poutres dépassant environ 250 kg d'acier par m³ de béton (souvent des poutres plates trop basses) : demander si l'on peut augmenter la hauteur ;
  - planchers épais : vérifier avec les tableaux du fabricant de poutrelles si un type plus mince suffit.
- **Ne jamais réduire** :
  - les cadres et étriers en zones critiques ;
  - les sections déjà au minimum.
- Sur le test, l'économie réaliste allait de 3 000 à 8 000 DH sur un plancher d'environ 140 m².

## 5. Repères de contrôle (test de décembre 2026, plancher d'environ 140 m²)

| Repère | Valeur du test |
|---|---|
| Poutres | 26 poutres ; 11,1 m³ de béton ; 1 845 kg d'acier (166 kg/m³) ; 114 m² de coffrage |
| Béton total | 24 m³ |
| Acier total | 2,4 t (environ 2,6 t achetées) |
| Coût | environ 89 000 DH HT, soit environ 630 DH par m² de plancher (fournitures et main-d'œuvre, hors poteaux et étais) |

Si un nouveau projet donne des valeurs très éloignées, vérifier les saisies.

## 6. Intégration dans une application
L'application FFC Building contient déjà la section « Études & métrés » : dossier de plans par projet, métrés, bibliothèque de prix. Pour la refaire dans une autre application, reprendre ces éléments :
- les constantes `PRX` (prix), `HYPD` (hypothèses) et `OUV` (catalogue d'ouvrages) de `index.html` ;
- les fonctions `metCalc` (calcul) et `metrePdf` / `exportMetre` (exports).

Les scripts de ce dossier en sont la version autonome pour les plans du BET.
