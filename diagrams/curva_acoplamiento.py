"""
Curva de acoplamiento polinomial DIP-PIP.
Muestra como theta_aux_fd varia con la flexion relativa PIP (delta_pip).
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Coeficientes optimizados
c0 = 0.510727   # rad (29.26 deg)
c1 = 0.020310
c2 = -0.001216

# Valor constante original (exo_18)
THETA_AUX_FD_CONST = np.deg2rad(38.78)  # rad

# Rango de delta_pip (flexion relativa PIP)
# En operacion normal: 0 a ~1.75 rad (0 a ~100 deg)
delta_pip = np.linspace(-0.2, 2.0, 200)

# Polinomio de acoplamiento
theta_aux_fd = c0 + c1 * delta_pip + c2 * delta_pip**2

# Rango operativo real (aproximado del MOCAP pinch)
delta_pip_op_min = 0.0
delta_pip_op_max = 1.75  # ~100 deg

# Crear figura con dos ejes Y
fig, ax1 = plt.subplots(figsize=(10, 7))
ax2 = ax1.twinx()

# Curva principal (radianes en eje izquierdo)
line1, = ax1.plot(np.rad2deg(delta_pip), theta_aux_fd, 'b-', lw=2.5,
                  label='Polinomio: $\\theta_{aux,fd} = c_0 + c_1 \\cdot \\Delta_{pip} + c_2 \\cdot \\Delta_{pip}^2$')

# Constante original (referencia)
line2 = ax1.axhline(y=THETA_AUX_FD_CONST, color='r', linestyle='--', lw=2, alpha=0.7,
                    label=f'Constante original (exo_18): {np.rad2deg(THETA_AUX_FD_CONST):.2f} deg')

# Rango operativo sombreado
ax1.axvspan(np.rad2deg(delta_pip_op_min), np.rad2deg(delta_pip_op_max),
            alpha=0.1, color='green', label='Rango operativo (pinch grip)')

# Eje derecho en grados
ax2.set_ylim(np.rad2deg(np.array(ax1.get_ylim())))

# Marcar puntos clave
# Inicio (extension completa)
ax1.plot(0, c0, 'go', markersize=10, zorder=5)
ax1.annotate(f'Extension: {np.rad2deg(c0):.1f} deg', 
             xy=(0, c0), xytext=(15, c0 - 0.05),
             fontsize=9, arrowprops=dict(arrowstyle='->', color='green'))

# Fin del rango (flexion maxima)
delta_max = 1.75
theta_max = c0 + c1 * delta_max + c2 * delta_max**2
ax1.plot(np.rad2deg(delta_max), theta_max, 'ro', markersize=10, zorder=5)
ax1.annotate(f'Flexion max: {np.rad2deg(theta_max):.1f} deg',
             xy=(np.rad2deg(delta_max), theta_max), 
             xytext=(np.rad2deg(delta_max) - 30, theta_max + 0.03),
             fontsize=9, arrowprops=dict(arrowstyle='->', color='red'))

# Etiquetas
ax1.set_xlabel('$\\Delta_{PIP}$ = $\\theta_{fm}$ - $\\theta_{fp}$ (grados)', fontsize=12)
ax1.set_ylabel('$\\theta_{aux,fd}$ (radianes)', fontsize=12, color='b')
ax2.set_ylabel('$\\theta_{aux,fd}$ (grados)', fontsize=12, color='k')
ax1.set_title('Funcion de Acoplamiento DIP-PIP\n'
              'Offset DIP variable vs. flexion PIP', fontsize=13, fontweight='bold')

# Texto con ecuacion
eq_text = (
    f"$\\theta_{{aux,fd}}$ = {np.rad2deg(c0):.2f}° + {c1:.4f}$\\cdot\\Delta_{{pip}}$ "
    f"+ ({c2:.4f})$\\cdot\\Delta_{{pip}}^2$\n\n"
    f"Rango DIP: {np.rad2deg(c0):.1f}° -> {np.rad2deg(theta_max):.1f}°\n"
    f"Variacion total: {np.rad2deg(theta_max - c0):.2f}°"
)
ax1.text(0.05, 0.95, eq_text, transform=ax1.transAxes, fontsize=10,
         verticalalignment='top', fontfamily='monospace',
         bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))

ax1.tick_params(axis='y', labelcolor='b')
ax1.legend(loc='lower right', fontsize=9)
ax1.grid(True, linestyle=':', alpha=0.5)
ax1.set_xlim(-15, 120)

plt.tight_layout()
plt.savefig('diagrams/curva_acoplamiento.png', dpi=150, bbox_inches='tight')
plt.close()
print(">> curva_acoplamiento.png generado exitosamente")
