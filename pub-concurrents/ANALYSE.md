# Consigne d'analyse (lue par Claude à chaque exécution)

1. Lancer `python3 pub-concurrents/collecte.py`.
2. Lire le fichier `pub-concurrents/donnees/pubs-<date>.json` produit.
3. Pour chaque pub retenue, analyser :
   - **Accroche** (première phrase) et pourquoi elle arrête le scroll
   - **Angle** (douleur, désir, curiosité, preuve, autorité…)
   - **Promesse** et **offre** (prix, bonus, urgence)
   - **Objections traitées**
   - **Appel à l'action**
   - **Indices de performance** : jours actifs, nb de variantes, portée UE
4. Synthèse :
   - Top 10 toutes marques confondues
   - Tendances (angles et formats qui reviennent)
   - Nouveautés depuis le rapport précédent
   - 5 idées de pubs adaptées à OCCULT (appliquer la skill occult-copywriter)
5. Mettre à jour `pub-concurrents/rapports/index.html` (même structure que le rapport
   précédent) puis republier la page « Veille pubs concurrents » :
   artifact slug `85048879-704a-4eb5-8327-d81d258f7337` (publish_files avec base_version
   lue via get_artifact). Commit + push sur la branche de travail.
