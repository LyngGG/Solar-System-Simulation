from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import numpy as np
from PIL import Image
import math
import sys
import os



"""
> Las distancias de los planetas respecto al sol son las siguientes en UA
    Mercurio: 0.39      Venus: 0.72     Tierra: 1.00    Marte: 1.52
    Jupiter: 5.20       Saturno: 9.58   Urano: 19.20    Neptuno: 30.05
    
    Luego tomaremos distancias proporcionales a estas, pero escaladas para que se vean bien en la ventana
        Le llamaremos por ejemplo DIST
    
> La inclinacion del eje de rotacion (en grados) es:
    Mercurio: 0.034    Venus: 177.3   Tierra: 23.44   Marte: 25.2
    Jupiter: 3.1       Saturno: 26.7   Urano: 97.8    Neptuno: 28.3

> La inclinacion de la orbita (en grados) es:
    Mercurio: 7.0      Venus: 3.4      Tierra: 0.0     Marte: 1.85
    Jupiter: 1.3       Saturno: 2.5     Urano: 0.8     Neptuno: 1.8
       
> Las velocidades de orbita (en años) son:
    Mercurio: 0.24     Venus: 0.62     Tierra: 1.00    Marte: 1.88
    Jupiter: 11.86     Saturno: 29.46   Urano: 84.01    Neptuno: 164.8 
    
> Las velocidades de rotacion sobre su eje respecto a la Tierra: 
    Mercurio: 1407.6/23.93     Venus: -5832.5/23.93     Tierra: 1.00    Marte: 24.62/23.93
    Jupiter: 9.93/23.93       Saturno: 10.7/23.93      Urano: -17.24/23.93    Neptuno: 16.11/23.93

> El radio de los planetas en comparacion al radio de la Tierra es:
    Mercurio: 0.38     Venus: 0.95     Tierra: 1.00    Marte: 0.53
    Jupiter: 11.21     Saturno: 9.45    Urano: 4.01    Neptuno: 3.88
    Y el radio del Sol es 109 veces la Tierra pero no vamos a tener ese en cuenta, que se nos va :(

> Venus y Urano rotan sobre su eje en el sentido contrario a la Tierra -> velocidad de rotacion negativa

==============================================================================================================
DISCLAIMER: Los datos de velocidades de rotacion y orbita son aproximados y escalados para que se vean bien 
            en la animacion. No representan las velocidades reales del sistema solar, sino que han sido 
            ajustados para crear una simulacion visualmente atractiva y educativa. Las distancias y tamaños 
            tambien estan escalados para caber en la ventana de visualizacion.
==============================================================================================================

Datos obtenidos de: 
    https://www.astromia.com/glosario/unidadastronomica.htm
    https://astro-logy.es/sistema-solar/que-velocidad-giran-los-planetas/
    https://astro-logy.es/sistema-solar/cuales-son-los-planetas-que-giran-en-sentido-contrario-a-la-tierra/
"""

"""
====================================
         FUNCIONALIDADES
====================================

> sistema solar con 8 planetas (Mercurio, Venus, Tierra, Marte, Jupiter, Saturno, Urano, Neptuno)
> Sol como fuente de luz con rotacion sobre su eje y mini-orbita alrededor del baricentro
> Luna orbitando la Tierra con rotacion sincrona (siempre muestra la misma cara)
> Anillos de Saturno con textura
> Fondo de estrellas (esfera invertida con textura de Via Lactea)
> Halo brillante alrededor del Sol
> Atmosfera y nubes para la Tierra

> Orbitas elipticas con excentricidades reales de cada planeta
> Inclinacion del eje de rotacion de cada planeta
> Inclinacion orbital de cada planeta
> Velocidades de orbita proporcionales a las reales
> Rotacion de cada planeta sobre su eje (Venus y Urano rotan en sentido contrario)

> [P] - Pausar/reanudar la simulacion
> [R] - Reiniciar la simulacion (posiciones y camara)
> [+/-] - Acelerar/desacelerar la animacion
> [W/S] - Mover camara adelante/atras
> [A/D] - Mover camara izquierda/derecha
> [C] - Centrar camara en el Sol
> [Q/ESC] - Salir

> Click izquierdo + arrastrar - Paneo (mover camara y punto de enfoque)
> Click derecho + arrastrar - Rotar camara alrededor del punto de enfoque
> Rueda del raton - Zoom (acercar/alejar)
"""
# Distancia base para escalar las orbitas de los planetas
DIST = 12.0

