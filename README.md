# Exoesqueleto de Dedo - Solucion DIP Variable

## Descripcion del Problema

El mecanismo original del exoesqueleto de rehabilitacion de dedo utiliza una cadena cinematica de 4 etapas (5B+4B+5B+4B) accionada por un unico motor. Sin embargo, la articulacion DIP (interfalangica distal) estaba acoplada con un **offset constante** respecto a la articulacion PIP:

```
theta_fd = theta_fm + 38.78°  (constante)
```

Esto significa que la falange distal esta rigidamente acoplada a la medial, sin flexion DIP independiente. Con datos de agarre fino (pinch grip) donde el DIP se mueve ~70 grados de forma no lineal, un offset constante **no puede** reproducir la trayectoria correcta de la punta del dedo.

## Solucion: Acoplamiento Polinomial

Se reemplaza el offset constante por un **polinomio cuadratico** que varia con la flexion PIP:

```
delta_pip = theta_fm - theta_fp   (flexion relativa PIP, en radianes)

theta_aux_fd = c0 + c1 * delta_pip + c2 * delta_pip^2

theta_fd = theta_fm + theta_aux_fd
```

### Coeficientes Optimizados

| Coeficiente | Valor | Descripcion |
|-------------|-------|-------------|
| c0 | 0.510727 rad (29.26°) | Offset DIP en extension completa |
| c1 | 0.020310 | Tasa de flexion DIP por unidad de flexion PIP |
| c2 | -0.001216 | Curvatura del acoplamiento (no linealidad) |

## Resultados de Optimizacion

| Metrica | Error (mm) |
|---------|-----------|
| **Error Global** | **3.037** |
| Error IFP | 1.240 |
| Error IFD | 2.526 |
| Error Punta | 5.345 |

Datos de referencia: MOCAP de agarre de pinza (Pizzolato/Ninapro) con 70° de rango DIP.

![Comparacion de Trayectorias](Resultados_DIP_Variable.png)

## 19 Parametros Optimizados

### Eslabones del Mecanismo

| Parametro | Valor (m) | Valor (mm) | Descripcion |
|-----------|-----------|-----------|-------------|
| Bancada1 | 0.050829 | 50.83 | Longitud bancada 1 |
| Bancada2 | 0.062937 | 62.94 | Longitud bancada 2 |
| Link1 | 0.046638 | 46.64 | Eslabon 1 |
| Link2 | 0.067402 | 67.40 | Eslabon 2 |
| Link3 | 0.108864 | 108.86 | Eslabon 3 |
| Link4 | 0.084216 | 84.22 | Eslabon 4 |
| Link5 | 0.053410 | 53.41 | Eslabon 5 |
| Link6 | 0.109194 | 109.19 | Eslabon 6 |
| Link7 | 0.069782 | 69.78 | Eslabon 7 |
| Link8 | 0.066587 | 66.59 | Eslabon 8 |
| Link10 | 0.054494 | 54.49 | Eslabon 10 |
| hsp | 0.056791 | 56.79 | Altura soporte proximal |
| dsp | 0.011423 | 11.42 | Distancia soporte proximal |

### Parametros Angulares y de Transmision

| Parametro | Valor | Descripcion |
|-----------|-------|-------------|
| Theta_Aux_FM | 1.319430 rad (75.57°) | Angulo auxiliar falange medial |
| Coeff_FD_c0 | 0.510727 rad (29.26°) | Offset base DIP |
| Coeff_FD_c1 | 0.020310 | Acoplamiento lineal DIP-PIP |
| Coeff_FD_c2 | -0.001216 | Acoplamiento cuadratico DIP-PIP |
| Gear_ratio | 2.934832 | Relacion de engranaje motor |
| Theta_offset | -1.379990 rad (-79.07°) | Offset angular de entrada |

### Parametros de Montaje (Transformacion Rigida)

| Parametro | Valor | Descripcion |
|-----------|-------|-------------|
| Traslacion X | 66.92 mm | Desplazamiento horizontal |
| Traslacion Y | -12.62 mm | Desplazamiento vertical |
| Rotacion | -78.62° | Rotacion de la base del mecanismo |

## Topologia del Mecanismo

```
Motor -> Engranaje (2.93:1) -> 5B#1 + 4B#1 -> Falange Proximal (Fp=49mm)
                                                        |
                                              5B#2 + 4B#2 -> Falange Medial (Fm=26mm)
                                                                      |
                                                            CAM (polinomio) -> Falange Distal (Fd=24mm)
```

## Implementacion Fisica: Leva (CAM)

El acoplamiento polinomial se materializa fisicamente como una **leva** montada en la articulacion IFP (PIP). El perfil de la leva implementa directamente la funcion polinomial:

- **Ubicacion:** Montada en el eje de la articulacion IFP
- **Entrada:** Rotacion relativa PIP (delta_pip)
- **Salida:** Desplazamiento angular que controla la falange distal
- **Perfil:** r(theta) = r0 + L_seguidor * (c1*theta + c2*theta^2)

Consultar [Guia_Leva_SolidWorks.md](Guia_Leva_SolidWorks.md) para instrucciones detalladas de fabricacion.

## Diagramas

| Diagrama | Descripcion |
|----------|-------------|
| ![Eslabones](diagrams/diagrama_eslabones.png) | Diagrama de eslabones con dimensiones |
| ![Acoplamiento](diagrams/curva_acoplamiento.png) | Curva polinomial DIP vs PIP |
| ![Perfil Leva](diagrams/perfil_leva.png) | Perfil polar de la leva |

## Estructura del Repositorio

```
Fix_Exo/
├── README.md                          # Este archivo
├── Guia_Ensamble_Mecanismo.md         # Guia paso a paso de ensamble
├── Guia_Leva_SolidWorks.md            # Como crear la leva en SolidWorks
├── Analisis_DIP_Solucion_Definitiva.md # Analisis tecnico completo
├── parametros_optimizados.json         # Parametros en formato JSON
├── Parametros_DIP_Variable.txt         # Parametros (vector numerico)
├── exo_19_dip_variable.py             # Script de optimizacion
├── mocap_pinch_pizzolato.csv          # Datos MOCAP de referencia
├── Resultados_DIP_Variable.csv        # Trayectorias de salida
├── Resultados_DIP_Variable.png        # Grafica de resultados
├── diagrams/
│   ├── diagrama_eslabones.py          # Genera diagrama de eslabones
│   ├── diagrama_eslabones.png
│   ├── curva_acoplamiento.py          # Genera curva de acoplamiento
│   ├── curva_acoplamiento.png
│   ├── perfil_leva.py                 # Genera perfil de la leva
│   ├── perfil_leva.png
│   └── perfil_leva_coords.csv         # Coordenadas para SolidWorks
└── .gitignore
```

## Antropometria de Referencia

- Falange proximal (Fp): 49 mm
- Falange medial (Fm): 26 mm
- Falange distal (Fd): 24 mm

## Referencias

- Datos MOCAP: Base de datos Pizzolato/Ninapro (CyberGlove II, agarre de pinza)
- Optimizacion: Evolucion diferencial + Optuna (meta-optimizacion bayesiana)
- Modelo cinematico: CinematicaExoFinal.m (MATLAB) / exo_19_dip_variable.py (Python)
