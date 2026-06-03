import requests
import pandas as pd
import os
import time


# ==========================================
# PROVINCIAS DE PUNO
# ==========================================

provincias = [
    {"nombre": "Puno", "lat": -15.84, "lon": -70.02},
    {"nombre": "San_Roman", "lat": -15.49, "lon": -70.13},
    {"nombre": "Azangaro", "lat": -14.91, "lon": -70.19},
    {"nombre": "Carabaya", "lat": -14.36, "lon": -70.43},
    {"nombre": "Chucuito", "lat": -16.21, "lon": -69.45},
    {"nombre": "El_Collao", "lat": -16.08, "lon": -69.66},
    {"nombre": "Huancane", "lat": -15.20, "lon": -69.76},
    {"nombre": "Lampa", "lat": -15.36, "lon": -70.36},
    {"nombre": "Melgar", "lat": -14.88, "lon": -70.60},
    {"nombre": "Moho", "lat": -15.36, "lon": -69.50},
    {"nombre": "Sandia", "lat": -14.46, "lon": -69.43},
    {"nombre": "Yunguyo", "lat": -16.25, "lon": -69.08},
    {"nombre": "Putina", "lat": -14.91, "lon": -69.86},
]

# ==========================================
# CONFIG NASA POWER
# ==========================================

BASE_URL = (
    "https://power.larc.nasa.gov/api/temporal/daily/point"
)

PARAMETERS = [
    "T2M_MIN",
    "T2M_MAX",
    "RH2M",
    "WS2M",
    "PRECTOTCORR"
]

START_YEAR = 2000
END_YEAR = 2025

OUTPUT_DIR = "data/raw/climate"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==========================================
# DESCARGA
# ==========================================

for provincia in provincias:

    nombre = provincia["nombre"]
    lat = provincia["lat"]
    lon = provincia["lon"]

    print("=" * 50)
    print(f"Descargando: {nombre}")
    print("=" * 50)

    all_data = []

    for year in range(START_YEAR, END_YEAR + 1):

        start_date = f"{year}0101"
        end_date = f"{year}1231"

        params = {
            "parameters": ",".join(PARAMETERS),
            "community": "AG",
            "longitude": lon,
            "latitude": lat,
            "start": start_date,
            "end": end_date,
            "format": "JSON"
        }

        try:

            response = requests.get(
                BASE_URL,
                params=params,
                timeout=30
            )

            data = response.json()

            variables = data["properties"]["parameter"]

            fechas = list(
                variables["T2M_MIN"].keys()
            )

            rows = []

            for fecha in fechas:

                row = {
                    "fecha": fecha,
                    "T2M_MIN": variables["T2M_MIN"][fecha],
                    "T2M_MAX": variables["T2M_MAX"][fecha],
                    "RH2M": variables["RH2M"][fecha],
                    "WS2M": variables["WS2M"][fecha],
                    "PRECTOTCORR": variables["PRECTOTCORR"][fecha],
                    "provincia": nombre,
                    "lat": lat,
                    "long": lon
                }

                rows.append(row)

            df_year = pd.DataFrame(rows)

            all_data.append(df_year)

            print(f"{year} OK")

            # Evitar spam API
            time.sleep(0.5)

        except Exception as e:

            print(f"Error en {year}: {e}")

    # ======================================
    # GUARDAR CSV PROVINCIA
    # ======================================

    if all_data:

        df_final = pd.concat(
            all_data,
            ignore_index=True
        )

        output_file = os.path.join(
            OUTPUT_DIR,
            f"{nombre}.csv"
        )

        df_final.to_csv(
            output_file,
            index=False
        )

        print(f"Guardado: {output_file}")

print("\nDESCARGA COMPLETADA")