# FFC Building — suivi de chantiers

Application web installable (PWA) de FFC Building SARL : projets (fiches, dossier de plans par projet, métrés et estimations des coûts avec liste d’achats, bibliothèque de prix, planification Gantt, compte de résultat, suivi des budgets), trésorerie (comptes caisse & banque, journal, opérations), clients, devis, bons de livraison et factures avec export PDF, bons de commande fournisseurs, paiements clients, gestion de stock (articles, mouvements, alertes de stock bas), bulletins de paie (CNSS, AMO, IR, PDF), congés et absences (planning, soldes), bordereau CNSS mensuel, comptabilité (journal, grand livre, balance, déclaration de TVA, compte de produits et charges, export Excel pour le comptable), gestion documentaire (fichiers et photos par projet ou client), rentabilité par client, fournisseurs, achats, dépenses, sous-traitants, personnel, pointage, masse salariale, parc machines et journal de chantier.

- Fonctionne sans connexion internet une fois installée.
- Les données sont enregistrées sur l'appareil uniquement (aucune donnée n'est stockée dans ce dépôt).
- Sauvegarde et restauration : Paramètres > Télécharger / Restaurer une sauvegarde.

Installation sur téléphone : ouvrir l'adresse du site dans Chrome, menu ⋮ > « Installer l'application ».

## Espace partagé (plusieurs téléphones)

L'application peut partager les mêmes données entre plusieurs téléphones grâce à Firebase (offre gratuite).

- Tant que `firebase-config.js` contient `null`, les données restent sur l'appareil.
- Une fois la configuration Firebase collée dans `firebase-config.js`, l'application demande une connexion (e-mail + mot de passe) et synchronise les données en temps réel, y compris hors connexion (envoi au retour du réseau).
- Les règles d'accès à coller dans Firebase sont dans `firestore.rules` : seuls les e-mails listés peuvent lire et écrire.
- Paramètres > « Envoyer les données de ce téléphone dans l'espace partagé » copie les données déjà saisies sur un téléphone.