# Angulo de rotacion global para la animacion
angle = 0.0
time_step = 0.6

# Multiplicador global de velocidad de órbita
ORBIT_SPEED_MULTIPLIER = 1.2

# Tamaño de la ventana 
win_w, win_h = 1024, 640  #cambio de nombre de xw, yw a win_w, win_h (mas intuitivo)

# Movimiento de la camara controlado por el mouse
mouse_left_down = False
mouse_right_down = False
last_x, last_y = 0, 0
cam_angle_x = 20.0
cam_angle_y = -30.0
cam_distance = 20.0

# Posición de la cámara en coordenadas cartesianas
cam_pos_x = 0.0
cam_pos_y = 15.0
cam_pos_z = 30.0

# Punto de enfoque de la cámara
cam_target_x = 0.0
cam_target_y = 0.0
cam_target_z = 0.0


texture={}

# Diccionario con los datos de los planetas:
# nombre, distancia al sol, radio, textura, velocidad de orbita, velocidad de rotacion sobre su eje, inclinacion del eje, inclinacion de la orbita



PLANETS = [
    # name,      distancia (escalada),          radio (escalado), textura,                vel_orbital,  vel_rotacion,  inclin_eje, inclin_orbita
    ("Mercury",  DIST * math.sqrt(0.39),        0.20,             "2k_mercury.jpg",       0.40,         0.02,          0.034,      7.0),
    ("Venus",    DIST * math.sqrt(0.72),        0.30,             "2k_venus_surface.jpg", 0.35,        -0.01,          177.3,      3.4),
    ("Earth",    DIST * math.sqrt(1.00),        0.32,             "2k_earth.jpg",         0.30,         0.10,          23.44,      0.0),
    ("Mars",     DIST * math.sqrt(1.52),        0.25,             "2k_mars.jpg",          0.24,         0.09,          25.2,       1.85),
    ("Jupiter",  DIST * math.sqrt(5.20),        0.60,             "2k_jupiter.jpg",       0.15,         0.20,          3.1,        1.3),
    ("Saturn",   DIST * math.sqrt(9.58),        0.55,             "2k_saturn.jpg",        0.12,         0.18,          26.7,       2.5),
    ("Uranus",   DIST * math.sqrt(19.20),       0.45,             "2k_uranus.jpg",        0.08,        -0.12,          97.8,       0.8),
    ("Neptune",  DIST * math.sqrt(30.05),       0.43,             "2k_neptune.jpg",       0.06,         0.11,          28.3,       1.8),
]



def load_texture(filename, flip=True, force_linear=False):
    if filename in texture:
        return texture[filename]
    
    img = Image.open(filename)
    if flip:
        img = img.transpose(Image.FLIP_TOP_BOTTOM)
    img_data = img.convert("RGBA").tobytes()
    width, height = img.size
    
    surface = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, surface)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
    
    # filtering
    if force_linear:
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    else:
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        
    glGenerateMipmap(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, surface)
    return surface

def init_textures():
    global texture
    names = ["2k_mercury.jpg", "2k_earth.jpg", "2k_earth_clouds.jpg", "2k_stars_milky_way.jpg", "2k_sun.jpg", "2k_moon.jpg", "2k_mars.jpg", "2k_jupiter.jpg", "2k_saturn.jpg", "2k_saturn_ring_alpha.png", "2k_venus_surface.jpg", "2k_venus_atmosphere.jpg", "2k_uranus.jpg", "2k_neptune.jpg"]
    for name in names:
        if os.path.exists(name):
            texture[name] = load_texture(name)
        else:
            print(f"Warning: Texture file '{name}' not found. Skipping.")
            
            
