# IDFM correctif terminus

Petite intégration Home Assistant (créée avec Claude, 17/12/2026) qui corrige la bibliothèque `idfm-api` 1.3.1 utilisée par l'intégration [Ile de france Mobilite](https://github.com/droso-hass/idfm).

Problème : dans une gare de départ (Paris Gare de Lyon, Melun…), l'API PRIM renvoie `ExpectedArrivalTime` vide et l'intégration plante (`time data '' does not match format`), d'où « Unknown error » à l'ajout de l'arrêt.

Correctif : avant lecture, les horaires vides sont retirés (l'heure de départ est utilisée), la voie de départ remplace la voie d'arrivée absente, un statut inconnu est ignoré. La pause de nuit de l'intégration (aucune lecture des trains entre 1 h 30 et 5 h 30) est aussi désactivée (v1.1.0).

Installation : Marketplace (HACS) → dépôt personnalisé → redémarrage → Paramètres → Appareils et services → Ajouter « IDFM correctif terminus (Claude) ». À supprimer quand `idfm-api` sera corrigé.
