import json
import os
import pickle as p
import pandas as pd
from flask import Flask, request
from flask_restful import Resource, Api, abort
from flask_restful.reqparse import RequestParser
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

HERE = os.path.dirname(os.path.abspath(__file__))


# Må hete det samme som i notebookene, ellers får ikke pickle lastet modellene.
class ThresholdClassifier(BaseEstimator, ClassifierMixin):
    def __init__(self, estimator, threshold=0.5):
        self.estimator = estimator
        self.threshold = threshold

    def fit(self, x, y):
        if hasattr(self.estimator, 'classes_'):
            self.classes_ = self.estimator.classes_
            return self
        self.estimator.fit(x, y)
        return self

    def predict(self, x):
        probabilities = self.predict_proba(x)
        return (probabilities[:, 1] >= self.threshold).astype(int)

    def predict_proba(self, x):
        return self.estimator.predict_proba(x)


app = Flask("My Backend")
api = Api(app)

categorical_features = ["team", "position", "shot_body_part", "shot_technique", "shot_type"]

feature_names = [
    'team', 'position', 'shot_body_part', 'shot_technique', 'shot_type',
    'under_pressure', 'shot_follows_dribble', 'shot_aerial_won',
    'shot_first_time', 'shot_one_on_one', 'shot_open_goal',
    'minute', 'location_x', 'location_y', 'keeper_x', 'keeper_y',
    'shot_distance_from_goal', 'shot_angle', 'shot_angle_visual',
    'distance_between_shooter_and_keeper', 'distance_between_keeper_and_goal',
    'opponents_within_2_5_yards', 'opponents_2_5_to_5_yards', 'opponents_5_to_10_yards',
    'distance_to_nearest_opponent', 'opponents_in_shot_triangle',
    'goals_for_before', 'goals_against_before', 'score_diff_before',
    'player_goal_rate_before', 'shots_before',
]

# id: (visningsnavn, pickle-fil, resultatfil)
MODEL_FILES = {
    "gb": ("Gradient Boosting", "GB_XG_model.pickle", "model_results.json"),
    "xgb": ("XGBoost", "XGB_XG_model.pickle", "model_results_xgb.json"),
}

# Lastes inn en gang, ikke per forespørsel. Modeller der filene mangler hoppes over.
models = {}
results = {}
model_names = {}
for key, (name, pickle_file, results_file) in MODEL_FILES.items():
    pickle_path = os.path.join(HERE, pickle_file)
    results_path = os.path.join(HERE, results_file)
    if not (os.path.exists(pickle_path) and os.path.exists(results_path)):
        print(f"Hopper over modellen '{key}': fant ikke {pickle_file} eller {results_file}")
        continue
    with open(pickle_path, "rb") as f:
        models[key] = p.load(f)
    with open(results_path, encoding="utf-8") as f:
        results[key] = json.load(f)
    model_names[key] = name

if not models:
    raise RuntimeError("Fant ingen modeller. Legg GB_XG_model.pickle og model_results.json ved siden av denne filen.")

DEFAULT_MODEL = "gb" if "gb" in models else next(iter(models))


def pick_model(key):
    """Returnerer modell-id'en, eller svarer med feil hvis modellen ikke finnes."""
    key = key or DEFAULT_MODEL
    if key not in models:
        abort(404, message=f"Ukjent modell '{key}'. Tilgjengelige modeller: {', '.join(models)}")
    return key


class GetPrediction(Resource):
    def __init__(self):
        self.reqparser = RequestParser()
        for name in feature_names:
            arg_type = str if name in categorical_features else float
            self.reqparser.add_argument(name, type=arg_type, required=True, location="args")
        # Valgfri: brukeren kan justere terskelen selv (standard er modellens egen terskel)
        self.reqparser.add_argument("threshold", type=float, required=False, location="args")
        # Valgfri: hvilken modell som skal brukes ("gb" eller "xgb")
        self.reqparser.add_argument("model", type=str, required=False, location="args")

    def get(self):
        args = self.reqparser.parse_args()
        key = pick_model(args["model"])
        inputs = pd.DataFrame([[args[name] for name in feature_names]], columns=feature_names)

        xg_prob = float(models[key].predict_proba(inputs)[0, 1])
        threshold = args["threshold"]
        if threshold is None:
            threshold = results[key]["meta"]["default_threshold"]

        return {
            "prediction": int(xg_prob >= threshold),
            "xG_probability": round(xg_prob, 4),
            "threshold": threshold,
            "model": key,
        }


class GetModels(Resource):
    """Hvilke modeller som er lastet, slik at frontend kan la brukeren velge."""

    def get(self):
        return [
            {"id": key, "name": model_names[key], "roc_auc": results[key]["test_metrics"]["roc_auc"]}
            for key in models
        ]


class GetOptions(Resource):
    """Lag, posisjoner osv. slik modellene så dem under trening (samme lister for begge modellene)."""

    def get(self):
        pipeline = models[DEFAULT_MODEL].estimator.calibrated_classifiers_[0].estimator
        pre = pipeline.steps[0][1]  # ColumnTransformer
        options = {}
        for _, transformer, columns in pre.transformers_:
            if isinstance(transformer, Pipeline):
                transformer = next((s for _, s in transformer.steps if isinstance(s, OneHotEncoder)), None)
            if isinstance(transformer, OneHotEncoder):
                for column, categories in zip(columns, transformer.categories_):
                    options[column] = [str(c) for c in categories]
        return options


class GetResults(Resource):
    """Testresultater: metrikker, tabell over terskler og kurvene (ROC, PR, kalibrering)."""

    def get(self):
        key = pick_model(request.args.get("model"))
        return results[key]


class GetImportance(Resource):
    """Permutation importance, PDP og SHAP (ligger i resultatfilen under 'importance')."""

    def get(self):
        key = pick_model(request.args.get("model"))
        if "importance" not in results[key]:
            return {"message": "Ingen importance-data i resultatfilen ennå."}, 404
        return results[key]["importance"]


api.add_resource(GetPrediction, "/predict")
api.add_resource(GetModels, "/models")
api.add_resource(GetOptions, "/options")
api.add_resource(GetResults, "/results")
api.add_resource(GetImportance, "/importance")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