def init_lightning():
    # Configuracion de luz
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    # el Sol sera la fuente de luz
    ambient = [0.4, 0.4, 0.4, 1.0]   
    diffuse = [1.5, 1.5, 1.4, 1.0]   
    specular = [1.0, 1.0, 0.9, 1.0]
    glLightfv(GL_LIGHT0, GL_POSITION, [0.0, 0.0, 0.0, 1.0]) 
    glLightfv(GL_LIGHT0, GL_AMBIENT, ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, specular)
    
    # Reducir atenuación para que la luz llegue más lejos
    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, 1.0)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, 0.0001)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, 0.000001)

    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.6, 0.6, 0.6, 1.0])
    glMaterialf(GL_FRONT, GL_SHININESS, 32.0)
    
    # Luz ambiente global adicional
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
    
    glEnable(GL_COLOR_MATERIAL)
    
    
def init_gl():
    glClearColor(0.0, 0.0, 0.02, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_NORMALIZE)
    glShadeModel(GL_SMOOTH)
    glEnable(GL_COLOR_MATERIAL)
    
    init_textures()
    init_lightning()
    
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    glDisable(GL_CULL_FACE)
    
    
def create_sphere(radius, surface_id=0, slices=48, stacks=48, invert=False):
    sphere = gluNewQuadric()
    gluQuadricNormals(sphere, GLU_SMOOTH)
    
    if surface_id:
        glEnable(GL_TEXTURE_2D)
        gluQuadricTexture(sphere, GL_TRUE)
        glBindTexture(GL_TEXTURE_2D, surface_id)
    else :
        gluQuadricTexture(sphere, GL_FALSE)
    if invert:
        gluQuadricOrientation(sphere, GLU_INSIDE)
    gluSphere(sphere, radius, slices, stacks)
    
    if surface_id:
        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)
    gluDeleteQuadric(sphere)

def create_orbit(distance, tilt=0.0, color=(0.25, 0.25, 0.25), eccentricity=0.0):
    glPushMatrix()
    glRotatef(tilt, 0, 0, 1)
    glColor3f(*color)
    
    # Semi-eje mayor = distance, semi-eje menor = a * sqrt(1 - e^2)
    a = distance  
    b = a * math.sqrt(1 - eccentricity**2)
    c = a * eccentricity 
    
    glBegin(GL_LINE_LOOP)
    for i in range(120):
        theta = 2 * math.pi * i / 120.0
        x = math.cos(theta) * a - c
        z = math.sin(theta) * b
        glVertex3f(x, 0.0, z)
    glEnd()
    glPopMatrix()

def get_ellipse_position(a, eccentricity, angle_deg):
    theta = math.radians(angle_deg)
    b = a * math.sqrt(1 - eccentricity**2)
    c = a * eccentricity
    x = math.cos(theta) * a - c
    z = math.sin(theta) * b
    return x, 0, z
    
