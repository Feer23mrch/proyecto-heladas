import pandas as pd
import glob
import os
import numpy as np

# ==========================================
# RUTAS
# ==========================================

# ¡CAMBIO CLAVE: Ahora apuntamos a la carpeta correcta!
input_folder = "data/raw/climate"
output_folder = "data/processed"

os.makedirs(output_folder, exist_ok=True)

# ==========================================
# LEER ARCHIVOS
# ==========================================

archivos_csv = sorted(
    glob.glob(os.path.join(input_folder, "*.csv")) + 
    glob.glob(os.path.join(input_folder, "*.CSV"))
)

print(f"Archivos encontrados en {input_folder}: {len(archivos_csv)}")

lista_dfs = []

for archivo in archivos_csv:
    try:
        df_temp = pd.read_csv(archivo)
        nombre_archivo = os.path.basename(archivo)

        # Extracción inteligente de la provincia
        nombre_sin_extension = nombre_archivo.replace(".csv", "").replace(".CSV", "")
        partes = nombre_sin_extension.split("_")
        
        # Si la última parte es un número (ej: puno_2025), lo quitamos.
        # Si no tiene números (ej: puno), tomamos el nombre completo.
        if len(partes) > 1 and partes[-1].isdigit():
            provincia = "_".join(partes[:-1])
        else:
            provincia = nombre_sin_extension

        df_temp["provincia"] = provincia

        lista_dfs.append(df_temp)
        print(f"✓ Leído {nombre_archivo} -> {provincia} ({len(df_temp)} filas)")

    except Exception as e:
        print(f"Error leyendo {archivo}: {e}")

# ==========================================
# UNIFICAR
# ==========================================

if len(lista_dfs) == 0:
    raise ValueError("No se encontraron datos válidos. Verifica que la carpeta 'climate' tenga los CSV.")

df = pd.concat(lista_dfs, ignore_index=True)

print(f"\nDataset unificado inicial: {df.shape}")

# ==========================================
# FECHAS
# ==========================================

df["fecha"] = pd.to_datetime(
    df["fecha"].astype(str),
    format="%Y%m%d"
)

# ==========================================
# ORDENAR
# ==========================================

df = df.sort_values(["provincia", "fecha"])

# ==========================================
# FEATURES
# ==========================================

df["amp_termica"] = df["T2M_MAX"] - df["T2M_MIN"]

df["Tmin_lag1"] = df.groupby("provincia")["T2M_MIN"].shift(1)
df["Tmin_lag2"] = df.groupby("provincia")["T2M_MIN"].shift(2)
df["Tmin_lag3"] = df.groupby("provincia")["T2M_MIN"].shift(3)

# Mes
df["mes"] = df["fecha"].dt.month
df["mes_sin"] = np.sin(2 * np.pi * df["mes"] / 12)
df["mes_cos"] = np.cos(2 * np.pi * df["mes"] / 12)

# ==========================================
# VARIABLE OBJETIVO
# ==========================================

df["helada"] = (df["T2M_MIN"] < 0).astype(int)

# ==========================================
# LIMPIEZA
# ==========================================

df = df.dropna()

# ==========================================
# INFORMACIÓN
# ==========================================

print("\nRango temporal:")
print("Inicio:", df["fecha"].min())
print("Fin:", df["fecha"].max())

print("\nCantidad total de registros útiles:")
print(len(df))

print("\nHeladas registradas:")
print(df["helada"].value_counts())

print("\nProvincias:")
print(sorted(df["provincia"].unique()))

# ==========================================
# GUARDAR
# ==========================================

output_path = os.path.join(output_folder, "features.csv")
df.to_csv(output_path, index=False)

print(f"\nDataset guardado exitosamente en: {output_path}")