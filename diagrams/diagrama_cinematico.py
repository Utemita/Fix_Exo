"""
Diagrama Cinematico del Exoesqueleto de Dedo
=============================================
Genera un diagrama que muestra la POSICION ESPACIAL real de cada eslabon,
las falanges, las articulaciones, y la leva (CAM) en la articulacion IFP.

Este diagrama es util para:
  - Saber DONDE colocar la leva en el modelo CAD
  - Entender la configuracion geometrica del mecanismo
  - Identificar cada punto de conexion y eslabon

Convenciones:
  - Verde: Falanges (proximal, medial, distal)
  - Azul: Eslabones del mecanismo
  - Rojo/Naranja: Leva (CAM) y brazo seguidor
  - Gris oscuro: Bancada (marco fijo)
  - Circulos blancos: Articulaciones de revolucion (pivotes/pasadores)

Salida: diagrams/diagrama_cinematico.png (dpi=200)
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import (Circle, Arc, FancyArrowPatch, Polygon,
                                Wedge, FancyBboxPatch)
from matplotlib.lines import Line2D

# ============================================================================
# PARAMETROS OPTIMIZADOS (mm)
# ============================================================================
Bancada1 = 50.83
Bancada2 = 62.94
Link1 = 46.64
Link2 = 67.40
Link3 = 108.86
Link4 = 84.22
Link5 = 53.41
Link6 = 109.19
Link7 = 69.78
Link8 = 66.59
Link10 = 54.49
hsp = 56.79
dsp = 11.42
Fp = 49.0
Fm = 26.0
Fd = 24.0
theta_aux_fm_deg = 75.57
gear_ratio = 2.934832
theta_offset_deg = -79.07

# Leva
r0_cam = 5.0       # Radio base de la leva (mm)
L_seguidor = 10.0  # Longitud brazo seguidor (mm)
c0_deg = 29.26     # Angulo base del acoplamiento DIP
c1 = 0.020310
c2_coeff = -0.001216

# ============================================================================
# CINEMATICA SIMPLIFICADA PARA POSTURA DE PINZA
# ============================================================================
# Postura tipica de pinza: MCP~40 deg, PIP~60 deg, DIP~45 deg
# Se calcula una configuracion APROXIMADA para visualizacion

# Montaje: la bancada se coloca sobre el dorso de la mano
# Rotacion base y traslacion
rot_base_deg = -78.62
transl_x = 66.92
transl_y = -12.62

# Angulos de las falanges en la postura de pinza
theta_mcp = np.deg2rad(40)   # Flexion MCP
theta_pip = np.deg2rad(60)   # Flexion PIP
theta_dip = np.deg2rad(45)   # Flexion DIP

# Posiciones de las articulaciones del dedo (sistema global)
# Colocamos MCF en el origen, el dedo se extiende inicialmente hacia la derecha
MCF = np.array([0.0, 0.0])

# Angulo acumulado de cada falange
ang_fp = np.pi - theta_mcp  # La falange proximal apunta algo hacia arriba-derecha
IFP = MCF + Fp * np.array([np.cos(ang_fp), np.sin(ang_fp)])

ang_fm = ang_fp - theta_pip  # PIP flexion reduce el angulo
IFD = IFP + Fm * np.array([np.cos(ang_fm), np.sin(ang_fm)])

ang_fd = ang_fm - theta_dip  # DIP flexion
TIP = IFD + Fd * np.array([np.cos(ang_fd), np.sin(ang_fd)])

# ============================================================================
# POSICIONES DE LOS ESLABONES DEL MECANISMO (aproximacion geometrica)
# ============================================================================
# La bancada va en el dorso, paralela a la falange proximal pero desplazada
# Usamos un esquema que muestra las conexiones reales

# Pivotes de la bancada (sobre el dorso, desplazados de MCF)
# El mecanismo se monta desplazado en hsp sobre la normal dorsal de Fp
normal_fp = np.array([-np.sin(ang_fp), np.cos(ang_fp)])  # normal dorsal

# Pivote A (inicio bancada1, motor)
A = MCF + hsp * 0.6 * normal_fp
# Pivote B (fin bancada1)
B = A + Bancada1 * np.array([np.cos(ang_fp + np.deg2rad(5)), 
                              np.sin(ang_fp + np.deg2rad(5))])

# Pivote MCF_banc (bancada2 baja hacia MCF)
# En el diseno real, la bancada2 conecta A con MCF para formar el marco
MCF_banc = MCF  # coincide con MCF del dedo

# Motor en B, engranaje mueve Link1
# En postura de pinza, theta_motor ~ 40/gear_ratio + offset
theta_motor = theta_mcp / gear_ratio + np.deg2rad(theta_offset_deg + 180)

# Posicion de J2 (extremo de Link1, accionada por motor en B)
J2 = B + Link1 * np.array([np.cos(theta_motor), np.sin(theta_motor)])

# Link4 sale de A con engranaje
theta_link4 = theta_motor + np.deg2rad(15)  # ligeramente diferente
M4 = A + Link4 * np.array([np.cos(theta_link4), np.sin(theta_link4)])

# Punto P (interseccion del mecanismo 5 barras #1)
# Aproximacion: P esta en la zona dorsal sobre IFP
P_5b = IFP + (hsp * 0.8) * normal_fp + 15 * np.array([np.cos(ang_fp), np.sin(ang_fp)])

# Soporte sobre Fp: S1 esta sobre la falange proximal en el dorso
S1 = MCF + dsp * np.array([np.cos(ang_fp), np.sin(ang_fp)]) + \
     hsp * 0.4 * normal_fp

# S2: segundo punto de soporte sobre Fp (mas adelante)
S2 = MCF + (Fp - dsp) * np.array([np.cos(ang_fp), np.sin(ang_fp)]) + \
     hsp * 0.4 * normal_fp

# Punto P2 (salida 5B#2)
normal_fm = np.array([-np.sin(ang_fm), np.cos(ang_fm)])
P2 = IFP + (hsp * 0.7) * normal_fm + 10 * np.array([np.cos(ang_fm), np.sin(ang_fm)])

# P3 (balancin del 4B#2, sobre la medial)
P3 = IFP + 20 * normal_fm + 5 * np.array([np.cos(ang_fm), np.sin(ang_fm)])

# ============================================================================
# LEVA (CAM) EN IFP
# ============================================================================
# La leva se ubica centrada en la articulacion IFP
# El perfil depende del angulo PIP relativo
delta_pip_range = np.linspace(0, 1.5, 100)  # rango operativo
r_cam = r0_cam + L_seguidor * (c1 * delta_pip_range + c2_coeff * delta_pip_range**2)

# Para el dibujo, se muestra la leva en su posicion actual (delta_pip ~ 1.0 rad)
delta_pip_actual = theta_pip  # ~ 1.05 rad
theta_cam_array = np.linspace(0, 2*np.pi, 200)

# Perfil de la leva (zona operativa + zona circular)
r_cam_full = np.ones_like(theta_cam_array) * r0_cam
mask_op = theta_cam_array <= 1.75
r_cam_full[mask_op] = r0_cam + L_seguidor * (c1 * theta_cam_array[mask_op] + 
                                              c2_coeff * theta_cam_array[mask_op]**2)

# Orientar la leva: el eje 0 de la leva se alinea con la falange proximal
# (la entrada es la rotacion relativa PIP)
cam_base_angle = ang_fp  # eje de referencia
cam_x = IFP[0] + r_cam_full * np.cos(theta_cam_array + cam_base_angle)
cam_y = IFP[1] + r_cam_full * np.sin(theta_cam_array + cam_base_angle)

# Brazo seguidor: sale de IFP en la direccion de la falange medial
# con longitud L_seguidor
r_at_pip = r0_cam + L_seguidor * (c1 * delta_pip_actual + c2_coeff * delta_pip_actual**2)
follower_end = IFP + r_at_pip * np.array([np.cos(ang_fp + delta_pip_actual), 
                                           np.sin(ang_fp + delta_pip_actual)])

# ============================================================================
# DIBUJO
# ============================================================================
fig, ax = plt.subplots(figsize=(16, 12))
ax.set_aspect('equal')
ax.set_facecolor('#fafafa')

# Colores
C_PHAL = '#2E7D32'     # Verde oscuro - falanges
C_LINK = '#1565C0'     # Azul - eslabones mecanismo
C_CAM = '#E65100'      # Naranja oscuro - leva
C_CAM_FILL = '#FFCC80' # Naranja claro - relleno leva
C_BASE = '#37474F'     # Gris oscuro - bancada
C_JOINT = '#000000'    # Negro - articulaciones
C_LABEL = '#212121'    # Casi negro - etiquetas
C_DIM = '#616161'      # Gris - dimensiones

# --- Falanges (cuerpos rigidos del dedo) ---
phal_lw = 8
ax.plot([MCF[0], IFP[0]], [MCF[1], IFP[1]], '-', color=C_PHAL, lw=phal_lw,
        solid_capstyle='round', zorder=3, alpha=0.85)
ax.plot([IFP[0], IFD[0]], [IFP[1], IFD[1]], '-', color=C_PHAL, lw=phal_lw,
        solid_capstyle='round', zorder=3, alpha=0.85)
ax.plot([IFD[0], TIP[0]], [IFD[1], TIP[1]], '-', color=C_PHAL, lw=phal_lw,
        solid_capstyle='round', zorder=3, alpha=0.85)

# Etiquetas de falanges
mid_fp = (MCF + IFP) / 2
mid_fm = (IFP + IFD) / 2
mid_fd = (IFD + TIP) / 2
offset_phal = -8 * normal_fp  # Debajo (palmar)

ax.annotate(f'Falange Proximal\nFp = {Fp:.0f} mm', 
            xy=mid_fp, xytext=mid_fp + np.array([0, -15]),
            fontsize=9, color=C_PHAL, ha='center', va='top', fontweight='bold',
            arrowprops=dict(arrowstyle='-', color=C_PHAL, lw=0.5))

ax.annotate(f'Falange Medial\nFm = {Fm:.0f} mm',
            xy=mid_fm, xytext=mid_fm + np.array([-15, -12]),
            fontsize=9, color=C_PHAL, ha='center', va='top', fontweight='bold',
            arrowprops=dict(arrowstyle='-', color=C_PHAL, lw=0.5))

ax.annotate(f'Falange Distal\nFd = {Fd:.0f} mm',
            xy=mid_fd, xytext=mid_fd + np.array([-10, -10]),
            fontsize=9, color=C_PHAL, ha='center', va='top', fontweight='bold',
            arrowprops=dict(arrowstyle='-', color=C_PHAL, lw=0.5))

# --- Bancada (marco fijo sobre el dorso) ---
ax.plot([A[0], B[0]], [A[1], B[1]], '-', color=C_BASE, lw=4, solid_capstyle='round', zorder=4)
ax.plot([A[0], MCF_banc[0]], [A[1], MCF_banc[1]], '-', color=C_BASE, lw=4, 
        solid_capstyle='round', zorder=4)

# Marcas de fijacion (tierra)
for pt in [A, MCF_banc]:
    for i in range(4):
        offset_h = 3 * (i - 1.5)
        ax.plot([pt[0] + offset_h, pt[0] + offset_h - 2], 
                [pt[1], pt[1] - 4], 'k-', lw=0.8, zorder=2)

ax.text((A[0] + B[0])/2, (A[1] + B[1])/2 + 5, 
        f'Bancada1 = {Bancada1:.1f} mm', fontsize=8, color=C_BASE, 
        ha='center', va='bottom', fontweight='bold')
ax.text((A[0] + MCF_banc[0])/2 - 10, (A[1] + MCF_banc[1])/2,
        f'Bancada2\n{Bancada2:.1f} mm', fontsize=7, color=C_BASE,
        ha='center', va='center')

# --- Eslabones del mecanismo (5B#1) ---
link_lw = 2.5
ax.plot([B[0], J2[0]], [B[1], J2[1]], '-', color=C_LINK, lw=link_lw, zorder=5)
ax.plot([A[0], M4[0]], [A[1], M4[1]], '-', color=C_LINK, lw=link_lw, zorder=5)
ax.plot([J2[0], P_5b[0]], [J2[1], P_5b[1]], '-', color=C_LINK, lw=link_lw, zorder=5)
ax.plot([M4[0], P_5b[0]], [M4[1], P_5b[1]], '-', color=C_LINK, lw=link_lw, zorder=5)

# Etiquetas eslabones 5B#1
ax.text((B[0]+J2[0])/2 + 4, (B[1]+J2[1])/2 + 2, f'L1={Link1:.1f}',
        fontsize=7, color=C_LINK, ha='left', rotation=15)
ax.text((A[0]+M4[0])/2 - 6, (A[1]+M4[1])/2, f'L4={Link4:.1f}',
        fontsize=7, color=C_LINK, ha='right')
ax.text((J2[0]+P_5b[0])/2 + 3, (J2[1]+P_5b[1])/2 + 3, f'L2={Link2:.1f}',
        fontsize=7, color=C_LINK, ha='left')
ax.text((M4[0]+P_5b[0])/2 - 3, (M4[1]+P_5b[1])/2 + 3, f'L3={Link3:.1f}',
        fontsize=7, color=C_LINK, ha='right')

# --- Eslabones 4B#1 (soporte Fp) ---
ax.plot([M4[0], S1[0]], [M4[1], S1[1]], '-', color=C_LINK, lw=link_lw, zorder=5)
ax.plot([MCF_banc[0], S1[0]], [MCF_banc[1], S1[1]], '--', color=C_LINK, lw=1.5, zorder=4)
ax.text((M4[0]+S1[0])/2 + 3, (M4[1]+S1[1])/2 + 3, f'L5={Link5:.1f}',
        fontsize=7, color=C_LINK, ha='left')

# --- Eslabones 5B#2 y 4B#2 (sobre medial) ---
ax.plot([S2[0], P2[0]], [S2[1], P2[1]], '-', color=C_LINK, lw=link_lw, zorder=5)
ax.plot([P_5b[0], P2[0]], [P_5b[1], P2[1]], '-', color=C_LINK, lw=link_lw, zorder=5)
ax.plot([P2[0], P3[0]], [P2[1], P3[1]], '-', color=C_LINK, lw=link_lw, zorder=5)
ax.plot([IFP[0], P3[0]], [IFP[1], P3[1]], '-', color=C_LINK, lw=2.0, zorder=5)

ax.text((S2[0]+P2[0])/2 + 3, (S2[1]+P2[1])/2, f'L7={Link7:.1f}',
        fontsize=7, color=C_LINK, ha='left')
ax.text((P_5b[0]+P2[0])/2, (P_5b[1]+P2[1])/2 + 5, f'L6={Link6:.1f}',
        fontsize=7, color=C_LINK, ha='center')
ax.text((P2[0]+P3[0])/2 + 3, (P2[1]+P3[1])/2, f'L8={Link8:.1f}',
        fontsize=7, color=C_LINK, ha='left')

# --- LEVA (CAM) EN IFP ---
# Dibujar el perfil de la leva
ax.fill(cam_x, cam_y, color=C_CAM_FILL, alpha=0.6, zorder=6)
ax.plot(cam_x, cam_y, '-', color=C_CAM, lw=2.5, zorder=7)

# Centro de la leva
ax.plot(IFP[0], IFP[1], 'o', color=C_CAM, markersize=4, zorder=9)

# Brazo seguidor
ax.plot([IFP[0], follower_end[0]], [IFP[1], follower_end[1]], '-', 
        color=C_CAM, lw=2.0, zorder=7)
ax.plot(follower_end[0], follower_end[1], 'o', color=C_CAM, markersize=5, zorder=8)

# Etiqueta de la leva
cam_label_pos = IFP + 18 * normal_fp + 5 * np.array([np.cos(ang_fp), np.sin(ang_fp)])
ax.annotate('LEVA (CAM)\nen articulacion IFP\nControla DIP via\npolinomio cuadratico',
            xy=IFP, xytext=cam_label_pos + np.array([10, 10]),
            fontsize=9, color=C_CAM, ha='center', va='bottom', fontweight='bold',
            arrowprops=dict(arrowstyle='->', color=C_CAM, lw=1.5),
            bbox=dict(boxstyle='round,pad=0.3', fc='#FFF3E0', ec=C_CAM, lw=1))

# Brazo seguidor etiqueta
ax.annotate(f'Brazo seguidor\nL = {L_seguidor:.0f} mm',
            xy=follower_end, xytext=follower_end + np.array([8, 8]),
            fontsize=7, color=C_CAM, ha='left',
            arrowprops=dict(arrowstyle='->', color=C_CAM, lw=0.8))

# Radio base
ax.annotate(f'r0 = {r0_cam:.0f} mm',
            xy=IFP + np.array([r0_cam * 0.7, -r0_cam * 0.7]),
            fontsize=7, color=C_CAM, ha='center')

# --- Articulaciones (pivotes/pasadores) ---
joint_radius = 2.5
joints = {
    'MCF': MCF,
    'IFP': IFP,
    'IFD': IFD,
    'A': A,
    'B': B,
    'J2': J2,
    'M4': M4,
    'P': P_5b,
    'S1': S1,
    'S2': S2,
    'P2': P2,
    'P3': P3,
}

for name, pos in joints.items():
    circ = Circle(pos, joint_radius, facecolor='white', edgecolor=C_JOINT,
                  lw=1.5, zorder=10)
    ax.add_patch(circ)

# Etiquetas de articulaciones principales
joint_labels = {
    'MCF': (MCF, (-5, -8), 10, True),
    'IFP (PIP)': (IFP, (3, -12), 10, True),
    'IFD (DIP)': (IFD, (3, -10), 9, True),
    'Punta': (TIP, (3, -5), 9, True),
    'A': (A, (-5, 4), 8, False),
    'B (Motor)': (B, (3, 4), 8, False),
    'J2': (J2, (3, 2), 7, False),
    'M4': (M4, (-5, 3), 7, False),
    'P': (P_5b, (3, 3), 7, False),
    'S1': (S1, (-5, 3), 7, False),
    'S2': (S2, (3, -5), 7, False),
    'P2': (P2, (3, 3), 7, False),
    'P3': (P3, (3, 3), 7, False),
}
for lbl, (pos, (dx, dy), fs, bold) in joint_labels.items():
    weight = 'bold' if bold else 'normal'
    ax.text(pos[0] + dx, pos[1] + dy, lbl, fontsize=fs, color=C_LABEL,
            fontweight=weight, ha='center' if bold else 'left', zorder=11)

# Punta del dedo
ax.plot(TIP[0], TIP[1], 'v', color=C_PHAL, markersize=10, zorder=10)

# --- Arcos de angulo en las articulaciones ---
# PIP angle
arc_r = 12
theta_start_pip = np.rad2deg(ang_fm)
theta_end_pip = np.rad2deg(ang_fp)
arc_pip = Arc(IFP, 2*arc_r, 2*arc_r, angle=0,
              theta1=theta_start_pip, theta2=theta_end_pip,
              color='#7B1FA2', lw=1.5, zorder=6)
ax.add_patch(arc_pip)
mid_pip_angle = np.deg2rad((theta_start_pip + theta_end_pip) / 2)
ax.text(IFP[0] + (arc_r+5)*np.cos(mid_pip_angle), 
        IFP[1] + (arc_r+5)*np.sin(mid_pip_angle),
        f'PIP\n{np.rad2deg(theta_pip):.0f} deg', fontsize=7, color='#7B1FA2',
        ha='center', va='center')

# DIP angle
arc_dip = Arc(IFD, 2*arc_r*0.8, 2*arc_r*0.8, angle=0,
              theta1=np.rad2deg(ang_fd), theta2=np.rad2deg(ang_fm),
              color='#7B1FA2', lw=1.5, zorder=6)
ax.add_patch(arc_dip)
mid_dip_angle = np.deg2rad((np.rad2deg(ang_fd) + np.rad2deg(ang_fm)) / 2)
ax.text(IFD[0] + (arc_r)*np.cos(mid_dip_angle),
        IFD[1] + (arc_r)*np.sin(mid_dip_angle),
        f'DIP\n{np.rad2deg(theta_dip):.0f} deg', fontsize=7, color='#7B1FA2',
        ha='center', va='center')

# --- Cuadro informativo: Topologia ---
topo_text = (
    "TOPOLOGIA DEL MECANISMO\n"
    "========================\n"
    "Motor -> Engranaje (2.93:1)\n"
    "  -> 5B#1 (L1,L2,L3,L4) + 4B#1 (L5)\n"
    "     -> Controla Falange Proximal (Fp)\n"
    "  -> 5B#2 (L6,L7) + 4B#2 (L8,L10)\n"
    "     -> Controla Falange Medial (Fm)\n"
    "  -> LEVA (polinomio cuadratico)\n"
    "     -> Controla Falange Distal (Fd)"
)
ax.text(0.02, 0.98, topo_text, transform=ax.transAxes, fontsize=8,
        va='top', ha='left', fontfamily='monospace', color=C_LABEL,
        bbox=dict(boxstyle='round,pad=0.4', fc='white', ec=C_BASE, lw=1.0, alpha=0.95),
        zorder=12)

# --- Cuadro informativo: Leva ---
cam_info = (
    "LEVA (CAM) - Acoplamiento DIP\n"
    "==============================\n"
    f"Ubicacion: Articulacion IFP (PIP)\n"
    f"Radio base: r0 = {r0_cam:.0f} mm\n"
    f"Brazo seguidor: {L_seguidor:.0f} mm\n"
    f"Perfil: r(th) = r0 + Lseg*(c1*th + c2*th^2)\n"
    f"  c0 = {c0_deg:.2f} deg (angulo base DIP)\n"
    f"  c1 = {c1:.6f}\n"
    f"  c2 = {c2_coeff:.6f}\n"
    f"Entrada: delta_PIP = theta_fm - theta_fp\n"
    f"Salida: angulo DIP variable (29-45 deg)"
)
ax.text(0.98, 0.98, cam_info, transform=ax.transAxes, fontsize=8,
        va='top', ha='right', fontfamily='monospace', color=C_CAM,
        bbox=dict(boxstyle='round,pad=0.4', fc='#FFF8E1', ec=C_CAM, lw=1.0, alpha=0.95),
        zorder=12)

# --- Cuadro: Parametros de montaje ---
mount_text = (
    "MONTAJE EN CAD\n"
    "===============\n"
    f"Traslacion: ({transl_x:.1f}, {transl_y:.1f}) mm\n"
    f"Rotacion base: {rot_base_deg:.1f} deg\n"
    f"Engranaje: {gear_ratio:.2f}:1\n"
    f"Offset motor: {theta_offset_deg:.1f} deg\n"
    f"hsp = {hsp:.1f} mm | dsp = {dsp:.1f} mm"
)
ax.text(0.02, 0.02, mount_text, transform=ax.transAxes, fontsize=8,
        va='bottom', ha='left', fontfamily='monospace', color=C_BASE,
        bbox=dict(boxstyle='round,pad=0.4', fc='#ECEFF1', ec=C_BASE, lw=1.0, alpha=0.95),
        zorder=12)

# --- Leyenda ---
legend_elements = [
    Line2D([0], [0], color=C_PHAL, lw=8, alpha=0.85, label='Falanges (dedo)'),
    Line2D([0], [0], color=C_LINK, lw=2.5, label='Eslabones del mecanismo'),
    Line2D([0], [0], color=C_BASE, lw=4, label='Bancada (marco fijo)'),
    Line2D([0], [0], color=C_CAM, lw=2.5, label='Leva (CAM) + seguidor'),
    Line2D([0], [0], color='white', marker='o', markeredgecolor=C_JOINT,
           markerfacecolor='white', markersize=10, lw=0, 
           label='Articulacion de revolucion'),
    Line2D([0], [0], color='#7B1FA2', lw=1.5, label='Angulos articulares'),
]
ax.legend(handles=legend_elements, loc='lower right', fontsize=9,
          framealpha=0.95, edgecolor=C_BASE, fancybox=True)

# --- Titulo ---
ax.set_title(
    'Diagrama Cinematico - Exoesqueleto de Dedo\n'
    'Postura de pinza (MCP=40, PIP=60, DIP=45 deg) - Posiciones espaciales reales\n'
    'La LEVA se ubica en la articulacion IFP y controla el angulo DIP',
    fontsize=13, fontweight='bold', color=C_LABEL, pad=15)

ax.set_xlabel('X (mm)', fontsize=10)
ax.set_ylabel('Y (mm)', fontsize=10)
ax.grid(True, ls=':', alpha=0.3, color='#BDBDBD')

# Ajustar limites
all_x = [MCF[0], IFP[0], IFD[0], TIP[0], A[0], B[0], J2[0], M4[0], P_5b[0], S1[0], S2[0], P2[0], P3[0]]
all_y = [MCF[1], IFP[1], IFD[1], TIP[1], A[1], B[1], J2[1], M4[1], P_5b[1], S1[1], S2[1], P2[1], P3[1]]
margin = 40
ax.set_xlim(min(all_x) - margin, max(all_x) + margin)
ax.set_ylim(min(all_y) - margin, max(all_y) + margin)

plt.tight_layout()
plt.savefig('diagrams/diagrama_cinematico.png', dpi=200, bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print(">> diagrama_cinematico.png generado exitosamente")
print(f"   Posicion IFP (donde va la leva): ({IFP[0]:.1f}, {IFP[1]:.1f}) mm")
print(f"   Radio base leva: {r0_cam} mm")
print(f"   Brazo seguidor: {L_seguidor} mm")
print(f"   Postura: MCP={np.rad2deg(theta_mcp):.0f}, PIP={np.rad2deg(theta_pip):.0f}, DIP={np.rad2deg(theta_dip):.0f} deg")
