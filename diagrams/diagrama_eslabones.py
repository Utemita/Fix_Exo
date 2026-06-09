"""
Diagrama de eslabones del mecanismo exoesqueleto de dedo.
Genera una representacion esquematica con todas las dimensiones.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, Circle

# Parametros optimizados (mm)
params = {
    'Bancada1': 50.83, 'Bancada2': 62.94,
    'Link1': 46.64, 'Link2': 67.40, 'Link3': 108.86,
    'Link4': 84.22, 'Link5': 53.41,
    'Link6': 109.19, 'Link7': 69.78, 'Link8': 66.59,
    'Link10': 54.49,
    'hsp': 56.79, 'dsp': 11.42,
    'Fp': 49.0, 'Fm': 26.0, 'Fd': 24.0
}

fig, ax = plt.subplots(1, 1, figsize=(14, 10))
ax.set_aspect('equal')

# Colores por etapa del mecanismo
COLOR_5B1 = '#2196F3'  # Azul - Mecanismo 5 barras #1
COLOR_4B1 = '#4CAF50'  # Verde - Mecanismo 4 barras #1
COLOR_5B2 = '#FF9800'  # Naranja - Mecanismo 5 barras #2
COLOR_4B2 = '#9C27B0'  # Purpura - Mecanismo 4 barras #2
COLOR_FAL = '#F44336'  # Rojo - Falanges
COLOR_CAM = '#FFD700'  # Dorado - Leva/CAM
COLOR_BASE = '#607D8B' # Gris - Bancada

# --- Posiciones esquematicas (representacion topologica, no exacta) ---
# Bancada (base fija)
base_x, base_y = 0, 0
bancada1_end = (params['Bancada1'], 0)

# Mecanismo 5B#1 (esquematico)
theta1_demo = np.deg2rad(45)
theta2_demo = np.deg2rad(60)

# Pivote Link1 (entrada motor)
p_link1_start = (0, 0)
p_link1_end = (params['Link1'] * np.cos(theta1_demo),
               params['Link1'] * np.sin(theta1_demo))

# Pivote Link4 (entrada engranaje)
p_link4_start = (0, 0)
p_link4_end = (params['Link4'] * np.cos(theta2_demo),
               params['Link4'] * np.sin(theta2_demo))

# Punto P (salida 5B#1) - posicion esquematica
p_point = (params['Link3'] * np.cos(np.deg2rad(70)) * 0.5,
           params['Link3'] * np.sin(np.deg2rad(70)) * 0.5)

# --- Dibujar esquema topologico simplificado ---

# Posiciones para el esquema de bloques
y_top = 120
y_mid = 60
y_bot = 0

# Bancada
ax.plot([0, params['Bancada1']], [0, 0], 'k-', lw=4, zorder=5)
ax.plot([0, 0], [0, -params['Bancada2']*0.5], 'k-', lw=4, zorder=5)

# Marcas de fijacion (ground)
for x in np.linspace(0, params['Bancada1'], 6):
    ax.plot([x, x-3], [0, -5], 'k-', lw=1)
for y in np.linspace(0, -params['Bancada2']*0.5, 4):
    ax.plot([0, -5], [y, y-3], 'k-', lw=1)

# --- Etapa 1: Motor y Engranaje ---
motor_x, motor_y = -30, 30
ax.add_patch(plt.Circle((motor_x, motor_y), 12, fill=True, 
             facecolor='#BDBDBD', edgecolor='k', lw=2))
ax.text(motor_x, motor_y, 'M', ha='center', va='center', fontsize=10, fontweight='bold')
ax.annotate('', xy=(0, 15), xytext=(motor_x + 12, motor_y - 5),
            arrowprops=dict(arrowstyle='->', lw=2))
ax.text(motor_x + 20, motor_y + 5, f'Gear\n{2.93:.2f}:1', fontsize=8, ha='center')

# --- Etapa 2: 5 Barras #1 ---
# Link1
l1_end = (params['Link1'] * np.cos(np.deg2rad(50)),
          params['Link1'] * np.sin(np.deg2rad(50)))
ax.plot([0, l1_end[0]], [0, l1_end[1]], '-', color=COLOR_5B1, lw=3, label='5B#1')
ax.text(l1_end[0]/2 - 5, l1_end[1]/2 + 3, f'L1\n{params["Link1"]:.1f}', fontsize=7, 
        color=COLOR_5B1, ha='center')

# Link4
l4_end = (params['Link4'] * np.cos(np.deg2rad(35)),
          params['Link4'] * np.sin(np.deg2rad(35)))
ax.plot([0, l4_end[0]], [0, l4_end[1]], '-', color=COLOR_5B1, lw=3)
ax.text(l4_end[0]/2 + 5, l4_end[1]/2 - 5, f'L4\n{params["Link4"]:.1f}', fontsize=7,
        color=COLOR_5B1, ha='center')

# Link3 (desde medio de bancada)
mid_banc = (params['Bancada1']/2, 0)
p_5b = (55, 75)
ax.plot([mid_banc[0], p_5b[0]], [mid_banc[1], p_5b[1]], '-', color=COLOR_5B1, lw=3)
ax.text((mid_banc[0]+p_5b[0])/2 + 8, (mid_banc[1]+p_5b[1])/2, f'L3\n{params["Link3"]:.1f}',
        fontsize=7, color=COLOR_5B1, ha='center')

# Link2
ax.plot([l1_end[0], p_5b[0]], [l1_end[1], p_5b[1]], '-', color=COLOR_5B1, lw=3)
ax.text((l1_end[0]+p_5b[0])/2 - 8, (l1_end[1]+p_5b[1])/2, f'L2\n{params["Link2"]:.1f}',
        fontsize=7, color=COLOR_5B1, ha='center')

# --- Etapa 3: 4 Barras #1 ---
# Link5 desde Link4 end
l5_end = (l4_end[0] + params['Link5'] * np.cos(np.deg2rad(80)),
          l4_end[1] + params['Link5'] * np.sin(np.deg2rad(80)))
ax.plot([l4_end[0], l5_end[0]], [l4_end[1], l5_end[1]], '-', color=COLOR_4B1, lw=3, label='4B#1')
ax.text((l4_end[0]+l5_end[0])/2 + 5, (l4_end[1]+l5_end[1])/2, f'L5\n{params["Link5"]:.1f}',
        fontsize=7, color=COLOR_4B1, ha='center')

# Falange proximal (salida)
fp_start = l5_end
fp_angle = np.deg2rad(20)
fp_end = (fp_start[0] + params['Fp'] * np.cos(fp_angle),
          fp_start[1] + params['Fp'] * np.sin(fp_angle))
ax.plot([fp_start[0], fp_end[0]], [fp_start[1], fp_end[1]], '-', color=COLOR_FAL, lw=5, 
        label='Falanges', alpha=0.8)
ax.text((fp_start[0]+fp_end[0])/2, (fp_start[1]+fp_end[1])/2 - 8, 
        f'Fp = {params["Fp"]:.0f} mm', fontsize=8, color=COLOR_FAL, ha='center', fontweight='bold')

# IFP joint marker
ax.add_patch(plt.Circle(fp_end, 3, fill=True, facecolor=COLOR_CAM, edgecolor='k', lw=2, zorder=10))
ax.text(fp_end[0], fp_end[1] + 8, 'IFP', fontsize=9, ha='center', fontweight='bold')

# --- Etapa 4: 5 Barras #2 + 4 Barras #2 ---
fm_angle = np.deg2rad(40)
fm_end = (fp_end[0] + params['Fm'] * np.cos(fm_angle),
          fp_end[1] + params['Fm'] * np.sin(fm_angle))
ax.plot([fp_end[0], fm_end[0]], [fp_end[1], fm_end[1]], '-', color=COLOR_FAL, lw=5, alpha=0.8)
ax.text((fp_end[0]+fm_end[0])/2 + 5, (fp_end[1]+fm_end[1])/2 - 6,
        f'Fm = {params["Fm"]:.0f} mm', fontsize=8, color=COLOR_FAL, ha='center', fontweight='bold')

# Links del 5B#2 (esquematico)
s2_start = (fp_start[0] + 15, fp_start[1] + 20)
ax.plot([s2_start[0], fp_end[0] - 10], [s2_start[1], fp_end[1] + 15], '--', 
        color=COLOR_5B2, lw=2, label='5B#2')
ax.text(s2_start[0] + 15, s2_start[1] + 10, f'L6={params["Link6"]:.1f}\nL7={params["Link7"]:.1f}',
        fontsize=7, color=COLOR_5B2, ha='center')

# Links del 4B#2 (esquematico)
ax.plot([fp_end[0] - 5, fm_end[0] - 5], [fp_end[1] + 12, fm_end[1] + 5], '--', 
        color=COLOR_4B2, lw=2, label='4B#2')
ax.text(fp_end[0] + 15, fp_end[1] + 20, f'L8={params["Link8"]:.1f}\nL10={params["Link10"]:.1f}',
        fontsize=7, color=COLOR_4B2, ha='center')

# IFD joint marker
ax.add_patch(plt.Circle(fm_end, 2.5, fill=True, facecolor='white', edgecolor='k', lw=2, zorder=10))
ax.text(fm_end[0] + 5, fm_end[1] + 5, 'IFD', fontsize=9, ha='center', fontweight='bold')

# --- CAM (Leva) en IFP ---
cam_radius = 8
theta_cam = np.linspace(0, 2*np.pi, 50)
cam_x = fp_end[0] + cam_radius * np.cos(theta_cam)
cam_y = fp_end[1] + cam_radius * np.sin(theta_cam)
ax.plot(cam_x, cam_y, '-', color=COLOR_CAM, lw=2.5, label='CAM (Leva)')
ax.text(fp_end[0], fp_end[1] - 15, 'LEVA', fontsize=8, ha='center', 
        color=COLOR_CAM, fontweight='bold')

# Falange distal
fd_angle = np.deg2rad(55)
fd_end = (fm_end[0] + params['Fd'] * np.cos(fd_angle),
          fm_end[1] + params['Fd'] * np.sin(fd_angle))
ax.plot([fm_end[0], fd_end[0]], [fm_end[1], fd_end[1]], '-', color=COLOR_FAL, lw=5, alpha=0.8)
ax.text((fm_end[0]+fd_end[0])/2 + 5, (fm_end[1]+fd_end[1])/2 - 6,
        f'Fd = {params["Fd"]:.0f} mm', fontsize=8, color=COLOR_FAL, ha='center', fontweight='bold')

# Punta del dedo
ax.plot(fd_end[0], fd_end[1], 'k^', markersize=10, zorder=10)
ax.text(fd_end[0] + 5, fd_end[1] + 3, 'Punta', fontsize=9, fontweight='bold')

# --- Pivotes (juntas de revolucion) ---
joint_positions = [
    (0, 0), l1_end, l4_end, mid_banc, p_5b, l5_end, fp_start, fp_end, fm_end
]
for jx, jy in joint_positions:
    ax.add_patch(plt.Circle((jx, jy), 2, fill=True, facecolor='white', 
                 edgecolor='k', lw=1.5, zorder=8))

# --- Informacion de montaje ---
info_text = (
    f"Parametros de Montaje:\n"
    f"  Rotacion: -78.62 deg\n"
    f"  Traslacion: (66.92, -12.62) mm\n"
    f"  Gear ratio: 2.93:1\n"
    f"  Theta offset: -79.07 deg"
)
ax.text(0.02, 0.02, info_text, transform=ax.transAxes, fontsize=8,
        verticalalignment='bottom', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

# --- Topologia ---
topo_text = (
    "Topologia:\n"
    "Motor -> Engranaje -> 5B#1 + 4B#1 -> Fp\n"
    "                      5B#2 + 4B#2 -> Fm\n"
    "                      CAM (polinomio) -> Fd"
)
ax.text(0.98, 0.02, topo_text, transform=ax.transAxes, fontsize=8,
        verticalalignment='bottom', horizontalalignment='right', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

# --- Bancada info ---
ax.text(params['Bancada1']/2, -12, f'Bancada1 = {params["Bancada1"]:.1f} mm', 
        fontsize=8, ha='center', color=COLOR_BASE)
ax.text(-8, -params['Bancada2']*0.25, f'Bancada2\n{params["Bancada2"]:.1f} mm', 
        fontsize=7, ha='center', color=COLOR_BASE, rotation=90)

# --- Soporte proximal ---
ax.text(l4_end[0] + 20, l4_end[1] - 15, f'hsp={params["hsp"]:.1f}\ndsp={params["dsp"]:.1f}',
        fontsize=7, ha='center', color='#795548')

ax.set_xlim(-60, 200)
ax.set_ylim(-40, 160)
ax.set_xlabel('X (mm)', fontsize=11)
ax.set_ylabel('Y (mm)', fontsize=11)
ax.set_title('Diagrama de Eslabones - Exoesqueleto de Dedo\n(Acoplamiento DIP Variable con Leva)',
             fontsize=13, fontweight='bold')
ax.legend(loc='upper left', fontsize=9)
ax.grid(True, linestyle=':', alpha=0.3)

plt.tight_layout()
plt.savefig('diagrams/diagrama_eslabones.png', dpi=150, bbox_inches='tight')
plt.close()
print(">> diagrama_eslabones.png generado exitosamente")
