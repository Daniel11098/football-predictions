# xG-kalkulator for Barcelona

En xG-modell (expected goals) som gir sannsynligheten for at et skudd blir mål, servert som REST-API med Flask og brukt i en React-app der du plasserer skudd på banen og ser resultatet med en gang. Appen har to modeller, Gradient Boosting og XGBoost, som du kan bytte mellom.

![Demo av xG-kalkulatoren](Mandtory3/docs/demo.gif)

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?logo=scikit-learn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-gradient_boosting-189FDD)
![Flask](https://img.shields.io/badge/Flask-REST_API-000000?logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-Vite-61DAFB?logo=react&logoColor=black)

Prosjektet er en obligatorisk oppgave i ITF31519 Practical Machine Learning (HIOF). Det består av modellene, API-et, appen og en rapport om etikk, pålitelighet og bruk.

## Hva er xG?

xG (expected goals) er sannsynligheten for at et skudd blir mål, ut fra hvor skuddet tas, hvordan, og hvem som står i veien. Utfallet av ett skudd er alltid usikkert. Verdien ligger i summen: summerer du xG for alle skuddene i en kamp, får du et tall på hvor farlige sjansene var, uavhengig av hvor mange som ble mål.

## Hva appen gjør

- **Velg modell.** Bytt mellom Gradient Boosting og XGBoost øverst på siden. Resultater, terskel og forklaringer følger valgt modell.
- **Plasser skuddet på banen.** Klikk og dra skytter, keeper og motstandere. Avstand, skuddvinkel, synlig mål og antall motstandere regnes ut fra banen.
- **Se xG.** Sannsynligheten for mål vises som et tall og som 100 prikker («av 100 slike skudd blir omtrent N mål»).
- **Juster terskelen selv.** En slider flytter terskelen for «farlig skudd», og precision, recall og F1 oppdateres på testdata og på treningsdata (out-of-fold). Appen forklarer hva JA og NEI betyr ved valgt terskel.
- **Se hva som påvirker modellen.** Permutation importance, SHAP og partial dependence, med markør for ditt eget skudd.

## Kort om metoden

- **Data:** 12 985 skudd fra 525 kamper med Barcelona (StatsBomb). Hvert skudd har 31 features, som skuddtype og kroppsdel, avstand og vinkel mot mål, keeperens plassering, motstandere nær skuddet og kampstilling. Flere av featurene er laget ut fra rådataene.
- **Oppsett:** De tre nyeste sesongene er testsett. Resten brukes til trening og tuning, med kryssvalidering der skudd fra samme kamp holdes samlet.
- **Modellvalg:** Flere modeller ble sammenlignet (beslutningstre, SGD, random forest, gradient boosting, MLP, Keras-nett og XGBoost, se `Mandtory2`). De endte på omtrent samme nivå (AUC ca. 0,78–0,79). Appen bruker Gradient Boosting og XGBoost.
- **Vekting og kalibrering:** Mål ble vektet fire ganger så tungt som ikke-mål i treningen. Det blåste opp sannsynlighetene, så begge modellene er kalibrert (sigmoid) slik at sannsynlighetene kan leses som xG.
- **Forklarbarhet:** Permutation importance, SHAP og partial dependence. De viktigste featurene er `shot_angle_visual` og `distance_between_shooter_and_keeper`.

## Modellene

| Del | Beskrivelse |
|---|---|
| Data | 12 985 skudd fra 525 kamper med Barcelona (StatsBomb), 2004/05–2020/21 |
| Test | 2018/19–2020/21: 2 478 skudd, 322 mål (102 kamper) |
| Modeller | Gradient Boosting (scikit-learn) og XGBoost, begge i en pipeline, tunet med kryssvalidering i grupper per kamp |
| Vekting | Mål vekt 4, ikke-mål vekt 1 under trening |
| Kalibrering | Sigmoid (`CalibratedClassifierCV`), siden vektingen blåste opp sannsynlighetene |
| Terskel | Gradient Boosting 0,25 og XGBoost 0,28, valgt på treningsdata (out-of-fold) og ikke på testsettet |

**Resultater på testsettet**

| Mål | Gradient Boosting | XGBoost |
|---|---|---|
| ROC-AUC | 0,780 | 0,785 |
| Brier | 0,094 | 0,093 |
| Log-loss | 0,321 | 0,316 |
| Predikerte mål (faktisk: 322) | 339,5 | 330,8 |
| Ved valgt terskel | precision 0,364, recall 0,509 (0,25) | precision 0,411, recall 0,453 (0,28) |

Før kalibreringen predikerte Gradient Boosting 860,7 mål og XGBoost 808,7, mot 322 faktiske. Etter kalibreringen ligger summen nær det faktiske antallet. Forskjellen mellom modellene er liten, og med 322 mål i testsettet er den innenfor det som kan skyldes tilfeldigheter.

## Kom i gang

Du trenger Python og Node.js. Kjør kommandoene fra mappen `Mandtory3`.

```bash
cd Mandtory3

# 1. Backend (port 5000)
pip install -r requirements.txt
python football_prediction_backend.py

# 2. Frontend (port 5173), i et nytt terminalvindu
cd xg-frontend
npm install
npm run dev
```

Åpne <http://localhost:5173>. Vite sender alle kall til `/api` videre til Flask på port 5000.

> Pickle-filene krever de samme pakkeversjonene som modellene ble trent med. De er låst i `requirements.txt` (scikit-learn 1.9.1 og xgboost-cpu 3.4.1). Backenden definerer også klassen `ThresholdClassifier`, som pickle-filene trenger for å laste modellene. Hvis en av modellfilene mangler, hopper backenden over den modellen og kjører med den andre.

## Mandtory2: datainnhenting, EDA og modeller

Den endelige leveringen for Mandtory2 består av to notebooks:

| Notebook | Innhold |
|---|---|
| `Mandtory2/EDA.ipynb` | Utforskende dataanalyse av skuddene |
| `Mandtory2/EnsemblesAndAnns.ipynb` | Modellering og sammenligning av ensemble-modeller og nevrale nett |

Resten av mappen er støtte og tidligere arbeid:

- `Mandtory2/scrapingStatsBombData/StatsBombEventsBarcelona.ipynb` henter hendelsesdata for Barcelona fra StatsBomb.
- `Mandtory2/Mandtory2FirstTry/Ensemble_Models_And_Ann.ipynb` er første forsøk på modelleringen. Den er tatt vare på med kjøringene og er ikke en del av den endelige leveringen.
- `Mandtory2/barcelona_shots.csv` og `Mandtory2/data/` inneholder dataene.

## API

| Endepunkt | Beskrivelse |
|---|---|
| `GET /models` | Hvilke modeller som er lastet (`gb`, `xgb`). |
| `GET /predict` | Tar 31 features som query-parametere, og valgfritt `threshold` og `model` (`gb` eller `xgb`, standard er `gb`). Returnerer `xG_probability`, `threshold`, `prediction` (1 hvis xG er over terskelen) og `model`. |
| `GET /options` | Lag, posisjoner og andre kategorier slik modellene så dem under trening. |
| `GET /results?model=` | Testresultater, tabell over terskler og kurvene (ROC, precision-recall, kalibrering). |
| `GET /importance?model=` | Permutation importance, partial dependence og SHAP. |

Navnene på de 31 featurene står i `feature_names` i `football_prediction_backend.py`.

## Prosjektstruktur

```
Mandtory3/
├── football_prediction_backend.py        Flask-API
├── BestModels/
│   ├── GradientBoosBestModel.ipynb       Gradient Boosting: trening, kalibrering, evaluering
│   └── XGBoostBestModel.ipynb            XGBoost: trening, kalibrering, evaluering
├── GB_XG_model.pickle                    Trent og kalibrert Gradient Boosting
├── XGB_XG_model.pickle                   Trent og kalibrert XGBoost
├── model_results.json                    Resultater og importance (Gradient Boosting), lest av API-et
├── model_results_xgb.json                Resultater og importance (XGBoost), lest av API-et
├── requirements.txt
├── data/xG_Features.csv                  Skuddene modellene er trent på
├── xg-frontend/                          React-appen (Vite)
├── Etikk_rapport_xG.pdf                  Rapport om etikk, pålitelighet og bruk
└── docs/demo.gif
└── docs/demo.gif
```

## Bruk og begrensninger

- **Bruk xG som sum, ikke som ja/nei for ett skudd.** Utfallet av ett skudd er alltid usikkert. Verdien ligger i summen over mange skudd, for eksempel de siste 5–10 kampene. Terskelen finnes bare for ja/nei-visningen i appen.
- **Bare for Barcelona.** Alle kampene har Barcelona med, så modellene bør ikke brukes på andre lag eller ligaer uten ny validering. For motstanderne er summen av xG på testsettet ca. 15 % for høy (Gradient Boosting), men det er usikkert siden det bare er 96 mål.
- **Testsettet er ikke ekstern validering.** Det er nye kamper, men fra samme kilde og med samme lag.
- **Terskelen er et verdivalg.** For Gradient Boosting ved 0,25 er 64 % av de flaggede skuddene falske alarmer, men modellen fanger 51 % av målene. Brukeren kan flytte terskelen.
- **Lagsammenligninger er ikke testet.** Testene måler skuddene og ikke om summene treffer på kampresultater.
- **Tallene om motstanderne gjelder Gradient Boosting.** De er ikke regnet ut for XGBoost.

## Kom i gang med Docker

Med Docker slipper du å installere Python, Node og pakkene selv. Du trenger bare [Docker Desktop](https://www.docker.com/products/docker-desktop/), og den må kjøre.

```bash
cd Mandtory3
docker compose up --build
```

Første bygg tar noen minutter. Åpne deretter <http://localhost:8080>.

Kommandoen starter to containere:

| Container | Hva den gjør | Port |
|---|---|---|
| `backend` | Flask-API-et med begge modellene | 5000 |
| `frontend` | nginx som serverer React-appen og sender `/api` videre til Flask | 8080 |

Stopp med `Ctrl+C`, og rydd opp med `docker compose down`. Neste gang holder det med `docker compose up`. Bruk `--build` igjen hvis du har endret koden, modellene eller resultatfilene. Port 5000 og 8080 må være ledige.

## Data

Dataene er basert på hendelsesdata fra StatsBomb. Sjekk StatsBombs vilkår før du deler dataene videre.