def saturn_rings(inner, outer, surface_id=0, segments=360, thickness=0.004): 
    top_y= thickness * 0.5
    bottom_y= -thickness * 0.5
    
    if surface_id:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, surface_id)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        
        glTexEnvf(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)
        glColor4f(1.0, 1.0, 1.0, 0.8)
        
    glNormal3f(0.0, 1.0, 0.0)
    
    glDepthMask(GL_FALSE)
    glBegin(GL_TRIANGLE_STRIP)
    for i in range(segments + 1):
        angle = 2.0 * math.pi * i / segments
        cos_angle = math.cos(angle); sin_angle = math.sin(angle)
        x_outer = cos_angle * outer; z_outer = sin_angle * outer
        x_inner = cos_angle * inner; z_inner = sin_angle * inner
        t = i/segments
        
        if surface_id:  
            glTexCoord2f(1.0, t)
        glVertex3f(x_outer, top_y, z_outer)
        if surface_id:
            glTexCoord2f(0.0, t)
        glVertex3f(x_inner, top_y, z_inner)
    glEnd()
    
    
    glNormal3f(0.0, -1.0, 0.0)
    glBegin(GL_TRIANGLE_STRIP)
    for i in range(segments + 1):
        angle = 2.0 * math.pi * i / segments
        cos_angle = math.cos(angle); sin_angle = math.sin(angle)
        x_outer = cos_angle * outer; z_outer = sin_angle * outer
        x_inner = cos_angle * inner; z_inner = sin_angle * inner
        t = i/segments
        
        if surface_id:  
            glTexCoord2f(1.0, t)
        glVertex3f(x_outer, bottom_y, z_outer)
        if surface_id:
            glTexCoord2f(0.0, t)
        glVertex3f(x_inner, bottom_y, z_inner)
    glEnd()
    
    # dibujar la cara interna de los anillos
    glBegin(GL_TRIANGLE_STRIP)
    for i in range(segments + 1):
        angle = 2.0 * math.pi * i / segments
        cos_angle = math.cos(angle); sin_angle = math.sin(angle)
        x_inner = cos_angle * inner; z_inner = sin_angle * inner
        
        nx= -cos_angle; nz= -sin_angle
        glNormal3f(nx, 0.0, nz)
        glVertex3f(x_inner, top_y, z_inner)
        glVertex3f(x_inner, bottom_y, z_inner)
    glEnd()
    
    # Dibujar la cara externa de los anillos
    glBegin(GL_TRIANGLE_STRIP)
    for i in range(segments + 1):
        angle = 2.0 * math.pi * i / segments
        cos_angle = math.cos(angle); sin_angle = math.sin(angle)
        x_outer = cos_angle * outer; z_outer = sin_angle * outer
        
        nx= cos_angle; nz= sin_angle
        glNormal3f(nx, 0.0, nz)
        glVertex3f(x_outer, top_y, z_outer)
        glVertex3f(x_outer, bottom_y, z_outer)
    glEnd()
    
    glDepthMask(GL_TRUE)
    if surface_id:
        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)
        

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    """Dibuja texto en coordenadas de pantalla (2D)"""
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, win_w, 0, win_h)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    
    glRasterPos2f(x, y)
    for char in text:
        glutBitmapCharacter(font, ord(char))
    
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def display():
    global angle
    
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    gluLookAt(cam_pos_x, cam_pos_y, cam_pos_z, cam_target_x, cam_target_y, cam_target_z, 0, 1, 0)
    
    # ===== FONDO DE ESTRELLAS =====
    glPushMatrix()
    glDisable(GL_LIGHTING)
    glColor3f(1.0, 1.0, 1.0)
    
    # Centrar el fondo en la cámara para que siempre este alrededor
    glTranslatef(cam_pos_x, cam_pos_y, cam_pos_z)
    glRotatef(90, 1, 0, 0) 
    create_sphere(1500, texture.get("2k_stars_milky_way.jpg", 0), slices=64, stacks=64, invert=True)
    glEnable(GL_LIGHTING)
    glPopMatrix()
    
    # Mini-orbita del Sol alrededor del baricentro del sistema solar
    sun_orbit_radius = 0.5
    sun_orbit_speed = 0.08 * ORBIT_SPEED_MULTIPLIER
    sun_x = math.cos(math.radians(angle * sun_orbit_speed)) * sun_orbit_radius
    sun_z = math.sin(math.radians(angle * sun_orbit_speed)) * sun_orbit_radius
    
    # Dibujar la mini-orbita del Sol
    glColor3f(0.5, 0.4, 0.2)
    glBegin(GL_LINE_LOOP)
    for i in range(60):
        theta = 2 * math.pi * i / 60.0
        ox = math.cos(theta) * sun_orbit_radius
        oz = math.sin(theta) * sun_orbit_radius
        glVertex3f(ox, 0.0, oz)
    glEnd()
    
    glLightfv(GL_LIGHT0, GL_POSITION, [sun_x, 0.0, sun_z, 1.0])
    
    # Dibujar el sol
    glPushMatrix()
    glTranslatef(sun_x, 0, sun_z)
    glDisable(GL_LIGHTING)
    
    # Rotacion del Sol sobre su eje 
    glRotatef(7.25, 0, 0, 1)
    
    # Dibujar el eje de rotacion del Sol
    sun_axis_length = 3.5
    glColor3f(1.0, 0.5, 0.0)  # Naranja para el eje del Sol
    glLineWidth(2.0)
    glBegin(GL_LINES)
    glVertex3f(0, -sun_axis_length, 0)
    glVertex3f(0, sun_axis_length, 0)
    glEnd()
    glLineWidth(1.0)
    
    sun_rotation_speed = 0.04  # Velocidad de rotacion del Sol sobre su eje
    glRotatef(angle * sun_rotation_speed * 10, 0, 1, 0)
    
    # Color brillante amarillo-naranja para el Sol
    glColor3f(1.0, 0.95, 0.8)
    glRotatef(90, 1, 0, 0)  
    create_sphere(1.5, texture.get("2k_sun.jpg", 0))
    
    # Halo brillante alrededor del Sol (efecto de resplandor)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE) 
    glColor4f(1.0, 0.9, 0.5, 0.3)
    glutSolidSphere(1.8, 32, 32) 
    glColor4f(1.0, 0.8, 0.3, 0.15)
    glutSolidSphere(2.2, 32, 32) 
    glColor4f(1.0, 0.7, 0.2, 0.08)
    glutSolidSphere(2.8, 32, 32) 
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA) 
    
    glEnable(GL_LIGHTING) # Restaurar iluminacion para los planetas
    glPopMatrix()
    
    for name, distance, radius, tex, orbit_speed, spin_speed, tilt, inclination in PLANETS:
        # Excentricidades reales de los planetas
        eccentricities = {
            "Mercury": 0.2056,  
            "Venus": 0.0067,
            "Earth": 0.0167,
            "Mars": 0.0934,
            "Jupiter": 0.0489,
            "Saturn": 0.0565,
            "Uranus": 0.0457,
            "Neptune": 0.0113
        }
        eccentricity = eccentricities.get(name, 0.0)
        
        create_orbit(distance, inclination, eccentricity=eccentricity)
        glPushMatrix()
        glRotatef(inclination, 0, 0, 1) # Inclinar la orbita
        
        orbit_angle = angle * orbit_speed * ORBIT_SPEED_MULTIPLIER
        
        ex, ey, ez = get_ellipse_position(distance, eccentricity, orbit_angle)
        glTranslatef(ex, ey, ez)
        
        min_dist = DIST * 0.39  # Mercurio
        brightness = min(1.5, (min_dist / distance) ** 0.5)  
        brightness = max(0.4, brightness) 
        
        # Aplicar brillo al material del planeta
        glMaterialfv(GL_FRONT, GL_DIFFUSE, [brightness, brightness, brightness, 1.0])
        glMaterialfv(GL_FRONT, GL_AMBIENT, [brightness * 0.3, brightness * 0.3, brightness * 0.3, 1.0])
        glColor3f(brightness, brightness, brightness)
        
        # Aplicar inclinación del eje del planeta y rotación sobre su eje
        glRotatef(tilt, 0, 0, 1) # Inclinar el eje del planeta (23.4° para la Tierra)
        
        # Dibujar el eje de rotación del planeta
        axis_length = radius * 2.5
        glDisable(GL_LIGHTING)
        glColor3f(1.0, 1.0, 0.0)  # Amarillo para el eje
        glLineWidth(2.0)
        glBegin(GL_LINES)
        glVertex3f(0, -axis_length, 0)
        glVertex3f(0, axis_length, 0)
        glEnd()
        glLineWidth(1.0)
        glColor3f(brightness, brightness, brightness)
        glEnable(GL_LIGHTING)
        
        glRotatef(angle * spin_speed * 10, 0, 1, 0)
        
        glRotatef(90, 1, 0, 0)  
        create_sphere(radius, texture.get(tex, 0))

        glMaterialfv(GL_FRONT, GL_DIFFUSE, [1.0, 1.0, 1.0, 1.0])
        glMaterialfv(GL_FRONT, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
        glColor3f(1.0, 1.0, 1.0)
        
        
        if name == "Earth":
            # añadir la textura de la tierra con transparencia para la atmosfera
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, texture.get("2k_earth_clouds.jpg"))
            glColor4f(1.0, 1.0, 1.0, 0.05) 
            quad = gluNewQuadric()
            gluQuadricNormals(quad, GLU_SMOOTH)
            gluSphere(quad, radius*1.02, 48, 48)
            gluDeleteQuadric(quad)
            glBindTexture(GL_TEXTURE_2D, 0)
            glDisable(GL_TEXTURE_2D)
            glDisable(GL_LIGHTING)
            glColor4f(0.5, 0.7, 1.0, 0.3)
            glutSolidSphere(radius*1.05, 48, 48)
            glEnable(GL_LIGHTING)
            
            # ===== LA LUNA =====
            moon_distance = radius * 4.0  
            moon_radius = radius * 0.27  
            moon_orbit_speed = 13.37      
            moon_angle = angle * moon_orbit_speed * ORBIT_SPEED_MULTIPLIER
            
            # Compensar la rotacion del planeta para que la orbita de la Luna quede horizontal
            glRotatef(-90, 1, 0, 0)
            
            # Dibujar orbita de la Luna
            glColor3f(0.4, 0.4, 0.4)
            glBegin(GL_LINE_LOOP)
            for i in range(60):
                theta = 2 * math.pi * i / 60.0
                mx = math.cos(theta) * moon_distance
                mz = math.sin(theta) * moon_distance
                glVertex3f(mx, 0.0, mz)
            glEnd()
            
            # Posicionar y dibujar la Luna
            glPushMatrix()
            glRotatef(moon_angle, 0, 1, 0)  # rbita alrededor de la Tierra
            glTranslatef(moon_distance, 0, 0)
            glRotatef(90, 1, 0, 0)
            create_sphere(moon_radius, texture.get("2k_moon.jpg", 0))
            glPopMatrix()
            
            
        if name == "Saturn":
            glPushMatrix()
            glRotatef(-90, 1, 0, 0)
            inner = radius * 1.3
            outer = radius * 3.2
            
            saturn_rings(inner, outer, texture.get("2k_saturn_ring_alpha.png"))
            glPopMatrix()
            
        glPopMatrix()
        
    angle += time_step
    
    # Mostrar indicador de pausa
    if time_step == 0:
        glColor3f(1.0, 0.3, 0.3)  # Rojo
        draw_text(win_w // 2 - 50, win_h - 30, "PAUSADO")
    
    # Mostrar instrucciones
    glColor3f(0.7, 0.7, 0.7)  # Gris claro
    draw_text(10, win_h - 25, "[P] Pausar  [R] Reiniciar  [+/-] Velocidad  [Rueda] Zoom")
    draw_text(10, win_h - 45, "[WASD] Mover [C] Centrar")
    draw_text(10, win_h - 65, "[Click izquierdo] Paneo  [Click derecho] Rotar cámara")
    
    glutSwapBuffers()
        
def reshape(width, height):
    global win_w, win_h
    win_w, win_h = width, height
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45.0, float(width)/float(height), 0.1, 3000.0)
    glMatrixMode(GL_MODELVIEW)
   
