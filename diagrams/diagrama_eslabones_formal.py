"""
Diagrama de eslabones tipo INGENIERIA del exoesqueleto de dedo indice.
Estilo identico al ReporteCinematicaExoPavel (diagrama_mecanismo.py original).

VERSION con parametros optimizados + LEVA (CAM):
  - Usa los 19 parametros optimizados (exo_19_dip_variable.py)
  - Se elimina el 4B#3 (Lpc, Lac, Lpd) -> reemplazado por LEVA en IFD
  - theta_aux_fd = c0 + c1*delta_pip + c2*delta_pip^2

Estilo de dibujo (identico al original):
  - Fondo blanco limpio
  - Lineas negras gruesas para los eslabones (links)
  - Circulos blancos con borde negro para articulaciones (joints)
  - Triangulos con achurado para apoyos fijos (ground)
  - Arcos con flechas para angulos
  - Etiquetas simples: nombre = valor
  - Falanges como linea base inferior
  - Mecanismos distribuidos por encima (dorsal)
  - SIN cuadros de parametros, SIN leyendas grandes, SIN cuadros de topologia
  - Estilo MINIMALISTA y LIMPIO (paper/reporte academico)
  - La UNICA diferencia vs el diagrama original: simbolo de LEVA (CAM) en IFD

Salida: diagrams/diagrama_eslabones_formal.png
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (Circle, Polygon, Arc)
from matplotlib.lines import Line2D

# ===================== PARAMETROS OPTIMIZADOS (mm/grados) =====================
Bancada1 = 50.83; Bancada2 = 62.94
Link1 = 46.64; Link2 = 67.40; Link3 = 108.86; Link4 = 84.22; Link5 = 53.41
Link6 = 109.19; Link7 = 69.78; Link8 = 66.59
Link10 = 54.49   # c2 = balancin del 4B#2
hsp = 56.79; dsp = 11.42
fp = 49.0; fm = 26.0; fd = 24.0
THETAauxfm = 75.57
reng = 2.93
Theta_offset_rad = -1.37999
theta14B_rad = np.pi / 2.0

# Acoplamiento polinomial DIP (CAM/leva)
coeff_fd_0_deg = 29.26
coeff_fd_1 = 0.0203
coeff_fd_2 = -0.00122

# Longitudes derivadas
c_val = np.sqrt(hsp**2 + dsp**2)      # ~57.93 mm
d2_val = c_val                          # bancada del 5B#2

# ===================== CINEMATICA (en mm) =====================
FP = fp; FM = fm; FD = fd


def sol_5_barras(r1, r2, r3, r4, r5, theta1, theta2):
    den = r4*np.cos(theta2) - r1*np.cos(theta1) + 2*r3
    if abs(den) < 1e-6:
        return None
    e = (r1*np.sin(theta1) - r4*np.sin(theta2)) / den
    f = (2*(r1*r3*np.cos(theta1) + r3*r4*np.cos(theta2))
         - r1**2 + r2**2 + r4**2 - r5**2) / (2*den)
    d_ = e**2 + 1
    g = 2*(e*f - e*r1*np.cos(theta1) + e*r3 - r1*np.sin(theta1))
    h = (f**2 - 2*f*(r1*np.cos(theta1) - r3)
         - 2*r1*r3*np.cos(theta1) + r1**2 + r3**2 - r2**2)
    disc = g**2 - 4*d_*h
    if disc < 0:
        return None
    py = (-g + np.sqrt(disc)) / (2*d_)
    px = e*py + f
    return px, py


def solve_four_bar(a, b, c, d, theta2, theta1):
    k1 = a*np.cos(theta2) + d*np.cos(theta1)
    k2 = a*np.sin(theta2) + d*np.sin(theta1)
    k3 = k1**2 + k2**2 + c**2 - b**2
    A1 = -2*k1*c - k3
    B1 = 4*k2*c
    C1 = 2*k1*c - k3
    disc = B1**2 - 4*A1*C1
    if disc < 0:
        return None
    return 2*np.arctan((-B1 - np.sqrt(disc)) / (2*A1))


def compute_all_points(THETA2_deg):
    """
    Calcula todas las posiciones de articulaciones del mecanismo.
    Coordenadas en mm. Devuelve dict o None si no hay solucion.
    """
    th2 = np.deg2rad(THETA2_deg)
    th1 = th2 / reng + Theta_offset_rad
    pts = {}

    r3 = Bancada1 / 2.0

    # Marco fijo (bancada)
    A = np.array([-r3, 0.0])      # Pivote fijo izquierdo (engranaje -> L4)
    B = np.array([r3, 0.0])       # Pivote fijo derecho (motor -> L1)
    MCF = np.array([-r3, -Bancada2])  # Articulacion MCF (base falange)
    pts['A'] = A; pts['B'] = B; pts['MCF'] = MCF

    # --- 5B#1 ---
    M4 = A + Link4*np.array([np.cos(th1), np.sin(th1)])
    J2 = B + Link1*np.array([np.cos(th2), np.sin(th2)])
    pts['M4'] = M4; pts['J2'] = J2

    res = sol_5_barras(Link4, Link3, r3, Link1, Link2, th1, th2)
    if res is None:
        return None
    pxP, pyP = res
    P = np.array([pxP, pyP])
    pts['P'] = P

    # --- 4B#1 ---
    theta4 = solve_four_bar(Link4, Link5, c_val, Bancada2, th1, theta14B_rad)
    if theta4 is None:
        return None

    TH4 = np.rad2deg(theta4)
    if TH4 < 0:
        TH4 += 360
    theta4 = np.deg2rad(TH4)
    thfp = np.deg2rad(TH4 + np.rad2deg(np.arctan2(hsp, dsp)))
    IFP = MCF + fp*np.array([np.cos(thfp), np.sin(thfp)])
    S1 = MCF + c_val*np.array([np.cos(theta4), np.sin(theta4)])

    thps2 = thfp - np.arctan2(hsp, fp - dsp)
    rs2 = np.sqrt(hsp**2 + (fp - dsp)**2)
    S2 = MCF + rs2*np.array([np.cos(thps2), np.sin(thps2)])

    pts['IFP'] = IFP; pts['S1'] = S1; pts['S2'] = S2; pts['thfp'] = thfp

    # --- 5B#2 ---
    throll = np.arctan2(M4[1] - S1[1], M4[0] - S1[0])
    th1m2 = np.arctan2(S2[1] - S1[1], S2[0] - S1[0]) - throll
    th2m2 = np.arctan2(P[1] - M4[1], P[0] - M4[0]) - throll

    r1m2 = fp - 2*dsp
    r2m2 = Link7
    r3m2 = Link5 / 2.0
    r4m2 = Link3
    r5m2 = Link6

    res2 = sol_5_barras(r1m2, r2m2, r3m2, r4m2, r5m2, th1m2, th2m2)
    if res2 is None:
        return None
    px_local, py_local = res2
    mag = np.hypot(px_local, py_local)
    theta_loc = np.arctan2(py_local, px_local)
    AUX = (S1 + M4) / 2.0
    P2 = mag*np.array([np.cos(theta_loc + throll), np.sin(theta_loc + throll)]) + AUX
    pts['P2'] = P2

    # --- 4B#2 ---
    th14B2 = np.arctan2(S2[1] - IFP[1], S2[0] - IFP[0])
    a24 = np.rad2deg(np.arctan2(P2[1] - S2[1], P2[0] - S2[0]))
    if a24 < 0:
        a24 += 360
    th24B2 = np.deg2rad(a24)
    th4am2 = solve_four_bar(Link7, Link8, Link10, d2_val, th24B2, th14B2)
    if th4am2 is None:
        return None
    TH4am2 = np.rad2deg(th4am2)
    if TH4am2 < 0:
        TH4am2 += 360
    P3 = IFP + Link10*np.array([np.cos(np.deg2rad(TH4am2)), np.sin(np.deg2rad(TH4am2))])
    thfm = np.deg2rad(TH4am2 + THETAauxfm)
    IFD = IFP + fm*np.array([np.cos(thfm), np.sin(thfm)])
    pts['P3'] = P3; pts['IFD'] = IFD; pts['thfm'] = thfm

    # --- Falange distal (LEVA) ---
    delta_pip = thfm - thfp
    theta_aux_fd = np.deg2rad(coeff_fd_0_deg) + coeff_fd_1*delta_pip + coeff_fd_2*delta_pip**2
    thfd = thfm + theta_aux_fd
    TIP = IFD + fd*np.array([np.cos(thfd), np.sin(thfd)])
    pts['TIP'] = TIP; pts['thfd'] = thfd

    return pts


# Buscar un angulo de referencia valido
pts = None
for th2_test in np.arange(8, 20, 0.5):
    pts = compute_all_points(th2_test)
    if pts is not None:
        THETA2_REF = th2_test
        break

if pts is None:
    print("ADVERTENCIA: No se encontro angulo de referencia cinematico.")
    print("Generando diagrama con posiciones esquematicas aproximadas...")
    r3 = Bancada1 / 2.0
    pts = {}
    pts['A'] = np.array([-r3, 0.0])
    pts['B'] = np.array([r3, 0.0])
    pts['MCF'] = np.array([-r3, -Bancada2])
    pts['M4'] = pts['A'] + Link4*np.array([np.cos(np.deg2rad(60)), np.sin(np.deg2rad(60))])
    pts['J2'] = pts['B'] + Link1*np.array([np.cos(np.deg2rad(70)), np.sin(np.deg2rad(70))])
    pts['P'] = (pts['J2'] + pts['M4']) / 2 + np.array([0, 60])
    pts['S1'] = pts['MCF'] + c_val*np.array([np.cos(np.deg2rad(30)), np.sin(np.deg2rad(30))])
    pts['IFP'] = pts['MCF'] + fp*np.array([np.cos(np.deg2rad(20)), np.sin(np.deg2rad(20))])
    pts['S2'] = pts['IFP'] + np.array([-5, 20])
    pts['P2'] = (pts['P'] + pts['S2']) / 2 + np.array([20, 10])
    pts['P3'] = pts['IFP'] + Link10*np.array([np.cos(np.deg2rad(80)), np.sin(np.deg2rad(80))])
    pts['IFD'] = pts['IFP'] + fm*np.array([np.cos(np.deg2rad(50)), np.sin(np.deg2rad(50))])
    pts['TIP'] = pts['IFD'] + fd*np.array([np.cos(np.deg2rad(60)), np.sin(np.deg2rad(60))])
    THETA2_REF = -1
else:
    print(f"Posicion de referencia: THETA2 = {THETA2_REF:.1f} deg")


# ===================== FUNCIONES DE DIBUJO =====================
def draw_link(ax, p1, p2, lw=2.0, ls='-', color='k', zorder=3):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], ls=ls, color=color,
            lw=lw, zorder=zorder, solid_capstyle='round')


def draw_joint(ax, pos, radius=1.8, color='k', zorder=8):
    circ = Circle(pos, radius, facecolor='white', edgecolor=color,
                  lw=1.5, zorder=zorder)
    ax.add_patch(circ)


def draw_ground(ax, pos, angle_deg=0, size=6.0, color='k', zorder=7):
    ang = np.deg2rad(angle_deg)
    base_dir = np.array([np.cos(ang), np.sin(ang)])
    perp = np.array([-np.sin(ang), np.cos(ang)])
    v0 = pos
    v1 = pos - size*base_dir + size*0.5*perp
    v2 = pos - size*base_dir - size*0.5*perp
    tri = Polygon([v0, v1, v2], closed=True, facecolor='none',
                  edgecolor=color, lw=1.5, zorder=zorder)
    ax.add_patch(tri)
    for i in range(4):
        t = (i + 0.5) / 4.0
        pt_on_base = v2 + t*(v1 - v2)
        hatch_end = pt_on_base - 2.5*base_dir
        ax.plot([pt_on_base[0], hatch_end[0]], [pt_on_base[1], hatch_end[1]],
                '-', color=color, lw=0.8, zorder=zorder - 1)


def draw_angle_arc(ax, center, angle_start_deg, angle_end_deg, radius=8.0,
                   label='', color='k', fontsize=7.5, label_offset=1.2):
    arc = Arc(center, 2*radius, 2*radius, angle=0,
              theta1=angle_start_deg, theta2=angle_end_deg,
              color=color, lw=1.0, zorder=5)
    ax.add_patch(arc)
    mid_ang = np.deg2rad((angle_start_deg + angle_end_deg) / 2.0)
    label_pos = center + (radius + label_offset*3)*np.array([np.cos(mid_ang), np.sin(mid_ang)])
    if label:
        ax.annotate(label, label_pos, fontsize=fontsize, ha='center', va='center',
                    color=color, zorder=6)


def label_link(ax, p1, p2, text, offset=(0, 2.5), fontsize=7.5, color='k', ha='center'):
    mid = (p1 + p2) / 2.0 + np.array(offset)
    ax.text(mid[0], mid[1], text, fontsize=fontsize, ha=ha, va='center',
            color=color, zorder=10,
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.85))


def label_point(ax, pos, text, dx=2.0, dy=2.0, fontsize=7.5, color='k',
                ha='left', va='bottom', bold=False):
    weight = 'bold' if bold else 'normal'
    ax.annotate(text, (pos[0] + dx, pos[1] + dy), fontsize=fontsize,
                color=color, ha=ha, va=va, fontweight=weight, zorder=10)


# ===================== GENERAR DIAGRAMA =====================
P = pts

fig, ax = plt.subplots(figsize=(20, 12))
ax.set_facecolor('white')

BLK = '#000000'
DRK = '#333333'
GRY = '#555555'
LGR = '#777777'
ORG = '#cc6600'
CAM_COLOR = '#6A1B9A'

# ---- FALANGES (cuerpos rigidos) ----
draw_link(ax, P['MCF'], P['IFP'], lw=6, color=DRK)
draw_link(ax, P['IFP'], P['IFD'], lw=6, color=DRK)
draw_link(ax, P['IFD'], P['TIP'], lw=6, color=DRK)

label_link(ax, P['MCF'], P['IFP'], 'Fp = %g mm' % fp, offset=(0, -5), color=DRK, fontsize=8)
label_link(ax, P['IFP'], P['IFD'], 'Fm = %g mm' % fm, offset=(0, -5), color=DRK, fontsize=8)
label_link(ax, P['IFD'], P['TIP'], 'Fd = %g mm' % fd, offset=(0, -5), color=DRK, fontsize=8)

# ---- MARCO FIJO / BANCADA ----
draw_link(ax, P['A'], P['B'], lw=3.5, color=BLK)
draw_link(ax, P['A'], P['MCF'], lw=3.5, color=BLK)

label_link(ax, P['A'], P['B'], 'B1 = 2r3 = %g mm' % Bancada1, offset=(0, 3), color=BLK, fontsize=8)
label_link(ax, P['A'], P['MCF'], 'B2 = d = %g mm' % Bancada2, offset=(-6, 0), color=BLK, fontsize=8)

draw_ground(ax, P['A'], angle_deg=90, size=5.5)
draw_ground(ax, P['B'], angle_deg=90, size=5.5)
draw_ground(ax, P['MCF'], angle_deg=180, size=5.5)

# Motor y engranaje (simple annotation)
ax.add_patch(Circle(P['B'], 5.0, fill=False, ec=BLK, lw=1.2, ls='--', zorder=2))
ax.add_patch(Circle(P['A'], 2.5, fill=False, ec=BLK, lw=1.2, ls='--', zorder=2))
ax.annotate('Motor\n(reng=%g)' % reng, (P['B'][0] + 7, P['B'][1] + 7),
            fontsize=8, color=BLK, ha='left', va='bottom',
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec=BLK, lw=0.8))

# ---- 5B#1 ----
draw_link(ax, P['A'], P['M4'], lw=2.0, color=BLK)
draw_link(ax, P['M4'], P['P'], lw=2.0, color=BLK)
draw_link(ax, P['B'], P['J2'], lw=2.0, color=BLK)
draw_link(ax, P['J2'], P['P'], lw=2.0, color=BLK)

label_link(ax, P['A'], P['M4'], 'L4 = %g' % Link4, offset=(-3, 2), fontsize=7.5)
label_link(ax, P['M4'], P['P'], 'L3 = %g' % Link3, offset=(0, 2.5), fontsize=7.5)
label_link(ax, P['B'], P['J2'], 'L1 = %g' % Link1, offset=(3, 1), fontsize=7.5)
label_link(ax, P['J2'], P['P'], 'L2 = %g' % Link2, offset=(2, 2), fontsize=7.5)

# ---- 4B#1 (soporte falange proximal) ----
draw_link(ax, P['M4'], P['S1'], lw=2.0, color=BLK)
draw_link(ax, P['MCF'], P['S1'], lw=2.0, color=BLK)

label_link(ax, P['M4'], P['S1'], 'L5 = %g' % Link5, offset=(2, 2), fontsize=7.5)
label_link(ax, P['MCF'], P['S1'], 'c = %.1f' % c_val, offset=(-3, -2), fontsize=7.5)

draw_link(ax, P['S1'], P['S2'], lw=1.5, ls='--', color=GRY)
label_link(ax, P['S1'], P['S2'], 'fp-2dsp = %.1f' % (fp - 2*dsp),
           offset=(0, 3), fontsize=7, color=GRY)

# ---- 5B#2 ----
draw_link(ax, P['S2'], P['P2'], lw=2.0, color=BLK)
draw_link(ax, P['P'], P['P2'], lw=2.0, color=BLK)

label_link(ax, P['S2'], P['P2'], 'L7 = %g' % Link7, offset=(2, 2.5), fontsize=7.5)
label_link(ax, P['P'], P['P2'], 'L6 = %g' % Link6, offset=(0, 3), fontsize=7.5)

# ---- 4B#2 (driver medial) ----
draw_link(ax, P['P2'], P['P3'], lw=2.0, color=BLK)
draw_link(ax, P['IFP'], P['P3'], lw=2.5, color=BLK)  # c2 es SOLIDO (balancin)
draw_link(ax, P['IFP'], P['S2'], lw=1.5, ls='--', color=GRY)

label_link(ax, P['P2'], P['P3'], 'L8 = %g' % Link8, offset=(2, 2.5), fontsize=7.5)
label_link(ax, P['IFP'], P['P3'], 'c2 = %.2f (balancin)' % Link10, offset=(2, 2), fontsize=7.5)
d2_actual = np.linalg.norm(P['IFP'] - P['S2'])
label_link(ax, P['IFP'], P['S2'], 'd2 = %.1f (bancada)' % d2_actual,
           offset=(0, -2.5), fontsize=7, color=GRY)

# ---- ANOTACION: c2 + Fm = cuerpo rigido triangular (THETAauxfm) ----
_d_c2 = P['P3'] - P['IFP']
_d_fm = P['IFD'] - P['IFP']
dir_c2_draw = np.rad2deg(np.arctan2(_d_c2[1], _d_c2[0]))
dir_fm_draw = np.rad2deg(np.arctan2(_d_fm[1], _d_fm[0]))
if dir_fm_draw > dir_c2_draw:
    draw_angle_arc(ax, P['IFP'], dir_c2_draw, dir_fm_draw, radius=10, color=ORG)
else:
    draw_angle_arc(ax, P['IFP'], dir_fm_draw, dir_c2_draw, radius=10, color=ORG)
mid_aux = np.deg2rad((dir_c2_draw + dir_fm_draw) / 2.0)
label_aux_pt = P['IFP'] + 14*np.array([np.cos(mid_aux), np.sin(mid_aux)])
ax.text(label_aux_pt[0], label_aux_pt[1],
        'THETAauxfm\n= %.2f deg\n(c2+Fm = 1 cuerpo)' % THETAauxfm,
        fontsize=6.5, ha='center', va='center', color=ORG,
        bbox=dict(boxstyle='round,pad=0.15', fc='white', ec=ORG, lw=0.5))

# ============================================================================
# LEVA (CAM) EN ARTICULACION IFD - reemplaza al 4B#3 del diseno original
# ============================================================================
cam_r_base = 4.0
theta_cam = np.linspace(0, 2*np.pi, 80)
r_cam = cam_r_base + 1.5*np.sin(theta_cam) + 0.8*np.cos(2*theta_cam)
r_cam = np.maximum(r_cam, cam_r_base * 0.5)
cam_x = P['IFD'][0] + r_cam * np.cos(theta_cam)
cam_y = P['IFD'][1] + r_cam * np.sin(theta_cam)
ax.fill(cam_x, cam_y, color=CAM_COLOR, alpha=0.15, zorder=6)
ax.plot(cam_x, cam_y, '-', color=CAM_COLOR, lw=2.0, zorder=7)
ax.plot(P['IFD'][0], P['IFD'][1], '+', color=CAM_COLOR, markersize=8,
        markeredgewidth=2, zorder=13)

# Etiqueta de la leva (simple, sin cuadro grande)
ax.annotate('LEVA (CAM)',
            xy=P['IFD'], xytext=(P['IFD'][0] + 12, P['IFD'][1] + 10),
            fontsize=8, color=CAM_COLOR, ha='left', va='center',
            fontweight='bold',
            arrowprops=dict(arrowstyle='->', color=CAM_COLOR, lw=1.2),
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec=CAM_COLOR, lw=0.6))

# ---- ANOTACIONES DE SOPORTE ----
ax.annotate('hsp = %g mm\ndsp = %g mm' % (hsp, dsp),
            xy=P['S1'], xytext=(P['S1'][0] - 12, P['S1'][1] + 8),
            fontsize=7, color=GRY, ha='center',
            arrowprops=dict(arrowstyle='->', color=GRY, lw=0.8),
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec=GRY, lw=0.6))

# ---- ARTICULACIONES ----
joints_main = {
    'A': ('A', -3, 4),
    'B': ('B', 2, 4),
    'MCF': ('MCF', -3, -4),
    'M4': ('M4', 2, 2.5),
    'J2': ('J2', 2, -3),
    'P': ('P', 2, 2.5),
    'S1': ('S1', -3, 3),
    'S2': ('S2', 2, 3),
    'P2': ('P2', 2, 2.5),
    'P3': ('P3', 2, 2.5),
    'IFP': ('IFP', 2, -4),
    'IFD': ('IFD', 2, -4),
    'TIP': ('TIP', 2, -3),
}
for key, (lbl, dx, dy) in joints_main.items():
    draw_joint(ax, P[key], radius=1.6)
    label_point(ax, P[key], lbl, dx=dx, dy=dy, fontsize=7, bold=True)

# ---- ANGULO theta1_inicial ----
th1_ref_deg = np.rad2deg(np.deg2rad(THETA2_REF) / reng + Theta_offset_rad) if THETA2_REF > 0 else -79.07
if th1_ref_deg < 0:
    draw_angle_arc(ax, P['A'], th1_ref_deg, 0, radius=12, color=LGR,
                   label='theta1_ini\n=%.1f deg' % th1_ref_deg, fontsize=6)
else:
    draw_angle_arc(ax, P['A'], 0, th1_ref_deg, radius=12, color=LGR,
                   label='theta1_ini\n=%.1f deg' % th1_ref_deg, fontsize=6)

# ---- LEYENDA (minimal, small) ----
legend_elements = [
    Line2D([0], [0], color=DRK, lw=6, label='Falanges'),
    Line2D([0], [0], color=BLK, lw=3.5, label='Marco fijo'),
    Line2D([0], [0], color=BLK, lw=2.0, label='Eslabones'),
    Line2D([0], [0], color=BLK, lw=1.5, ls='--', label='Dist. virtuales'),
    Line2D([0], [0], color=CAM_COLOR, lw=2.0, label='LEVA/CAM (DIP)'),
    Line2D([0], [0], color='white', marker='o', markeredgecolor=BLK,
           markerfacecolor='white', markersize=7, lw=0, label='Articulacion'),
]
ax.legend(handles=legend_elements, loc='upper left', fontsize=7.5,
          framealpha=0.9, edgecolor='#aaaaaa', fancybox=True,
          borderpad=0.4, handlelength=1.5)

ax.set_aspect('equal')
ax.grid(True, ls=':', alpha=0.3, color='#cccccc')
ax.set_title('Diagrama de Eslabones - Exoesqueleto de Dedo Indice\n'
             'Posicion de referencia: THETA2 = %.1f deg (cotas en mm)' % THETA2_REF,
             fontsize=11, fontweight='bold', color=BLK)
ax.set_xlabel('X (mm)', fontsize=9)
ax.set_ylabel('Y (mm)', fontsize=9)

plt.tight_layout()
plt.savefig('diagrams/diagrama_eslabones_formal.png', dpi=180, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()

# ===================== VERIFICACION DE LONGITUDES =====================
def dist_pts(a_, b_):
    return np.linalg.norm(P[a_] - P[b_])

checks = [
    ("|A-M4| = Link4",      dist_pts('A', 'M4'),    Link4),
    ("|M4-P| = Link3",      dist_pts('M4', 'P'),    Link3),
    ("|B-J2| = Link1",      dist_pts('B', 'J2'),    Link1),
    ("|J2-P| = Link2",      dist_pts('J2', 'P'),    Link2),
    ("|M4-S1| = Link5",     dist_pts('M4', 'S1'),   Link5),
    ("|MCF-S1| = c",        dist_pts('MCF', 'S1'),  c_val),
    ("|S1-S2| = fp-2dsp",   dist_pts('S1', 'S2'),   fp - 2*dsp),
    ("|S2-P2| = Link7",     dist_pts('S2', 'P2'),   Link7),
    ("|P-P2| = Link6",      dist_pts('P', 'P2'),    Link6),
    ("|P2-P3| = Link8",     dist_pts('P2', 'P3'),   Link8),
    ("|IFP-P3| = L10(c2)",  dist_pts('IFP', 'P3'),  Link10),
    ("|MCF-IFP| = fp",      dist_pts('MCF', 'IFP'), fp),
    ("|IFP-IFD| = fm",      dist_pts('IFP', 'IFD'), fm),
    ("|IFD-TIP| = fd",      dist_pts('IFD', 'TIP'), fd),
]
print("\n=== VERIFICACION DE LONGITUDES (mm) ===")
all_ok = True
for name, val, exp in checks:
    ok = abs(val - exp) < 0.5
    all_ok = all_ok and ok
    print(f"  [{'OK' if ok else 'XX'}] {name:30s}  calc={val:8.3f}  esperado={exp:8.3f}")
print(f"\n{'TODAS CORRECTAS' if all_ok else 'NOTA: Posiciones esquematicas (no cinematicas exactas)'}")

print(f"\nDiagrama guardado: diagrams/diagrama_eslabones_formal.png")
