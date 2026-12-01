# Cadrage : pour qui, quelle décision, quel message

## Le sponsor : Claire Lefèvre (personnage fictif)

**Claire Lefèvre**, directrice technique et innovation (CTO) d'**Altaïs Conseil**, ESN française fictive :
3 000 consultants dont environ 2 000 développeurs, 7 agences. Clients : banque et assurance, secteur public, industrie.

- **Situation.** En 2026, un pilote a équipé 300 développeurs d'un assistant de code ; les autres utilisent des outils
  personnels sans cadre. Les clients demandent des gains de productivité, mais aussi des garanties de qualité et de
  confidentialité.
- **Décision.** Le **14 janvier 2027**, elle présente au comité de direction le **« Plan IA Delivery 2027 »** et doit
  faire voter un budget.
- **Pression.** Le directeur commercial et le directeur financier poussent « **licences pour tous** » (2 000 licences).
- **Soupçon.** Des licences sans garde-fous produiront du code fragile ; la valeur viendra de l'accompagnement.
- **Ce qui lui manque.** Une donnée externe sur ce que les développeurs français font de l'IA et en pensent.
  Notre application est son **benchmark externe**.
- **Usage de l'app.** Le **tableau de bord** devient sa slide au comité (un message, quatre chiffres, une recommandation) ;
  ses 5 responsables de practice utilisent les **axes** pour préparer chaque arbitrage.

## Les 5 arbitrages (un par axe)

| # | Arbitrage | Options | Axe | Membre |
|---|---|---|---|---|
| 1 | Périmètre : à qui donner une licence ? | A. 2 000 développeurs · B. ciblage par profil, montée en charge | Adoption et intensité | M1 |
| 2 | Garde-fous qualité | A. revue actuelle · B. revue renforcée du code généré + tests obligatoires | Capacité, confiance, qualité | M2 |
| 3 | Cas d'usage prioritaires | A. génération de code partout · B. 3 à 5 tâches ciblées | Usages et tâches | M3 |
| 4 | Outils | A. un outil pour tous · B. un principal + option européenne (Mistral AI) | Outils et modèles | M4 |
| 5 | Accompagnement | A. charte seule · B. charte + formation par les pairs + référents | Organisation et adhésion | M5 |

**Ce que l'app ne fait pas :** elle ne mesure ni la productivité, ni la qualité réelle du code, ni le ROI. Elle mesure
ce que **déclarent** des développeurs **volontaires**. Elle éclaire la décision, elle ne la prend pas.

## Le message (Big Idea)

> « Claire, les développeurs français jugent l'IA presque deux fois plus capable qu'en 2025, mais ils en sont moins
> enthousiastes et ne s'y fient que s'ils peuvent vérifier : pour 2027, financez d'abord le dispositif de vérification
> et de formation, puis étendez les licences par profil. »

Titre du tableau de bord : **« L'IA paraît deux fois plus capable, mais séduit moins : financer la vérification avant les licences »**.

## Les 4 chiffres clés (recalculés par `notebooks/01_cadrage.ipynb` et `tests/test_metrics.py`)

Population : développeurs en activité (salariés et indépendants) résidant en France. 2026 : n = 612 ; 2025 : n = 1 127.

| KPI | 2026 | 2025 | Base |
|---|---|---|---|
| Utilisent au moins un outil d'IA au travail | 77,5 % [73,6–80,9] | 72,1 % | 497 / 1 087 répondants à `AISelect` |
| Jugent l'IA bonne sur les tâches complexes (utilisateurs) | 60,8 % | 32,5 % | 342 / 716 |
| Avis favorable sur l'IA (utilisateurs) | 57,4 % | 72,1 % | 378 / 761 |
| Ne s'y fient que s'ils peuvent vérifier | 49,2 % | non comparable | 382 |

## Arc narratif du tableau de bord

1. **Hook** : plus de 3 répondants sur 4 utilisent déjà l'IA. La question n'est plus « faut-il y aller ».
2. **Insight** : chez les utilisateurs, la capacité perçue sur les tâches complexes a presque doublé en un an.
3. **Aha!** : pourtant l'avis favorable recule (72 % → 57 %), la moitié ne s'y fie que si elle peut vérifier, et le
   « code plausible mais faux » est l'erreur la plus coûteuse (69 %).
4. **Action** : voter l'option B (vérification, formation par les pairs, licences par profil).

## Maquette du tableau de bord

```
┌──────────────────────────────────────────────────────────────────────┐
│ TITRE = message                                                       │
│ Bandeau population (qui, 2026, n, volontaires)                        │
├───────────────┬───────────────┬───────────────┬──────────────────────┤
│ KPI adoption  │ KPI capacité  │ KPI avis      │ KPI vérification     │
├───────────────┴───────┬───────┴───────────────┴──────────────────────┤
│ F1 haltères 2025→2026 │ F2 confiance (AITrust), accent « vérifier »  │
├───────────────────────┴──────────────────────────────────────────────┤
│ F3 erreurs coûteuses, accent « code plausible mais faux »            │
├──────────────────────────────────────────────────────────────────────┤
│ Recommandation (option B) · Brief 1 page · liens vers les 5 axes      │
│ Questions exactes · Ce qu'on ne sait pas                              │
└──────────────────────────────────────────────────────────────────────┘
```

## Ce qu'on ne sait pas

Échantillon auto-sélectionné ; n France en baisse (1 409 → 794) ; questions IA 2026 posées surtout aux utilisateurs ;
déclarations et non mesures ; non-réponse en hausse ; formulation de l'avis différente entre les années.
