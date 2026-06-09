"""
Diagrama Esquematico Formal de Eslabones - Exoesqueleto de Dedo
================================================================
Genera un diagrama de diseno tipo TESIS con:
  - Fondo blanco, eslabones como lineas gruesas negras
  - Sub-mecanismos coloreados: A (5B#1), B (4B#1), C (5B#2), D (4B#2)
  - Articulaciones fijas con simbolo triangulo + hatching
  - Angulos iniciales con arcos
  - Todos los eslabones etiquetados L1-L10
  - Distancias de bancada, falanges, parametros de soporte
  - Leva (CAM) en articulacion IFD

Estilo: Diagrama topologico plano (desplegado), NO posicion espacial.
Salida: diagrams/diagrama_eslabones_formal.png
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import (Arc, FancyArrowPatch, Polygon, Circle,
                                FancyBboxPatch, PathPatch)
from matplotlib.path import Path
from matplotlib.lines import Line2D
import matplotlib.patheffects as pe

# ============================================================================
# PARAMETROS OPTIMIZADOS (mm)
# ============================================================================
B1 = 50.83       # Bancada1
B2 = 62.94       # Bancada2 = d
L1 = 46.64
L2 = 67.40
L3 = 108.86
L4 = 84.22
L5 = 53.41
L6 = 109.19
L7 = 69.78
L8 = 66.59
L9 = 54.49       # L9 = c2 (referencia al Link10 en el modelo)
L10 = 54.49
hsp = 56.79
dsp = 11.42
Fp = 49.0
Fm = 26.0
Fd = 24.0
gear_ratio = 2.93
theta_aux_fm_deg = 75.57
c0_deg = 29.26
c1_coeff = 0.0203
c2_coeff = -0.00122

# ============================================================================
# COLORES DE SUB-MECANISMOS
# ============================================================================
COLOR_A = '#D32F2F'    # Rojo - Mecanismo A (5B#1)
COLOR_B = '#E65100'    # Naranja - Mecanismo B (4B#1)
COLOR_C = '#F9A825'    # Amarillo/Dorado - Mecanismo C (5B#2)
COLOR_D = '#2E7D32'    # Verde oscuro - Mecanismo D (4B#2)
COLOR_PHAL = '#424242' # Gris oscuro - Falanges
COLOR_CAM = '#6A1B9A'  # Purpura - Leva
ALPHA_OVERLAY = 0.12   # Transparencia overlay de color

# ============================================================================
# GEOMETRIA DEL DIAGRAMA ESQUEMATICO (posiciones desplegadas para claridad)
# ============================================================================
# El diagrama muestra la topologia desplegada en un plano, NO la posicion real.
# Se usa una disposicion que permite ver claramente cada eslabon y conexion.

# Escala de dibujo
S = 1.0  # Factor de escala

# --- Puntos fijos (bancada/tierra) ---
# O1: Pivote fijo del motor/engranaje (origen del 5B#1)
O1 = np.array([0.0, 0.0])

# O2: Segundo pivote fijo de bancada (separado por B1)
O2 = np.array([B1, 0.0])

# --- Angulos iniciales esquematicos (para visualizacion clara) ---
theta1_init = 55.0   # Angulo inicial de L1 respecto horizontal
theta4_init = 30.0   # Angulo inicial de L4 respecto horizontal

# --- Nodos del Mecanismo A (5B#1): L1, L2, L3, L4 ---
# Link1 sale de O1 (motor)
A_end = O1 + L1 * np.array([np.cos(np.deg2rad(theta1_init)),
                             np.sin(np.deg2rad(theta1_init))])

# Link4 sale de O1 (engranaje, mismo pivote)
D_end = O1 + L4 * np.array([np.cos(np.deg2rad(theta4_init)),
                             np.sin(np.deg2rad(theta4_init))])

# Punto P (interseccion de L2 y L3, salida del 5B#1)
# Para el diagrama, colocamos P en una posicion que muestre bien la topologia
# P esta conectado a A_end por L2 y a O2 por L3
# Usamos una posicion esquematica clara
theta_P = 62.0  # Angulo de P respecto O2
P = O2 + L3 * 0.85 * np.array([np.cos(np.deg2rad(theta_P)),
                                 np.sin(np.deg2rad(theta_P))])

# --- Soporte Proximal: hsp, dsp ---
# El soporte va sobre la falange proximal
# SP1: punto de soporte sobre Fp (a distancia dsp del inicio)
# SP2: punto de soporte sobre Fp (altura hsp)

# --- Punto de conexion sobre Falange Proximal ---
# La falange proximal se extiende desde la articulacion MCF
# En este diagrama desplegado, la colocamos horizontalmente a la derecha

# MCF (articulacion metacarpofalangica) - donde se conecta la falange al soporte
MCF = np.array([B1 + 30, -25])

# Falange Proximal (Fp) - se extiende hacia la derecha
Fp_angle = -5.0  # Ligeramente inclinada
IFP = MCF + Fp * np.array([np.cos(np.deg2rad(Fp_angle)),
                            np.sin(np.deg2rad(Fp_angle))])

# --- Mecanismo B (4B#1): L5 conecta mecanismo al soporte sobre Fp ---
# Punto de soporte S (sobre la falange proximal, a distancia dsp)
S_prox = MCF + dsp * np.array([np.cos(np.deg2rad(Fp_angle)),
                                np.sin(np.deg2rad(Fp_angle))])
# Punto dorsal del soporte (altura hsp)
S_dorsal = S_prox + hsp * np.array([-np.sin(np.deg2rad(Fp_angle)),
                                     np.cos(np.deg2rad(Fp_angle))])

# L5 conecta D_end con S_dorsal (el poste del soporte)
# En el diagrama esquematico, mostramos esta conexion

# --- Articulacion IFP (PIP) - conexion con 5B#2 y 4B#2 ---
# Falange Medial (Fm) - se extiende desde IFP
Fm_angle = 15.0  # Angulo relativo
IFD = IFP + Fm * np.array([np.cos(np.deg2rad(Fm_angle)),
                            np.sin(np.deg2rad(Fm_angle))])

# --- Mecanismo C (5B#2): L6, L7 ---
# Conecta el punto P del 5B#1 con la articulacion IFP/IFD
# Q: punto intermedio del 5B#2
Q = np.array([(P[0] + IFP[0]) / 2 + 15,
              (P[1] + IFP[1]) / 2 + 20])

# --- Mecanismo D (4B#2): L8, L10 ---
# Conecta sobre la falange proximal/medial
R = IFP + np.array([10, 25])  # Punto del 4B#2

# --- Falange Distal ---
Fd_angle = 30.0
TIP = IFD + Fd * np.array([np.cos(np.deg2rad(Fd_angle)),
                            np.sin(np.deg2rad(Fd_angle))])

# ============================================================================
# REDISENAR LA GEOMETRIA PARA CLARIDAD TOPOLOGICA MAXIMA
# ============================================================================
# Rehacer con un layout mas limpio tipo diagrama de mecanismos de Shigley/Norton

# Layout principal: todo desplegado de izquierda a derecha
# La bancada (tierra) esta en la parte inferior-izquierda
# El mecanismo se extiende hacia arriba y la derecha
# Las falanges van en la parte inferior como una cadena

# Nuevas posiciones optimizadas para el diagrama
O1 = np.array([0.0, 0.0])          # Pivote fijo 1 (motor)
O2 = np.array([B1, 0.0])           # Pivote fijo 2

# L1 sale de O1 hacia arriba-derecha
th1 = np.deg2rad(60)
J_A = O1 + L1 * np.array([np.cos(th1), np.sin(th1)])

# L4 sale de O1 con angulo diferente (engranaje)
th4 = np.deg2rad(25)
J_D = O1 + L4 * np.array([np.cos(th4), np.sin(th4)])

# P: nodo de conexion del 5B#1 (extremo de L2 desde J_A, extremo de L3 desde O2)
# Posicion esquematica que muestra la topologia
th_p = np.deg2rad(55)
P = O2 + L3 * 0.75 * np.array([np.cos(th_p), np.sin(th_p)])

# Soporte proximal: punto fijo sobre la falange
# La falange proximal va horizontal, debajo del mecanismo
MCF = np.array([20, -50])
fp_dir = np.array([1.0, 0.0])  # Horizontal
IFP = MCF + Fp * fp_dir

# Soporte sobre Fp
S_base = MCF + dsp * fp_dir   # Punto base del poste en la falange
S_top = S_base + np.array([0, hsp])  # Tope del poste (altura hsp)

# Falange medial desde IFP
fm_dir = np.array([np.cos(np.deg2rad(20)), np.sin(np.deg2rad(20))])
IFD = IFP + Fm * fm_dir

# Falange distal desde IFD
fd_dir = np.array([np.cos(np.deg2rad(35)), np.sin(np.deg2rad(35))])
TIP = IFD + Fd * fd_dir

# Puntos del 5B#2
# Link6 va de P hacia un nodo Q intermedio, Link7 va de Q a la zona IFP
Q = np.array([(P[0] + IFP[0])/2 + 5, (P[1] + IFP[1])/2 + 15])

# Punto del 4B#2
# L8 y L10 conectan entre la zona de IFP y la falange medial (controlan Fm)
R = IFP + np.array([5, 20])

# ============================================================================
# AHORA: LAYOUT FINAL OPTIMIZADO
# ============================================================================
# Filosofia: Diagrama tipo "flat linkage" de tesis.
# - La bancada (tierra) se muestra como una linea horizontal con triangulos
# - Los eslabones se dibujan desplegados mostrando la cadena cinematica
# - Las falanges se muestran como una cadena separada debajo
# - Las conexiones entre mecanismo y falanges se muestran claramente

fig, ax = plt.subplots(figsize=(18, 13))
ax.set_aspect('equal')
ax.set_facecolor('white')

# ============================================================================
# LAYOUT DEFINITIVO - Tipo diagrama de mecanismos plano
# ============================================================================
# Posiciones recalculadas para maxima claridad

# Tierra/bancada
G1 = np.array([0.0, 0.0])       # Pivote fijo 1 (entrada motor)
G2 = np.array([B1, 0.0])        # Pivote fijo 2 (r3 en el modelo)

# Angulos iniciales (esquematicos, para visualizacion)
th1_i = 65.0   # theta_1 inicial
th4_i = 30.0   # theta_4 inicial (via engranaje)

# --- MECANISMO A (5B#1): G1->L1->A, G2->L3->P, A->L2->P, G1->L4->D ---
# Nodo A (extremo de L1)
A = G1 + L1 * np.array([np.cos(np.deg2rad(th1_i)), np.sin(np.deg2rad(th1_i))])

# Nodo D (extremo de L4, acoplado por engranaje)
D = G1 + L4 * np.array([np.cos(np.deg2rad(th4_i)), np.sin(np.deg2rad(th4_i))])

# Nodo P (interseccion: L2 desde A, L3 desde G2)
# Posicion esquematica elegida para que se vea bien
th_p_from_g2 = 52.0
P = G2 + L3 * 0.68 * np.array([np.cos(np.deg2rad(th_p_from_g2)),
                                 np.sin(np.deg2rad(th_p_from_g2))])

# --- FALANGES (cadena inferior) ---
# Posicionamos las falanges en la parte inferior del diagrama
F_start = np.array([30.0, -65.0])   # Inicio falange proximal
fp_dir = np.array([1.0, -0.05])
fp_dir = fp_dir / np.linalg.norm(fp_dir)
F_IFP = F_start + Fp * fp_dir       # Articulacion IFP (PIP)

fm_dir = np.array([1.0, 0.1])
fm_dir = fm_dir / np.linalg.norm(fm_dir)
F_IFD = F_IFP + Fm * fm_dir         # Articulacion IFD (DIP)

fd_dir = np.array([1.0, 0.2])
fd_dir = fd_dir / np.linalg.norm(fd_dir)
F_TIP = F_IFD + Fd * fd_dir         # Punta del dedo

# --- SOPORTE PROXIMAL ---
# El poste del soporte: sobre la falange a distancia dsp, altura hsp
S_base = F_start + dsp * fp_dir
S_top = S_base + hsp * np.array([0, 1])  # Vertical hacia arriba

# --- MECANISMO B (4B#1): D->L5->S_top ---
# Link5 conecta el nodo D del 5B#1 con el soporte sobre la falange

# --- MECANISMO C (5B#2): P->L6->Q, y L7 ---
# El segundo 5-barras conecta la salida del primero con la zona IFP
# Q: nodo intermedio
Q = np.array([(P[0] + F_IFP[0])/2, (P[1] + F_IFP[1])/2 + 20])

# --- MECANISMO D (4B#2): L8, L10 ---
# Conecta la zona IFP con la falange medial
R = F_IFP + np.array([8, 28])

# ============================================================================
# FUNCIONES DE DIBUJO
# ============================================================================

def draw_ground_symbol(ax, pos, size=8, angle=0, n_lines=5):
    """Dibuja simbolo de tierra (triangulo + lineas de hatching)."""
    s = size
    # Triangulo
    dx = s * np.cos(np.deg2rad(angle))
    dy = s * np.sin(np.deg2rad(angle))
    # Vertices del triangulo (apunta hacia arriba por defecto)
    perp = np.array([-np.sin(np.deg2rad(angle)), np.cos(np.deg2rad(angle))])
    base_center = pos - s * 0.8 * perp
    v1 = pos
    v2 = base_center + s * 0.6 * np.array([np.cos(np.deg2rad(angle)),
                                             np.sin(np.deg2rad(angle))])
    v3 = base_center - s * 0.6 * np.array([np.cos(np.deg2rad(angle)),
                                             np.sin(np.deg2rad(angle))])
    tri = Polygon([v1, v2, v3], closed=True, facecolor='none',
                  edgecolor='black', lw=1.5, zorder=8)
    ax.add_patch(tri)
    # Lineas de hatching debajo del triangulo
    hatch_start = base_center - s * 0.7 * np.array([np.cos(np.deg2rad(angle)),
                                                     np.sin(np.deg2rad(angle))])
    hatch_end = base_center + s * 0.7 * np.array([np.cos(np.deg2rad(angle)),
                                                    np.sin(np.deg2rad(angle))])
    hatch_offset = -s * 0.3 * perp
    # Linea base
    b1 = base_center - s * 0.65 * np.array([np.cos(np.deg2rad(angle)),
                                              np.sin(np.deg2rad(angle))])
    b2 = base_center + s * 0.65 * np.array([np.cos(np.deg2rad(angle)),
                                              np.sin(np.deg2rad(angle))])
    ax.plot([b1[0], b2[0]], [b1[1], b2[1]], 'k-', lw=1.5, zorder=7)
    # Hatching lines
    for i in range(n_lines):
        frac = i / (n_lines - 1)
        pt = b1 + frac * (b2 - b1)
        pt_end = pt + hatch_offset
        ax.plot([pt[0], pt_end[0]], [pt[1], pt_end[1]], 'k-', lw=0.8, zorder=7)


def draw_joint(ax, pos, radius=2.5, fixed=False):
    """Dibuja articulacion de revolucion (circulo)."""
    circ = Circle(pos, radius, facecolor='white', edgecolor='black',
                  lw=1.8, zorder=12)
    ax.add_patch(circ)
    if fixed:
        draw_ground_symbol(ax, pos, size=9, angle=90)


def draw_link(ax, p1, p2, lw=3.5, color='black', zorder=6, linestyle='-'):
    """Dibuja un eslabon como linea gruesa."""
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], linestyle=linestyle,
            color=color, lw=lw, solid_capstyle='round', zorder=zorder)


def draw_angle_arc(ax, center, radius, theta1_deg, theta2_deg, color='black',
                   lw=1.2, label='', label_offset=5):
    """Dibuja un arco indicando angulo."""
    arc = Arc(center, 2*radius, 2*radius, angle=0,
              theta1=theta1_deg, theta2=theta2_deg,
              color=color, lw=lw, zorder=9)
    ax.add_patch(arc)
    # Flecha al final del arco
    th_end = np.deg2rad(theta2_deg)
    ax.annotate('', xy=(center[0] + radius*np.cos(th_end),
                        center[1] + radius*np.sin(th_end)),
                xytext=(center[0] + radius*np.cos(th_end - 0.1),
                        center[1] + radius*np.sin(th_end - 0.1)),
                arrowprops=dict(arrowstyle='->', color=color, lw=lw))
    # Etiqueta
    if label:
        th_mid = np.deg2rad((theta1_deg + theta2_deg) / 2)
        lx = center[0] + (radius + label_offset) * np.cos(th_mid)
        ly = center[1] + (radius + label_offset) * np.sin(th_mid)
        ax.text(lx, ly, label, fontsize=8, color=color, ha='center',
                va='center', fontstyle='italic')


def draw_color_overlay(ax, points, color, alpha=ALPHA_OVERLAY):
    """Dibuja un overlay de color sobre un grupo de eslabones."""
    poly = Polygon(points, closed=True, facecolor=color, edgecolor='none',
                   alpha=alpha, zorder=1)
    ax.add_patch(poly)


# ============================================================================
# DIBUJAR DIAGRAMA
# ============================================================================

# --- Bancada (linea de tierra) ---
# Linea de bancada entre G1 y G2
ax.plot([G1[0] - 10, G2[0] + 10], [G1[1], G2[1]], 'k-', lw=2, zorder=3)
# Hatching debajo de la bancada
for x in np.linspace(G1[0] - 8, G2[0] + 8, 12):
    ax.plot([x, x - 3], [0, -5], 'k-', lw=0.7, zorder=3)

# --- OVERLAY DE COLOR: Mecanismo A (5B#1) ---
pts_A = [G1, A, P, G2, D, G1]
draw_color_overlay(ax, pts_A, COLOR_A, alpha=0.08)

# --- OVERLAY DE COLOR: Mecanismo B (4B#1) ---
pts_B = [D, S_top, S_base, G1]
draw_color_overlay(ax, pts_B, COLOR_B, alpha=0.08)

# --- OVERLAY DE COLOR: Mecanismo C (5B#2) ---
pts_C = [P, Q, F_IFP + np.array([0, 10]), F_IFP]
draw_color_overlay(ax, pts_C, COLOR_C, alpha=0.08)

# --- OVERLAY DE COLOR: Mecanismo D (4B#2) ---
pts_D = [F_IFP, R, F_IFD + np.array([0, 15]), F_IFD]
draw_color_overlay(ax, pts_D, COLOR_D, alpha=0.08)

# ============================================================================
# ESLABONES - Lineas gruesas negras
# ============================================================================

# --- Mecanismo A (5B#1) ---
draw_link(ax, G1, A)                    # L1 (manivela motor)
draw_link(ax, A, P)                     # L2 (biela)
draw_link(ax, G2, P)                    # L3 (acoplador)
draw_link(ax, G1, D)                    # L4 (engranaje)

# --- Mecanismo B (4B#1) ---
draw_link(ax, D, S_top)                 # L5 (poste soporte)

# --- Soporte proximal (poste vertical) ---
draw_link(ax, S_base, S_top, lw=2.5, color='#555555')  # Poste hsp

# --- Mecanismo C (5B#2) ---
draw_link(ax, P, Q)                     # L6
draw_link(ax, Q, F_IFP + np.array([0, 10]))  # L7

# --- Mecanismo D (4B#2) ---
draw_link(ax, F_IFP + np.array([0, 10]), R)   # L8
draw_link(ax, R, F_IFD + np.array([0, 10]))   # L10

# --- Falanges ---
draw_link(ax, F_start, F_IFP, lw=6, color=COLOR_PHAL)   # Fp
draw_link(ax, F_IFP, F_IFD, lw=6, color=COLOR_PHAL)     # Fm
draw_link(ax, F_IFD, F_TIP, lw=6, color=COLOR_PHAL)     # Fd

# Contorno claro de falanges
draw_link(ax, F_start, F_IFP, lw=7.5, color='#9E9E9E', zorder=5)
draw_link(ax, F_start, F_IFP, lw=6, color='#EEEEEE', zorder=5)
draw_link(ax, F_start, F_IFP, lw=4, color=COLOR_PHAL, zorder=5)

draw_link(ax, F_IFP, F_IFD, lw=7.5, color='#9E9E9E', zorder=5)
draw_link(ax, F_IFP, F_IFD, lw=6, color='#EEEEEE', zorder=5)
draw_link(ax, F_IFP, F_IFD, lw=4, color=COLOR_PHAL, zorder=5)

draw_link(ax, F_IFD, F_TIP, lw=7.5, color='#9E9E9E', zorder=5)
draw_link(ax, F_IFD, F_TIP, lw=6, color='#EEEEEE', zorder=5)
draw_link(ax, F_IFD, F_TIP, lw=4, color=COLOR_PHAL, zorder=5)

# ============================================================================
# ARTICULACIONES
# ============================================================================

# Pivotes fijos (con simbolo de tierra)
draw_ground_symbol(ax, G1, size=10, angle=90)
draw_ground_symbol(ax, G2, size=10, angle=90)

# Articulaciones moviles
for pt in [A, D, P, S_top, Q, R,
           F_start, F_IFP, F_IFD,
           F_IFP + np.array([0, 10]),
           F_IFD + np.array([0, 10])]:
    draw_joint(ax, pt, radius=2.5)

# Pivotes fijos (circulos mas grandes)
draw_joint(ax, G1, radius=3.5)
draw_joint(ax, G2, radius=3.5)
draw_joint(ax, S_base, radius=2.0)

# ============================================================================
# ETIQUETAS DE ESLABONES
# ============================================================================

def label_link(ax, p1, p2, text, offset=(0, 5), fontsize=10, color='black',
               bold=True, bg=True):
    """Coloca etiqueta en el punto medio de un eslabon."""
    mid = (p1 + p2) / 2
    weight = 'bold' if bold else 'normal'
    bbox_props = dict(boxstyle='round,pad=0.15', fc='white', ec='none',
                      alpha=0.85) if bg else None
    ax.text(mid[0] + offset[0], mid[1] + offset[1], text,
            fontsize=fontsize, color=color, ha='center', va='center',
            fontweight=weight, bbox=bbox_props, zorder=15)


# Eslabones del 5B#1
label_link(ax, G1, A, f'L1 = {L1:.2f}', offset=(-18, 5), color=COLOR_A)
label_link(ax, A, P, f'L2 = {L2:.2f}', offset=(0, 8), color=COLOR_A)
label_link(ax, G2, P, f'L3 = {L3:.2f}', offset=(10, -5), color=COLOR_A)
label_link(ax, G1, D, f'L4 = {L4:.2f}', offset=(0, -10), color=COLOR_A)

# Eslabon del 4B#1
label_link(ax, D, S_top, f'L5 = {L5:.2f}', offset=(-15, 0), color=COLOR_B)

# Eslabones del 5B#2
label_link(ax, P, Q, f'L6 = {L6:.2f}', offset=(10, 5), color=COLOR_C)
label_link(ax, Q, F_IFP + np.array([0, 10]), f'L7 = {L7:.2f}',
           offset=(10, 5), color=COLOR_C)

# Eslabones del 4B#2
label_link(ax, F_IFP + np.array([0, 10]), R, f'L8 = {L8:.2f}',
           offset=(10, 3), color=COLOR_D)
label_link(ax, R, F_IFD + np.array([0, 10]), f'L9(=c2)\n{L10:.2f}',
           offset=(10, 0), color=COLOR_D)

# ============================================================================
# ETIQUETAS DE FALANGES
# ============================================================================
mid_fp = (F_start + F_IFP) / 2
ax.text(mid_fp[0], mid_fp[1] - 12, f'Fp = {Fp:.0f} mm',
        fontsize=11, color=COLOR_PHAL, ha='center', va='top', fontweight='bold')

mid_fm = (F_IFP + F_IFD) / 2
ax.text(mid_fm[0], mid_fm[1] - 12, f'Fm = {Fm:.0f} mm',
        fontsize=11, color=COLOR_PHAL, ha='center', va='top', fontweight='bold')

mid_fd = (F_IFD + F_TIP) / 2
ax.text(mid_fd[0], mid_fd[1] - 12, f'Fd = {Fd:.0f} mm',
        fontsize=11, color=COLOR_PHAL, ha='center', va='top', fontweight='bold')

# ============================================================================
# DISTANCIAS DE BANCADA
# ============================================================================
# B1 (entre G1 y G2)
y_dim = -18
ax.annotate('', xy=(G2[0], y_dim), xytext=(G1[0], y_dim),
            arrowprops=dict(arrowstyle='<->', color='black', lw=1.5))
ax.text((G1[0] + G2[0])/2, y_dim - 5,
        f'B1 = {B1:.2f} mm\n(Bancada 1)', fontsize=9, ha='center', va='top',
        fontweight='bold')

# B2 = d (distancia entre pivote fijo y soporte)
# Mostramos B2 como la distancia entre G1 y el punto de soporte base
ax.annotate('', xy=(S_base[0], -45), xytext=(G1[0], -45),
            arrowprops=dict(arrowstyle='<->', color='#555555', lw=1.2))
ax.text((G1[0] + S_base[0])/2, -50,
        f'B2 = d = {B2:.2f} mm\n(Bancada 2)', fontsize=8, ha='center',
        va='top', color='#333333')

# ============================================================================
# PARAMETROS DE SOPORTE: hsp, dsp
# ============================================================================
# dsp: distancia horizontal sobre la falange
ax.annotate('', xy=(S_base[0], F_start[1] - 5), xytext=(F_start[0], F_start[1] - 5),
            arrowprops=dict(arrowstyle='<->', color='#795548', lw=1.0))
ax.text((F_start[0] + S_base[0])/2, F_start[1] - 10,
        f'dsp = {dsp:.2f} mm', fontsize=8, ha='center', va='top',
        color='#795548', fontstyle='italic')

# hsp: altura del poste
ax.annotate('', xy=(S_base[0] - 5, S_top[1]), xytext=(S_base[0] - 5, S_base[1]),
            arrowprops=dict(arrowstyle='<->', color='#795548', lw=1.0))
ax.text(S_base[0] - 12, (S_base[1] + S_top[1])/2,
        f'hsp\n{hsp:.2f}', fontsize=8, ha='right', va='center',
        color='#795548', fontstyle='italic')

# ============================================================================
# ANGULOS INICIALES
# ============================================================================
# theta_1 inicial
draw_angle_arc(ax, G1, 18, 0, th1_i, color=COLOR_A, lw=1.5,
               label=r'$\theta_{1,ini}$', label_offset=8)

# theta_4 inicial (engranaje)
draw_angle_arc(ax, G1, 30, 0, th4_i, color='#555555', lw=1.0,
               label=r'$\theta_{4,ini}$', label_offset=8)

# theta_aux_fm
mid_fm_link = (F_IFP + F_IFD) / 2
ax.text(F_IFP[0] + 15, F_IFP[1] + 25,
        f'$\\theta_{{aux\\_fm}}$ = {theta_aux_fm_deg:.2f}$^\\circ$',
        fontsize=9, color='#1565C0', ha='left', va='center',
        bbox=dict(boxstyle='round,pad=0.2', fc='#E3F2FD', ec='#1565C0', lw=0.8))

# ============================================================================
# LEVA (CAM) EN ARTICULACION IFD
# ============================================================================
# Dibujar perfil de leva esquematico en la articulacion IFD
cam_center = F_IFD
cam_r_base = 6.0  # Radio base visual
theta_cam = np.linspace(0, 2*np.pi, 100)

# Perfil variable (exagerado para visualizacion)
r_profile = cam_r_base + 2.5 * np.sin(theta_cam) + 1.0 * np.cos(2*theta_cam)
r_profile = np.maximum(r_profile, cam_r_base * 0.6)

cam_x = cam_center[0] + r_profile * np.cos(theta_cam)
cam_y = cam_center[1] + r_profile * np.sin(theta_cam)

# Relleno de la leva
ax.fill(cam_x, cam_y, color=COLOR_CAM, alpha=0.2, zorder=6)
ax.plot(cam_x, cam_y, '-', color=COLOR_CAM, lw=2.0, zorder=7)

# Centro de la leva
ax.plot(cam_center[0], cam_center[1], '+', color=COLOR_CAM, markersize=8,
        markeredgewidth=2, zorder=13)

# Etiqueta de la leva
ax.annotate('LEVA (CAM)\nen IFD',
            xy=cam_center, xytext=cam_center + np.array([25, 18]),
            fontsize=10, color=COLOR_CAM, ha='left', va='center',
            fontweight='bold',
            arrowprops=dict(arrowstyle='->', color=COLOR_CAM, lw=1.5),
            bbox=dict(boxstyle='round,pad=0.3', fc='#F3E5F5', ec=COLOR_CAM, lw=1))

# Formula del polinomio
poly_text = (
    f'$\\theta_{{aux\\_fd}}$ = $c_0$ + $c_1 \\cdot \\Delta_{{pip}}$'
    f' + $c_2 \\cdot \\Delta_{{pip}}^2$\n'
    f'$c_0$ = {c0_deg:.2f}$^\\circ$,  $c_1$ = {c1_coeff:.4f},  '
    f'$c_2$ = {c2_coeff:.5f}'
)
ax.text(cam_center[0] + 25, cam_center[1] - 12, poly_text,
        fontsize=8, color=COLOR_CAM, ha='left', va='top',
        bbox=dict(boxstyle='round,pad=0.3', fc='white', ec=COLOR_CAM,
                  lw=0.8, alpha=0.95))

# ============================================================================
# ENGRANAJE (GEAR) - Simbolo en pivote G1
# ============================================================================
gear_r = 8
theta_gear = np.linspace(0, 2*np.pi, 100)
gear_x = G1[0] + gear_r * np.cos(theta_gear)
gear_y = G1[1] + gear_r * np.sin(theta_gear)
ax.plot(gear_x, gear_y, '-', color='#555555', lw=1.5, zorder=4)
# Dientes esquematicos
for i in range(8):
    th = i * np.pi / 4
    ax.plot([G1[0] + gear_r * np.cos(th), G1[0] + (gear_r + 3) * np.cos(th)],
            [G1[1] + gear_r * np.sin(th), G1[1] + (gear_r + 3) * np.sin(th)],
            '-', color='#555555', lw=1.5, zorder=4)

ax.text(G1[0], G1[1] + gear_r + 8,
        f'Engranaje\n{gear_ratio:.2f}:1', fontsize=8, ha='center', va='bottom',
        fontweight='bold', color='#333333',
        bbox=dict(boxstyle='round,pad=0.2', fc='#F5F5F5', ec='#999999', lw=0.8))

# Motor
ax.text(G1[0] - 15, G1[1] + gear_r + 8, 'MOTOR', fontsize=8, ha='center',
        va='bottom', fontweight='bold', color='#333333',
        bbox=dict(boxstyle='round,pad=0.2', fc='#FFECB3', ec='#F57F17', lw=1.0))
ax.annotate('', xy=(G1[0] - 3, G1[1] + gear_r),
            xytext=(G1[0] - 15, G1[1] + gear_r + 5),
            arrowprops=dict(arrowstyle='->', color='#333333', lw=1.2))

# ============================================================================
# ETIQUETAS DE ARTICULACIONES
# ============================================================================
ax.text(G1[0], G1[1] - 25, 'O$_1$ (Pivote fijo 1)', fontsize=9, ha='center',
        va='top', fontweight='bold')
ax.text(G2[0], G2[1] - 25, 'O$_2$ (Pivote fijo 2)', fontsize=9, ha='center',
        va='top', fontweight='bold')
ax.text(A[0] + 5, A[1] + 5, 'A', fontsize=10, ha='left', va='bottom',
        fontweight='bold', color=COLOR_A)
ax.text(D[0] + 5, D[1] - 5, 'D', fontsize=10, ha='left', va='top',
        fontweight='bold')
ax.text(P[0] + 5, P[1] + 3, 'P', fontsize=10, ha='left', va='bottom',
        fontweight='bold', color=COLOR_A)
ax.text(Q[0] + 5, Q[1] + 3, 'Q', fontsize=9, ha='left', va='bottom',
        fontweight='bold', color=COLOR_C)
ax.text(R[0] + 5, R[1] + 3, 'R', fontsize=9, ha='left', va='bottom',
        fontweight='bold', color=COLOR_D)
ax.text(S_top[0] + 5, S_top[1] + 3, 'S', fontsize=9, ha='left', va='bottom',
        fontweight='bold', color=COLOR_B)

# Articulaciones del dedo
ax.text(F_start[0] - 3, F_start[1] - 8, 'MCF', fontsize=9, ha='center',
        va='top', fontweight='bold', color=COLOR_PHAL)
ax.text(F_IFP[0], F_IFP[1] - 8, 'IFP\n(PIP)', fontsize=9, ha='center',
        va='top', fontweight='bold', color=COLOR_PHAL)
ax.text(F_IFD[0], F_IFD[1] - 8, 'IFD\n(DIP)', fontsize=9, ha='center',
        va='top', fontweight='bold', color=COLOR_PHAL)
ax.text(F_TIP[0] + 5, F_TIP[1], 'Punta', fontsize=9, ha='left',
        va='center', fontweight='bold', color=COLOR_PHAL)

# ============================================================================
# LEYENDA DE SUB-MECANISMOS
# ============================================================================
legend_x = -35
legend_y = 110
dy_legend = 16

ax.text(legend_x, legend_y + dy_legend, 'SUB-MECANISMOS:', fontsize=11,
        fontweight='bold', va='center')

labels_legend = [
    (COLOR_A, 'A: 5B#1 (L1, L2, L3, L4)'),
    (COLOR_B, 'B: 4B#1 (L5)'),
    (COLOR_C, 'C: 5B#2 (L6, L7)'),
    (COLOR_D, 'D: 4B#2 (L8, L9=L10)'),
]
for i, (color, text) in enumerate(labels_legend):
    y = legend_y - i * dy_legend
    ax.add_patch(FancyBboxPatch((legend_x, y - 5), 12, 10,
                                boxstyle='round,pad=2',
                                facecolor=color, edgecolor='none',
                                alpha=0.4, zorder=1))
    ax.text(legend_x + 16, y, text, fontsize=9, va='center',
            fontweight='bold', color=color)

# ============================================================================
# CUADRO DE TOPOLOGIA
# ============================================================================
topo_box_x = 100
topo_box_y = 105
topo_text = (
    "TOPOLOGIA:\n"
    "Motor $\\rightarrow$ Engranaje (2.93:1)\n"
    "  $\\rightarrow$ 5B#1 + 4B#1 $\\rightarrow$ Fp\n"
    "  $\\rightarrow$ 5B#2 + 4B#2 $\\rightarrow$ Fm\n"
    "  $\\rightarrow$ CAM (polinomio) $\\rightarrow$ Fd"
)
ax.text(topo_box_x, topo_box_y, topo_text, fontsize=9, va='top', ha='left',
        fontfamily='monospace',
        bbox=dict(boxstyle='round,pad=0.4', fc='#FAFAFA', ec='#333333',
                  lw=1.2, alpha=0.95))

# ============================================================================
# CUADRO DE PARAMETROS
# ============================================================================
param_text = (
    "PARAMETROS OPTIMIZADOS\n"
    "=======================\n"
    f"B1 = {B1:.2f} mm    L5 = {L5:.2f} mm\n"
    f"B2 = {B2:.2f} mm    L6 = {L6:.2f} mm\n"
    f"L1 = {L1:.2f} mm    L7 = {L7:.2f} mm\n"
    f"L2 = {L2:.2f} mm    L8 = {L8:.2f} mm\n"
    f"L3 = {L3:.2f} mm    L10 = {L10:.2f} mm\n"
    f"L4 = {L4:.2f} mm\n"
    f"hsp = {hsp:.2f} mm   dsp = {dsp:.2f} mm\n"
    f"Fp = {Fp:.0f} mm  Fm = {Fm:.0f} mm  Fd = {Fd:.0f} mm\n"
    f"Gear ratio = {gear_ratio:.2f}:1\n"
    f"Theta_aux_fm = {theta_aux_fm_deg:.2f} deg"
)
ax.text(0.98, 0.02, param_text, transform=ax.transAxes, fontsize=8,
        va='bottom', ha='right', fontfamily='monospace',
        bbox=dict(boxstyle='round,pad=0.4', fc='white', ec='#333333',
                  lw=1.0, alpha=0.95), zorder=15)

# ============================================================================
# CONEXIONES MECANISMO-FALANGE (lineas auxiliares punteadas)
# ============================================================================
# Conexion del soporte (S_top) a la falange proximal (S_base)
draw_link(ax, S_top, S_base, lw=2.0, color='#795548', linestyle='--')

# Conexion P -> Q -> zona de IFP (el mecanismo baja a la falange)
# Linea punteada mostrando que Q conecta a la articulacion sobre la falange
draw_link(ax, F_IFP + np.array([0, 10]), F_IFP, lw=1.5, color='#999999',
          linestyle=':')

# Conexion del 4B#2 a la falange medial
draw_link(ax, F_IFD + np.array([0, 10]), F_IFD, lw=1.5, color='#999999',
          linestyle=':')

# ============================================================================
# TITULO
# ============================================================================
ax.set_title(
    'DIAGRAMA ESQUEMATICO DE ESLABONES\n'
    'Exoesqueleto de Dedo - Acoplamiento DIP Variable con Leva',
    fontsize=14, fontweight='bold', pad=20)

# ============================================================================
# CONFIGURACION FINAL
# ============================================================================
ax.set_xlabel('X (mm)', fontsize=10)
ax.set_ylabel('Y (mm)', fontsize=10)
ax.grid(False)

# Limites
all_pts = [G1, G2, A, D, P, Q, R, S_base, S_top,
           F_start, F_IFP, F_IFD, F_TIP]
all_x = [p[0] for p in all_pts]
all_y = [p[1] for p in all_pts]
margin = 50
ax.set_xlim(min(all_x) - margin, max(all_x) + margin + 60)
ax.set_ylim(min(all_y) - margin, max(all_y) + margin + 30)

# Remover ejes para aspecto mas limpio (estilo tesis)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_linewidth(0.5)
ax.spines['left'].set_linewidth(0.5)
ax.tick_params(labelsize=8)

plt.tight_layout()
plt.savefig('diagrams/diagrama_eslabones_formal.png', dpi=200,
            bbox_inches='tight', facecolor='white', edgecolor='none')
plt.close()
print(">> diagrama_eslabones_formal.png generado exitosamente")
