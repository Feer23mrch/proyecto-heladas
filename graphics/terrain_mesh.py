import rasterio
import numpy as np
import os

class TerrainMesh:

    def __init__(self, dem_file, scale_height=0.3, step=4):

        self.dem_file = dem_file
        self.scale_height = scale_height
        self.step = step

        # Buffers OpenGL
        self.verts = None
        self.cols = None
        self.indices = None

        # Límites del terreno (Bounding Box)
        self.min_x = 0.0
        self.max_x = 0.0
        self.min_y = 0.0
        self.max_y = 0.0
        self.min_z = 0.0
        self.max_z = 0.0

        # Datos DEM
        self.height_map = None
        self.rows = 0
        self.cols_count = 0

        # Cargar DEM
        self.load_dem()

    # ==========================================
    # CARGAR DEM
    # ==========================================

    def load_dem(self):

        with rasterio.open(self.dem_file) as dem:
            self.height_map = dem.read(1)

        # Reducir resolución para rendimiento
        self.height_map = self.height_map[
            ::self.step,
            ::self.step
        ]

        # Limpiar negativos
        self.height_map[self.height_map < 0] = 0

        self.rows, self.cols_count = self.height_map.shape

        # ==========================================
        # NORMALIZAR ALTURAS
        # ==========================================

        h_min = np.min(self.height_map)
        h_max = np.max(self.height_map)

        normalized = (
            self.height_map - h_min
        ) / (h_max - h_min)

        heights = normalized * self.scale_height

        # ==========================================
        # GENERAR COORDENADAS
        # ==========================================
        terrain_size = 25.0

        x_axis = np.linspace(
            -terrain_size,
            terrain_size,
            self.cols_count
        )

        z_axis = np.linspace(
            -terrain_size,
            terrain_size,
            self.rows
        )

        grid_x, grid_z = np.meshgrid(
            x_axis,
            z_axis
        )

        # ==========================================
        # GENERAR VÉRTICES
        # ==========================================

        self.verts = np.vstack((
            grid_x.flatten(),
            heights.flatten(),
            grid_z.flatten()
        )).T.astype(np.float32)

        # ==========================================
        # GUARDAR LÍMITES DEL TERRENO (CORRECCIÓN)
        # ==========================================

        self.min_x = np.min(self.verts[:, 0])
        self.max_x = np.max(self.verts[:, 0])
        self.min_y = np.min(self.verts[:, 1])
        self.max_y = np.max(self.verts[:, 1])
        self.min_z = np.min(self.verts[:, 2])
        self.max_z = np.max(self.verts[:, 2])

        # ==========================================
        # GENERAR COLORES
        # ==========================================

        self.cols = self.generate_colors(
            normalized
        )

        # ==========================================
        # GENERAR TRIÁNGULOS
        # ==========================================

        self.indices = self.generate_indices()

        print("===================================")
        print("TERRENO GENERADO")
        print(f"Dimensión DEM: {self.rows}x{self.cols_count}")
        print(f"Vertices: {len(self.verts)}")
        print(f"Triángulos: {len(self.indices)//3}")
        print("===================================")

    # ==========================================
    # GENERAR COLORES DEL TERRENO
    # ==========================================

    def generate_colors(self, normalized):

        norm = normalized.flatten()
        colors = []

        for h in norm:

            # Agua / zonas bajas
            if h < 0.2:
                r = 0.0
                g = 0.2 + h
                b = 0.8

            # Vegetación
            elif h < 0.5:
                r = 0.1
                g = 0.5 + h * 0.5
                b = 0.1

            # Montaña
            elif h < 0.8:
                r = 0.5 + h * 0.3
                g = 0.4
                b = 0.2

            # Nieve
            else:
                r = 1.0
                g = 1.0
                b = 1.0

            colors.append([r, g, b])

        return np.array(colors, dtype=np.float32)

    # ==========================================
    # GENERAR TRIÁNGULOS
    # ==========================================

    def generate_indices(self):

        indices = []

        for z in range(self.rows - 1):

            for x in range(self.cols_count - 1):

                top_left = z * self.cols_count + x
                top_right = top_left + 1

                bottom_left = (
                    (z + 1) * self.cols_count + x
                )

                bottom_right = bottom_left + 1

                # Triángulo 1
                indices.extend([
                    top_left,
                    bottom_left,
                    top_right
                ])

                # Triángulo 2
                indices.extend([
                    top_right,
                    bottom_left,
                    bottom_right
                ])

        return np.array(
            indices,
            dtype=np.uint32
        )

    # ==========================================
    # OBTENER ALTURA
    # ==========================================

    def get_height(self, x, z):

        gx = int(
            ((x + 1.0) / 2.0)
            * (self.cols_count - 1)
        )

        gz = int(
            ((z + 1.0) / 2.0)
            * (self.rows - 1)
        )

        gx = np.clip(gx, 0, self.cols_count - 1)
        gz = np.clip(gz, 0, self.rows - 1)

        index = gz * self.cols_count + gx

        return self.verts[index][1]