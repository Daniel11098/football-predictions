# xG-kalkulator (React)

Frontend til xG-modellene. Brukeren plasserer et skudd på en bane, og siden kaller `/predict` i Flask-backenden og viser sjansen for mål (xG). Siden har to modeller, Gradient Boosting og XGBoost, som brukeren kan bytte mellom. Begge modellene er kalibrert, så sannsynligheten kan leses som xG.

## Kjøre prosjektet

### Med Docker (fra mappen over)

```
docker-compose up --build
```

Frontend ligger på http://localhost:8080 og backend på http://localhost:5000.

### Lokalt (to terminaler)

**1. Backend** (fra mappen med pickle-filene):

```
python football_prediction_backend.py
```

**2. Frontend** (fra denne mappen):

```
npm install
npm run dev
```

Åpne adressen Vite skriver ut, vanligvis http://localhost:5173.
Vite sender alle kall som starter med `/api` videre til Flask på port 5000, så CORS trengs ikke i backend.

## API-et

- `GET /models`: hvilke modeller som er lastet (`gb`, `xgb`)
- `GET /options`: lag, posisjoner osv. Kategoriene leses ut av `OneHotEncoder` i pipelinen, så nedtrekkslistene har akkurat de verdiene modellene kjenner.
- `GET /predict`: xG for ett skudd. Parametere er de 31 featurene, og valgfritt `threshold` og `model` (`gb` eller `xgb`).
- `GET /results?model=`: testmetrikker, terskeltabell og kurver
- `GET /importance?model=`: permutation importance, PDP og SHAP

## Hva frontend regner ut selv

Fra skytter- og keeperposisjonen på banen regnes disse ut:
avstand til mål, skuddvinkel, synlig mål, avstand skytter–keeper, avstand keeper–mål, og alt som handler om motstandere.
Formlene for de fem første er sjekket mot de fem første radene i datasettet (`npm test`).

Tre antagelser er ikke verifisert mot datasettet:

- motstandere telles uten keeper
- grensene er innen 2,5 / over 2,5 til 5 / over 5 til 10 yard
- skuddtrekanten er trekanten mellom skytteren og de to stolpene

`player_goal_rate_before` og `shots_before` legges inn for hånd i skjemaet og bør ha samme definisjon som i datasettet.

## Filer

- `src/lib/features.js`: utregninger og bygging av de 31 parameterne
- `src/lib/api.js`: kall til Flask
- `src/components/Pitch.jsx`: banen (SVG) med dra og slipp
- `src/components/Result.jsx`: resultatet med 100 prikker
- `src/components/ShotForm.jsx`: skjemaet
- `src/components/ThresholdPanel.jsx`: terskel, precision/recall/F1 og testresultater
- `src/components/Importance.jsx`: permutation importance, SHAP og partial dependence
