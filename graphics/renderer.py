import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

from graphics.terrain_mesh import TerrainMesh


def motor_gl():

    pygame.init()

    # ==========================================
    # RESOLUCIÓN
    # ==========================================

    res = (1400, 900)

    pygame.display.set_mode(
        res,
        DOUBLEBUF | OPENGL
    )

    pygame.display.set_caption(
        "Región de Puno - Terreno 3D"
    )

    # ==========================================
    # OPENGL
    # ==========================================

    glViewport(0, 0, res[0], res[1])

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    # Mayor campo visual
    gluPerspective(
        60,
        (res[0] / res[1]),
        0.1,
        5000.0
    )

    glMatrixMode(GL_MODELVIEW)

    # Fondo oscuro
    glClearColor(
        0.04,
        0.04,
        0.07,
        1.0
    )

    # Profundidad
    glEnable(GL_DEPTH_TEST)

    # ==========================================
    # ILUMINACIÓN
    # ==========================================

    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)

    glColorMaterial(
        GL_FRONT_AND_BACK,
        GL_AMBIENT_AND_DIFFUSE
    )

    # Luz ambiental
    glLightfv(
        GL_LIGHT0,
        GL_AMBIENT,
        [0.4, 0.4, 0.4, 1.0]
    )

    # Luz difusa
    glLightfv(
        GL_LIGHT0,
        GL_DIFFUSE,
        [1.0, 1.0, 1.0, 1.0]
    )

    # Posición de la luz
    glLightfv(
        GL_LIGHT0,
        GL_POSITION,
        [500.0, 1000.0, 500.0, 1.0]
    )

    # ==========================================
    # CARGAR TERRENO
    # ==========================================
    terrain = TerrainMesh (
        "data/raw/dem/puno_dem.tif",
        scale_height=50, # Nota: 350 es muy alto para una base de 50x50, se verá muy estirado.
        step=2
    )

    # ==========================================
    # CENTRAR EL MAPA
    # ==========================================

    center_x = (terrain.min_x + terrain.max_x) / 2.0
    center_y = (terrain.min_y + terrain.max_y) / 2.0
    center_z = (terrain.min_z + terrain.max_z) / 2.0

    terrain_width = terrain.max_x - terrain.min_x
    terrain_height_dim = terrain.max_y - terrain.min_y
    terrain_depth = terrain.max_z - terrain.min_z

    # Tomamos la dimensión más grande (en tu caso será la altura: 350)
    max_dimension = max(
        terrain_width,
        terrain_height_dim,
        terrain_depth
    )

    # ==========================================
    # CONTROLES
    # ==========================================

    rot_x = 45.0 # Empezar mirando un poco más desde arriba
    rot_y = 0.0

    # Alejar la cámara lo suficiente para ver todo el terreno
    zoom = -max_dimension * 1.5

    pan_x = 0.0
    pan_y = 0.0 # Lo dejamos en 0 porque ahora centramos en Y también

    click_izq = False
    click_der = False

    clock = pygame.time.Clock()

    # ==========================================
    # LOOP PRINCIPAL
    # ==========================================

    corriendo = True

    while corriendo:

        # ======================================
        # EVENTOS
        # ======================================

        for ev in pygame.event.get():

            if ev.type == pygame.QUIT:
                corriendo = False

            # Zoom rueda mouse
            if ev.type == pygame.MOUSEWHEEL:
                zoom += ev.y * (max_dimension * 0.05)

            # Mouse botones
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if ev.button == 1:
                    click_izq = True
                if ev.button == 3:
                    click_der = True

            if ev.type == pygame.MOUSEBUTTONUP:
                if ev.button == 1:
                    click_izq = False
                if ev.button == 3:
                    click_der = False

            # Movimiento mouse
            if ev.type == pygame.MOUSEMOTION:
                dx, dy = ev.rel

                # Rotar
                if click_izq:
                    rot_x += dy * 0.4
                    rot_y += dx * 0.4

                # Mover cámara
                if click_der:
                    pan_x += dx * (max_dimension * 0.001)
                    pan_y -= dy * (max_dimension * 0.001)

        # ======================================
        # LIMPIAR
        # ======================================

        glClear(
            GL_COLOR_BUFFER_BIT |
            GL_DEPTH_BUFFER_BIT
        )

        glLoadIdentity()

        # ======================================
        # TRANSFORMACIONES
        # ======================================

        glTranslatef(pan_x, pan_y, zoom)

        # Rotaciones cámara
        glRotatef(rot_x, 1, 0, 0)
        glRotatef(rot_y, 0, 1, 0)

        # Centrar el DEM (Ahora en los 3 ejes)
        glTranslatef(
            -center_x,
            -center_y,
            -center_z
        )

        # ======================================
        # RENDER TERRENO
        # ======================================

        glEnableClientState(GL_VERTEX_ARRAY)
        glEnableClientState(GL_COLOR_ARRAY)

        glVertexPointer(
            3,
            GL_FLOAT,
            0,
            terrain.verts
        )

        glColorPointer(
            3,
            GL_FLOAT,
            0,
            terrain.cols
        )

        # Triángulos reales
        glDrawElements(
            GL_TRIANGLES,
            len(terrain.indices),
            GL_UNSIGNED_INT,
            terrain.indices
        )

        glDisableClientState(GL_COLOR_ARRAY)
        glDisableClientState(GL_VERTEX_ARRAY)

        # ======================================
        # UPDATE
        # ======================================

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == '__main__':
    motor_gl()