def mouse(button, state, x, y):
    global mouse_left_down, mouse_right_down, last_x, last_y, cam_pos_y
    if button == GLUT_LEFT_BUTTON:
        mouse_left_down = (state == GLUT_DOWN)
        last_x, last_y = x, y
    elif button == GLUT_RIGHT_BUTTON:
        mouse_right_down = (state == GLUT_DOWN)
        last_x, last_y = x, y
    elif button == 3: 
        zoom(-1)
    elif button == 4:
        zoom(1)

def zoom(value):
    global cam_pos_y, cam_pos_z, cam_pos_x
    # Acercar/alejar moviendo la cámara hacia/desde el target
    dx = cam_target_x - cam_pos_x
    dy = cam_target_y - cam_pos_y
    dz = cam_target_z - cam_pos_z
    dist = math.sqrt(dx*dx + dy*dy + dz*dz)
    if dist > 0:
        factor = value * (1 + dist * 0.02)
        cam_pos_x -= (dx / dist) * factor
        cam_pos_y -= (dy / dist) * factor
        cam_pos_z -= (dz / dist) * factor

def motion(x, y):
    global last_x, last_y, cam_pos_x, cam_pos_y, cam_pos_z, cam_target_x, cam_target_y, cam_target_z
    dx = x - last_x
    dy = y - last_y
    
    if mouse_left_down:
        # Clic izquierdo: Paneo cartesiano (mover cámara y target juntos en XZ)
        move_speed = 0.05

        cam_dir_x = cam_target_x - cam_pos_x
        cam_dir_z = cam_target_z - cam_pos_z
        length = math.sqrt(cam_dir_x**2 + cam_dir_z**2)
        if length > 0:
            cam_dir_x /= length
            cam_dir_z /= length
        # Perpendicular (derecha)
        right_x = -cam_dir_z
        right_z = cam_dir_x
        # Mover en X (izquierda/derecha)
        cam_pos_x -= dx * right_x * move_speed
        cam_pos_z -= dx * right_z * move_speed
        cam_target_x -= dx * right_x * move_speed
        cam_target_z -= dx * right_z * move_speed
        # Mover en Y (arriba/abajo)
        cam_pos_y += dy * move_speed
        cam_target_y += dy * move_speed
        
    elif mouse_right_down:
        # Clic derecho: Rotar camara alrededor del target
        rel_x = cam_pos_x - cam_target_x
        rel_y = cam_pos_y - cam_target_y
        rel_z = cam_pos_z - cam_target_z
        dist = math.sqrt(rel_x**2 + rel_y**2 + rel_z**2)
        
        # Rotacin horizontal
        angle_h = math.atan2(rel_z, rel_x) + dx * 0.005
        # Rotacion vertical
        angle_v = math.asin(max(-0.99, min(0.99, rel_y / dist))) - dy * 0.005
        angle_v = max(-math.pi/2 + 0.1, min(math.pi/2 - 0.1, angle_v))
        
        horiz_dist = dist * math.cos(angle_v)
        cam_pos_x = cam_target_x + horiz_dist * math.cos(angle_h)
        cam_pos_z = cam_target_z + horiz_dist * math.sin(angle_h)
        cam_pos_y = cam_target_y + dist * math.sin(angle_v)
    
    last_x, last_y = x, y
            
