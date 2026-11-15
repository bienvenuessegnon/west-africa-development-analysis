# Le Bénin et l'Afrique de l'Ouest en données (1990–2024) et prévisions 2025–2034

![tests](https://github.com/bienvenuessegnon/west-africa-development-analysis/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11%20|%203.12-blue)
![Licence](https://img.shields.io/badge/licence-MIT-green)

**Démo en ligne : [west-africa-development.onrender.com](https://west-africa-development.onrender.com)** — explorer l'historique et les prévisions 2025–2034 de chaque pays (hébergement gratuit : le premier chargement peut prendre ~1 minute).

Analyse exploratoire et modélisation du développement du **Bénin** et de ses **15 voisins d'Afrique de l'Ouest**
à partir des *World Development Indicators* de la Banque mondiale : santé, revenu, électricité, Internet, eau,
démographie, puis **prévisions à 10 ans (2025–2034)** avec intervalles de prédiction et backtest. Projet Python
reproductible (pandas, matplotlib, scikit-learn, statsmodels), avec tests, intégration continue et une petite app Streamlit.

*Exploratory analysis, life-expectancy modelling and backtested 10-year forecasts (2025–2034, with prediction intervals) for Benin and 15 West African neighbours, using World Bank World Development Indicators.*

## Contexte

On entend souvent que « l'Afrique de l'Ouest progresse », mais à quel rythme, et où se situe réellement le Bénin
par rapport au Togo, au Nigeria, au Niger, au Ghana ou au Sénégal ? Ce projet répond avec des chiffres officiels,
puis teste une question de data science plus exigeante : **des indicateurs socio-économiques permettent-ils de
prédire l'espérance de vie**, dans le temps et pour un pays jamais vu ?

## Données

| | |
| --- | --- |
| **Jeu de données** | *World Development Indicators* (WDI), Banque mondiale |
| **Version Kaggle** | [theworldbank/world-development-indicators](https://www.kaggle.com/datasets/theworldbank/world-development-indicators) |
| **Source utilisée** | API officielle de la Banque mondiale v2 — <https://api.worldbank.org/v2/> |
| **Licence** | [CC BY 4.0](https://datacatalog.worldbank.org/public-licenses) — *The World Bank: World Development Indicators* |
| **Périmètre** | 16 pays d'Afrique de l'Ouest (classification ONU) + agrégats Afrique subsaharienne et Monde, 1990–2025, 12 indicateurs (2025 : PIB, population et urbanisation seulement) |
| **Instantané** | téléchargé le 15/11/2026 (mise à jour WDI du 11/11/2026, sans révision des valeurs antérieures), versionné dans `data/` (≈ 350 Ko) |

**Pourquoi l'API plutôt que le fichier Kaggle ?** Le jeu Kaggle est publié par le compte officiel de la Banque
mondiale et alimenté par la même base WDI, mais son téléchargement exige un compte et un jeton Kaggle, et sa
dernière version s'arrête avant les années récentes. Le pipeline interroge donc directement la source d'origine,
ce qui donne les mêmes séries, à jour jusqu'en 2024, sans identifiants. Détails et attribution : [`data/README.md`](data/README.md).

Indicateurs : espérance de vie, PIB par habitant (USD constants 2015), croissance du PIB, population, population
urbaine, fécondité, mortalité des moins de 5 ans, accès à l'électricité, utilisateurs d'Internet, abonnements mobiles,
accès à l'eau potable de base, achèvement du primaire.

## Questions

1. Où se situe le Bénin face à ses voisins aujourd'hui (2024) ?
2. Comment l'espérance de vie, l'électricité et Internet ont-ils évolué depuis 2000 ?
3. Quels indicateurs évoluent avec l'espérance de vie ?
4. Peut-on prédire l'espérance de vie (a) des années futures, (b) d'un pays jamais vu, mieux qu'une référence simple ?
5. Où en seront les 16 pays en 2034 si les tendances se poursuivent, et avec quelle incertitude ?

## Résultats clés

Tous les chiffres ci-dessous sont produits par le code (`reports/key_figures.json`, `reports/metrics.md`).
Rangs calculés parmi les 16 pays, du plus élevé au plus faible.

**1. Espérance de vie : le Bénin a le plus petit gain de la région depuis 2000.**
60,96 ans en 2024 (13e/16), contre une médiane ouest-africaine de 62,2 ans et 62,8 ans pour l'Afrique subsaharienne.
Le gain 2000–2024 n'est que de **+4,4 ans**, le plus faible des 16 pays (médiane +9,6 ; Sierra Leone +17,1).
Le Bénin partait pourtant d'un niveau plutôt élevé (56,6 ans en 2000) ; les pays partis de plus bas ont rattrapé leur retard.

![Espérance de vie](reports/figures/01_esperance_de_vie.png)

**2. Revenu : au-dessus de la médiane, mais une croissance modeste.**
PIB par habitant de **1 325 USD** (constants 2015) en 2024, 7e/16, au-dessus de la médiane régionale (1 096 USD) mais sous
la moyenne subsaharienne (1 589 USD). Il est passé de 861 USD en 2000, soit **+1,81 % par an** en moyenne, alors que la
population a doublé (7,2 → 14,5 millions).

![PIB par habitant](reports/figures/02_pib_par_habitant.png)

**3. Électricité : un rattrapage spectaculaire.**
L'accès est passé de **21,5 % à 59,0 %** de la population (+37,5 points, médiane régionale +36,1 sur 14 pays comparables),
ce qui place le Bénin 8e/16, au-dessus de l'Afrique subsaharienne (55,1 %). Les écarts restent énormes : de 21 % (Niger) à 98 % (Cabo Verde).

![Électricité](reports/figures/03_electricite.png)

**4. Internet : de quasi zéro à un tiers de la population.**
0,2 % d'utilisateurs en 2000, **34,0 %** en 2024 (10e/16, médiane 38,1 %, Cabo Verde 74,7 %).

![Internet](reports/figures/04_internet.png)

**5. L'espérance de vie suit surtout la mortalité infantile et la fécondité, moins le revenu.**
Corrélations de Spearman sur 391 observations pays-année : mortalité des moins de 5 ans **−0,96**, fécondité **−0,78**,
Internet +0,73, eau potable +0,60, urbanisation +0,57, électricité +0,56, PIB par habitant seulement **+0,42**.
Au Bénin, la mortalité des moins de 5 ans a presque été divisée par deux (135 → 74,7 ‰) et la fécondité est passée de 5,9 à 4,5
enfants par femme (4e plus élevée de la région).

![Corrélations](reports/figures/05_correlations.png)

### Modélisation

Cible : espérance de vie. Variables : log(PIB/hab.), électricité, eau potable, fécondité, urbanisation, Internet
(la mortalité infantile est exclue car elle entre presque mécaniquement dans le calcul de la cible).
391 observations complètes, 2000–2024. Modèle retenu sur une **validation 2013–2016** avant de toucher au test.

| Protocole | Modèle | MAE (ans) | RMSE | R² |
| --- | --- | ---: | ---: | ---: |
| Temporel, test 2017–2024 | Référence : dernière valeur connue | 1,367 | 1,697 | 0,872 |
| | Référence : tendance linéaire par pays | 1,043 | 1,398 | 0,913 |
| | Régression ridge | 3,700 | 4,394 | 0,140 |
| | Forêt aléatoire | 2,565 | 3,421 | 0,479 |
| | **Tendance par pays + correction ridge** | **0,993** | **1,342** | **0,920** |
| Pays jamais vu (16 plis) | Référence : moyenne des autres pays la même année | 4,192 | 5,489 | 0,123 |
| | Régression ridge | 4,220 | 5,432 | 0,142 |
| | Forêt aléatoire | 4,572 | 6,245 | −0,135 |

**6. Ce qui prédit le mieux l'avenir d'un pays, c'est sa propre trajectoire.**
- Les modèles « en niveau » (ridge, forêt aléatoire) font bien pire que les références simples.
- Le modèle hybride (tendance par pays + petite correction ridge) bat de peu la tendance seule (MAE 0,99 vs 1,04 an) ;
  la correction repose presque entièrement sur Internet (importance par permutation 0,014 an). **Gain marginal, non causal.**
- Pour le Bénin seul, la tendance reste meilleure (MAE 0,16 an contre 0,21 pour l'hybride). Le creux de 2021 (COVID-19) est visible.
- Pour un **pays jamais vu**, les indicateurs ne font pas mieux que la moyenne des autres pays : les écarts entre pays
  dépendent de facteurs absents des données (systèmes de santé, conflits, épidémies…).

![Bénin, observé vs prédit](reports/figures/06_modele_benin_temporel.png)
![Erreurs des modèles](reports/figures/07_modele_erreurs.png)

## Prévisions 2025–2034

Six indicateurs sont projetés pour les 16 pays jusqu'en 2034 : espérance de vie, PIB par habitant (USD constants 2015),
mortalité des moins de 5 ans, accès à l'électricité, utilisateurs d'Internet, population.
Fichier complet : [`data/processed/forecasts_2025_2034.csv`](data/processed/forecasts_2025_2034.csv)
(prévision centrale + intervalles 80 % et 95 %, depuis la dernière année observée : 2025 pour le PIB et la population, 2024 sinon).

### Méthode

- **Pays par pays, sur une échelle transformée** : `log` pour les grandeurs positives (PIB, population, mortalité),
  `logit` pour les pourcentages (électricité, Internet), ce qui garde les prévisions **entre 0 et 100 %** avec une
  croissance de type logistique ; identité pour l'espérance de vie.
- **Méthodes comparées** : dernière valeur connue, dérive (marche aléatoire avec dérive), tendance linéaire,
  lissage exponentiel à **tendance amortie** ETS(A,Ad,N) (`statsmodels`), et la **combinaison** ETS amorti + dérive (moyenne).
- **Choix sans fuite** : la méthode est choisie sur une validation (données ≤ 2004, prévision 2005–2014) par le meilleur
  rang moyen d'erreur sur les six indicateurs → **combinaison ETS amorti + dérive** (rang moyen 2,0, contre 2,17 pour la dérive).
- **Intervalles empiriques** : à l'horizon h, ± le quantile 80 % ou 95 % des erreurs commises au même horizon lors des
  backtests (sur l'échelle transformée). Les intervalles théoriques d'ETS étaient beaucoup trop étroits à 10 ans.

### Backtest : prévisions faites en 2014, comparées aux valeurs observées 2015–2024

Erreur absolue moyenne en % (MAPE), horizons 1 à 10 ans, 16 pays (`reports/forecast.md`) :

| Méthode | Espérance de vie | PIB/hab. | Mortalité < 5 ans | Électricité | Internet | Population |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dernière valeur | 3,09 | 10,56 | 20,44 | 16,64 | 60,14 | 12,22 |
| Dérive | 1,72 | **9,86** | 6,62 | 9,70 | **29,89** | 2,08 |
| Tendance linéaire | 3,10 | 15,22 | 10,77 | 10,00 | 47,78 | 3,66 |
| ETS amorti | **0,89** | 11,45 | 5,17 | 11,89 | 39,93 | 1,71 |
| **Combinaison (retenue)** | 1,13 | 10,13 | **5,08** | **8,32** | 31,41 | **1,69** |

En unités : la combinaison se trompe en moyenne de **0,70 an** d'espérance de vie (dernière valeur : 1,91),
**3,26 points** d'accès à l'électricité (7,76), **3,45 ‰** de mortalité des moins de 5 ans (12,48) et **7,96 points** d'Internet (18,17).

- Elle est la meilleure ou presque partout, sans être imbattable : la dérive fait mieux pour le PIB et Internet,
  l'ETS seul pour l'espérance de vie.
- Le **PIB par habitant reste difficile à prévoir** : environ 10 % d'erreur moyenne, quelle que soit la méthode.
- **Couverture réelle des intervalles** (quantiles estimés sur la validation, vérifiés sur 2015–2024) :
  80 % → 76 % à 95 % selon l'indicateur ; 95 % → 89 % à 100 %. Le PIB est le moins bien couvert (76 % et 89 %).

![Backtest par horizon](reports/figures/13_backtest_horizon.png)

### Le Bénin en 2034 (prévision centrale, intervalles 80 % et 95 %)

| Indicateur | Dernière valeur | 2034 | Intervalle 80 % | Intervalle 95 % |
| --- | ---: | ---: | ---: | ---: |
| Espérance de vie (années) | 60,96 (2024) | **62,5** | 60,3 – 64,8 | 56,9 – 68,2 |
| PIB par habitant (USD 2015) | 1 398 (2025) | **1 787** | 1 383 – 2 308 | 1 263 – 2 528 |
| Mortalité des moins de 5 ans (‰) | 74,7 (2024) | **57,1** | 45,6 – 71,5 | 42,5 – 76,7 |
| Accès à l'électricité (%) | 59,0 (2024) | **67,8** | 54,3 – 78,8 | 50,2 – 81,4 |
| Utilisateurs d'Internet (%) | 34,0 (2024) | **59,9** | 21,5 – 89,1 | 8,3 – 96,1 |
| Population (millions) | 14,81 (2025) | **18,66** | 17,55 – 19,83 | 16,92 – 20,57 |

- **Espérance de vie** : si la tendance lente du Bénin se poursuit, il passerait du 13e au **15e rang sur 16** en 2034,
  devant le seul Nigeria. Les intervalles des pays voisins se chevauchent toutefois largement.
- **Revenu et population** : le PIB par habitant progresserait d'environ 2,8 % par an et la population d'environ 2,6 % par an.
- **Électricité** : la prévision démarre sous la dernière valeur (55,6 % en 2025, contre 59,0 % observé en 2024), car le
  lissage ETS atténue le saut récent de la série (42,0 % en 2021 → 56,5 % en 2022).
- **Internet** : l'intervalle est très large (21 % à 89 % à 80 %) ; la diffusion d'Internet est le phénomène le moins prévisible.

![Prévisions Bénin](reports/figures/09_previsions_benin.png)
![Espérance de vie, 16 pays](reports/figures/10_previsions_esperance_vie_16_pays.png)
![Classement 2034](reports/figures/12_classement_2034_esperance_vie.png)

Graphique complémentaire : [électricité, 16 pays](reports/figures/11_previsions_electricite_16_pays.png).

### Limites des prévisions

- Ce sont des **extrapolations de tendances**, pas des scénarios : aucun choc n'est modélisé (crise économique,
  conflit, épidémie, politique d'électrification…). À 10 ans, l'incertitude réelle est probablement plus grande que les intervalles.
- Les intervalles reposent sur environ 16 pays × 2 origines de backtest : les bornes à 95 % sont imprécises.
- Les séries WDI contiennent des ruptures (nouvelles enquêtes, révisions) que les modèles lissent ou extrapolent mal.
- Chaque pays est prévu indépendamment, sans cohérence régionale ni lien entre indicateurs.

## Structure

```
west-africa-development-analysis/
├── data/
│   ├── raw/                  # instantané WDI (format long) + metadata.json
│   ├── processed/panel.csv   # panel pays × année
│   ├── processed/forecasts_2025_2034.csv  # prévisions + intervalles
│   └── README.md             # source, licence, attribution
├── notebooks/
│   ├── 01_exploration.ipynb  # tendances, comparaisons, corrélations
│   ├── 02_modelisation.ipynb # splits, références, modèles, métriques
│   └── 03_previsions.ipynb   # backtest, intervalles, prévisions 2025–2034
├── reports/
│   ├── figures/              # graphiques PNG
│   ├── key_figures.json      # chiffres clés
│   ├── metrics.md            # résultats de la modélisation
│   └── forecast.md           # backtest et couverture des prévisions
├── app.py                    # app Streamlit (exploration interactive)
├── scripts/build_notebooks.py
├── src/
│   ├── config.py             # pays, indicateurs, chemins
│   ├── data.py               # téléchargement API + construction du panel
│   ├── analysis.py           # variations, taux de croissance, rangs, corrélations
│   ├── plots.py              # graphiques
│   ├── report.py             # chiffres clés + figures 01–05
│   ├── model.py              # références, modèles, évaluations, figures 06–08
│   ├── forecast.py           # prévisions 2025–2034, backtest, intervalles
│   └── plots_forecast.py     # graphiques des prévisions (figures 09–13)
├── tests/                    # pytest (sans réseau)
└── .github/workflows/tests.yml
```

## Installation

```bash
git clone https://github.com/bienvenuessegnon/west-africa-development-analysis.git
cd west-africa-development-analysis
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Utilisation

```bash
python -m src.data               # construit le panel depuis l'instantané (--refresh pour retélécharger)
python -m src.report             # chiffres clés + figures 01–05
python -m src.model              # modélisation + figures 06–08 + reports/metrics.md
python -m src.forecast           # backtest + prévisions 2025–2034 + figures 09–13 + reports/forecast.md
python scripts/build_notebooks.py  # régénère et exécute les deux notebooks
python -m pytest -q              # tests
```

### Application Streamlit (optionnelle)

Pour explorer l'historique et les prévisions d'un pays (et le comparer à d'autres) :

```bash
pip install -r requirements-app.txt
streamlit run app.py
```

L'application lit `data/processed/panel.csv` et `data/processed/forecasts_2025_2034.csv`.
Elle est déployée sur Render (offre gratuite, redéploiement automatique à chaque push sur `main`) :
<https://west-africa-development.onrender.com>.

## Limites

- **Petit échantillon** : 16 pays, 391 observations complètes ; les conclusions de modélisation restent fragiles.
- **Données estimées et révisées** : beaucoup de valeurs WDI sont des estimations ou interpolations (enquêtes peu fréquentes)
  et sont révisées à chaque publication ; un `--refresh` peut modifier les chiffres.
- **Valeurs manquantes** : l'achèvement du primaire est trop lacunaire pour être utilisé ; l'électricité manque en 2000 pour
  la Guinée-Bissau et le Libéria.
- **Corrélation ≠ causalité** : les indicateurs progressent tous avec le temps ; leurs corrélations reflètent en partie cette tendance commune.
- **Nowcast plutôt que prévision** : le modèle hybride utilise les indicateurs de la même année, qui ne seraient pas connus à l'avance.
- **Choc COVID-19** : la période de test inclut 2020–2021, ce qui pénalise tous les modèles.

## Auteur

[Bienvenu ESSEGNON](https://github.com/bienvenuessegnon) · [LinkedIn](https://www.linkedin.com/in/bienvenuessegnon)

Code sous licence MIT. Données : Banque mondiale, World Development Indicators, CC BY 4.0. Ce projet n'est ni affilié
ni approuvé par la Banque mondiale.
