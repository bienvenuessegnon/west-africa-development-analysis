# Prévisions — backtest et calibration

Méthode retenue sur la validation (origine 2004) : **Combinaison ETS + dérive**.

## Validation (données ≤ 2004, prévision sur 10 ans) — MAPE (%)

| methode | electricity | gdp_pc | internet | life_expectancy | population | under5_mortality |
| --- | --- | --- | --- | --- | --- | --- |
| Dernière valeur | 19.73 | 10.05 | 60.62 | 4.47 | 13.67 | 24.63 |
| Dérive | 8.92 | 10.49 | 52.99 | 2.33 | 2.38 | 8.94 |
| Tendance linéaire | 8.8 | 12.38 | 59.2 | 3.14 | 2.98 | 13.87 |
| ETS amorti | 11.64 | 9.39 | 80.69 | 2.11 | 5.3 | 16.59 |
| Combinaison ETS + dérive | 8.29 | 9.58 | 59.57 | 1.97 | 3.64 | 12.46 |

## Backtest (données ≤ 2014, prévision 2015–2024) — MAPE (%)

| methode | electricity | gdp_pc | internet | life_expectancy | population | under5_mortality |
| --- | --- | --- | --- | --- | --- | --- |
| Dernière valeur | 16.64 | 10.56 | 60.14 | 3.09 | 12.22 | 20.44 |
| Dérive | 9.7 | 9.86 | 29.89 | 1.72 | 2.08 | 6.62 |
| Tendance linéaire | 10.0 | 15.22 | 47.78 | 3.1 | 3.66 | 10.77 |
| ETS amorti | 11.89 | 11.45 | 39.93 | 0.89 | 1.71 | 5.17 |
| Combinaison ETS + dérive | 8.32 | 10.13 | 31.41 | 1.13 | 1.69 | 5.08 |

## Backtest — MAE (unités de l'indicateur)

| methode | electricity | gdp_pc | internet | life_expectancy | population | under5_mortality |
| --- | --- | --- | --- | --- | --- | --- |
| Dernière valeur | 7.76 | 148.21 | 18.17 | 1.91 | 3346359.89 | 12.48 |
| Dérive | 3.68 | 171.16 | 7.65 | 1.07 | 486513.3 | 5.1 |
| Tendance linéaire | 3.99 | 291.07 | 12.77 | 1.92 | 624380.74 | 8.89 |
| ETS amorti | 5.03 | 168.45 | 10.51 | 0.54 | 338613.21 | 3.03 |
| Combinaison ETS + dérive | 3.26 | 165.31 | 7.96 | 0.7 | 372830.77 | 3.45 |

## Couverture des intervalles sur le backtest 2015–2024 (%, quantiles estimés sur la validation)

| indicator | couverture_80 | couverture_95 |
| --- | --- | --- |
| life_expectancy | 89.4 | 96.9 |
| gdp_pc | 76.2 | 89.4 |
| under5_mortality | 93.8 | 98.8 |
| electricity | 90.7 | 94.7 |
| internet | 85.0 | 95.0 |
| population | 95.0 | 100.0 |
