import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# Leer dataset procesado
df = pd.read_csv("data/processed/features.csv")

# Variables de entrada
X = df[[
    "T2M_MIN",
    "T2M_MAX",
    "RH2M",
    "WS2M",
    "PRECTOTCORR"
]]

# Variable objetivo
y = df["helada"]

# Separar entrenamiento y prueba
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Crear modelo
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# Entrenar
model.fit(X_train, y_train)

# Predicciones
predictions = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(y_test, predictions)

print(f"\nAccuracy: {accuracy:.4f}")

# Reporte completo
print("\nReporte de clasificación:")
print(classification_report(y_test, predictions))

# Guardar modelo
joblib.dump(model, "ml/models/random_forest.pkl")

print("\nModelo guardado correctamente")