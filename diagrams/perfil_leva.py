"""
Perfil de la leva (CAM) para el acoplamiento DIP polinomial.
Genera un grafico polar del perfil y exporta coordenadas a CSV para SolidWorks.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

# Parametros de diseno de la leva
r0 = 5.0             # Radio base (mm)
L_seguidor = 10.0    # Longitud del brazo seguidor (mm)
c1 = 0.020310        # Coeficiente lineal
c2 = -0.001216       # Coeficiente cuadratico

# Rango operativo
theta_min = 0.0      # rad (extension completa)
theta_max = 1.75     # rad (~100 deg, flexion maxima PIP)

# Generar perfil
N_points = 200
theta = np.linspace(theta_min, theta_max, N_points)

# Ecuacion del perfil: r(theta) = r0 + L_seguidor * (c1*theta + c2*theta^2)
r_profile = r0 + L_seguidor * (c1 * theta + c2 * theta**2)

# Coordenadas cartesianas
x_profile = r_profile * np.cos(theta)
y_profile = r_profile * np.sin(theta)

# Perfil completo (agregar la parte no operativa como circulo base)
theta_full = np.linspace(0, 2*np.pi, 500)
r_full = np.ones_like(theta_full) * r0
# Sobreescribir la parte operativa
mask_op = theta_full <= theta_max
r_full[mask_op] = r0 + L_seguidor * (c1 * theta_full[mask_op] + c2 * theta_full[mask_op]**2)

x_full = r_full * np.cos(theta_full)
y_full = r_full * np.sin(theta_full)

# --- Grafico polar ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Subplot 1: Grafico polar
ax1 = plt.subplot(121, projection='polar')
ax1.plot(theta_full, r_full, 'b-', lw=2, label='Perfil completo')
ax1.plot(theta, r_profile, 'r-', lw=3, label='Zona operativa')
ax1.fill_between(theta, r0, r_profile, alpha=0.2, color='red')
ax1.plot([0, 0], [0, r0], 'k--', lw=1, alpha=0.5)
ax1.plot([theta_max, theta_max], [0, r_profile[-1]], 'g--', lw=1.5, alpha=0.7)

# Marcar puntos clave
ax1.plot(0, r_profile[0], 'go', markersize=8, zorder=5, label=f'Inicio: r={r_profile[0]:.3f} mm')
ax1.plot(theta_max, r_profile[-1], 'rs', markersize=8, zorder=5, 
         label=f'Fin: r={r_profile[-1]:.3f} mm')

ax1.set_title('Perfil Polar de la Leva\n(Vista de planta)', fontsize=11, fontweight='bold', pad=20)
ax1.legend(loc='lower left', fontsize=8, bbox_to_anchor=(-0.1, -0.25))
ax1.set_rmax(r0 + 1.0)
ax1.set_rmin(0)

# Subplot 2: Grafico cartesiano del desplazamiento
ax2 = plt.subplot(122)
delta_r = r_profile - r0
ax2.plot(np.rad2deg(theta), delta_r, 'b-', lw=2.5)
ax2.fill_between(np.rad2deg(theta), 0, delta_r, alpha=0.2, color='blue')

ax2.axhline(y=0, color='k', lw=0.5)
ax2.set_xlabel('Angulo de entrada $\\Delta_{PIP}$ (grados)', fontsize=11)
ax2.set_ylabel('Desplazamiento radial $\\Delta r$ (mm)', fontsize=11)
ax2.set_title('Desplazamiento Radial de la Leva\nr(theta) - r0', fontsize=11, fontweight='bold')
ax2.grid(True, linestyle=':', alpha=0.5)

# Anotaciones
ax2.annotate(f'Max: {delta_r.max():.3f} mm\n@ {np.rad2deg(theta[np.argmax(delta_r)]):.0f} deg',
             xy=(np.rad2deg(theta[np.argmax(delta_r)]), delta_r.max()),
             xytext=(np.rad2deg(theta[np.argmax(delta_r)]) - 30, delta_r.max() + 0.05),
             fontsize=9, arrowprops=dict(arrowstyle='->', color='blue'))

# Info box
info_text = (
    f"Parametros de la leva:\n"
    f"  r0 = {r0:.1f} mm (radio base)\n"
    f"  L_seguidor = {L_seguidor:.1f} mm\n"
    f"  c1 = {c1:.6f}\n"
    f"  c2 = {c2:.6f}\n"
    f"  Rango: 0 a {np.rad2deg(theta_max):.0f} deg\n"
    f"  Delta_r max: {delta_r.max():.3f} mm"
)
ax2.text(0.05, 0.95, info_text, transform=ax2.transAxes, fontsize=8,
         verticalalignment='top', fontfamily='monospace',
         bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))

plt.tight_layout()
plt.savefig('diagrams/perfil_leva.png', dpi=150, bbox_inches='tight')
plt.close()
print(">> perfil_leva.png generado exitosamente")

# --- Exportar coordenadas a CSV para SolidWorks ---
# Formato: theta_rad, theta_deg, r_mm, x_mm, y_mm
output_path = 'diagrams/perfil_leva_coords.csv'
header = "theta_rad,theta_deg,r_mm,x_mm,y_mm"
data = np.column_stack([
    theta,
    np.rad2deg(theta),
    r_profile,
    x_profile,
    y_profile
])
np.savetxt(output_path, data, delimiter=',', header=header, comments='',
           fmt=['%.6f', '%.2f', '%.4f', '%.4f', '%.4f'])
print(f">> {output_path} exportado ({len(theta)} puntos)")
print(f"   Rango radial: {r_profile.min():.4f} mm a {r_profile.max():.4f} mm")
print(f"   Desplazamiento maximo: {delta_r.max():.4f} mm")
