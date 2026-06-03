import pandas as pd
import joblib

# Cargar modelo entrenado
model = joblib.load("ml/models/random_forest.pkl")

# Leer dataset
df = pd.read_csv("data/processed/features.csv")

# Variables de entrada
X = df[[
    "T2M_MIN",
    "T2M_MAX",
    "RH2M",
    "WS2M",
    "PRECTOTCORR"
]]

# Obtener probabilidades
probabilities = model.predict_proba(X)

# Probabilidad de helada
df["prob_helada"] = probabilities[:, 1]

# Coordenadas de ejemplo (Puno)
df["lat"] = -15.84
df["long"] = -70.02

# Seleccionar columnas finales
predictions = df[[
    "lat",
    "long",
    "fecha",
    "prob_helada"
]]

# Guardar archivo final
predictions.to_csv(
    "data/processed/predictions.csv",
    index=False
)

print(predictions.head())

print("\npredictions.csv generado correctamente")