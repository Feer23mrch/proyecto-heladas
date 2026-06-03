import pandas as pd
from OpenGL.GL import *

# Cargar el dataset que ahora contiene 'lat', 'lon' y 'prob_helada'
df_global = pd.read_csv("data/processed/predictions.csv")

def risk_to_color(prob):
    """Convierte la probabilidad en un color (Azul, Amarillo, Rojo)"""
    if prob < 0.3:
        return (0, 0, 1)  # Riesgo bajo
    elif prob < 0.6:
        return (1, 1, 0)  # Riesgo medio
    else:
        return (1, 0, 0)  # Riesgo alto

def draw_heatmap(terrain, current_date):
    """Dibuja el mapa de calor sobre el terreno 3D en base a coordenadas reales"""
    
    # Filtrar datos para el día actual
    df = df_global[df_global["fecha"] == current_date]

    # El tamaño ahora representa grados (longitud/latitud). 
    # 0.45 grados (aprox. 50km) podría ser muy grande. Puedes ajustarlo (ej: 0.1 o 0.15)
    size = 0.15 

    # Offset para centrar el mapa (OPCIONAL). 
    # Si tu terreno 3D se genera a partir de la coordenada 0,0, usa esto.
    # Si tu terreno ya maneja coordenadas reales (-70, -15), omite esta resta.
    LON_CENTER = -70.0
    LAT_CENTER = -15.5

    for _, row in df.iterrows():
        prob = row["prob_helada"]
        r, g, b = risk_to_color(prob)

        # 1. Usar Longitud y Latitud reales del dataset
        # Aplicamos un offset para trasladar las coordenadas a Puno hacia el centro del mundo 3D
        x = row["long"] - LON_CENTER 
        z = row["lat"] - LAT_CENTER

        # Establecer el color con transparencia (alpha = 0.7)
        glColor4f(r, g, b, 0.7)

        # 2. Calcular las esquinas del Quad en el terreno basándonos en la posición geográfica
        y1 = terrain.get_height(x, z) + 0.05
        y2 = terrain.get_height(x + size, z) + 0.05
        y3 = terrain.get_height(x + size, z + size) + 0.05
        y4 = terrain.get_height(x, z + size) + 0.05

        # 3. Dibujar el polígono (Quad)
        glBegin(GL_QUADS)
        glVertex3f(x, y1, z)
        glVertex3f(x + size, y2, z)
        glVertex3f(x + size, y3, z + size)
        glVertex3f(x, y4, z + size)
        glEnd()