def keyboard(key, x, y):
    global time_step, ORBIT_SPEED_MULTIPLIER, cam_target_x, cam_target_y, cam_target_z
    global cam_pos_x, cam_pos_y, cam_pos_z, angle
    k = key.decode("utf-8")
    if k == 'q' or ord(key) == 27:  # 'q' o ESC para salir
        sys.exit(0)
    elif k == 'p':  # 'p' para pausar/reanudar
        time_step = 0 if time_step != 0 else 0.6
    elif k == '+':  # '+' para acelerar animación
        time_step = min(time_step + 0.1, 5.0)
    elif k == '-':  # '-' para desacelerar animación
        time_step = max(time_step - 0.1, 0.0)
    # Controles para mover la cámara en modo cartesiano
    elif k == 'w':  # Mover cámara hacia adelante (eje Z-)
        cam_pos_z -= 3.0
        cam_target_z -= 3.0
    elif k == 's':  # Mover cámara hacia atrás (eje Z+)
        cam_pos_z += 3.0
        cam_target_z += 3.0
    elif k == 'a':  # Mover cámara a la izquierda (eje X-)
        cam_pos_x -= 3.0
        cam_target_x -= 3.0
    elif k == 'd':  # Mover cámara a la derecha (eje X+)
        cam_pos_x += 3.0
        cam_target_x += 3.0
    elif k == 'c':  # Centrar la cámara en el origen (Sol)
        cam_target_x, cam_target_y, cam_target_z = 0.0, 0.0, 0.0
        cam_pos_x, cam_pos_y, cam_pos_z = 0.0, 15.0, 30.0
    elif k == 'r':  # Reiniciar simulación
        angle = 0.0
        time_step = 0.6
        cam_target_x, cam_target_y, cam_target_z = 0.0, 0.0, 0.0
        cam_pos_x, cam_pos_y, cam_pos_z = 0.0, 15.0, 30.0
            
def main():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(win_w, win_h)
    glutCreateWindow(b"Solar System")
    
    init_gl()
    init_lightning()
    
    glutDisplayFunc(display)
    glutIdleFunc(display)
    glutReshapeFunc(reshape)
    glutMouseFunc(mouse)
    glutMotionFunc(motion)
    glutKeyboardFunc(keyboard)
    
    glutMainLoop()
            
if __name__ == "__main__":
    main()