# Guia para Crear la Leva (CAM) en SolidWorks

## Introduccion

Esta guia detalla como crear la leva que implementa el acoplamiento polinomial DIP en SolidWorks. La leva se monta en la articulacion IFP (PIP) y su perfil controla la flexion de la falange distal segun:

```
theta_aux_fd = c0 + c1 * delta_pip + c2 * delta_pip^2
```

Donde:
- c0 = 0.510727 rad (29.26°)
- c1 = 0.020310
- c2 = -0.001216
- delta_pip = angulo de entrada (flexion relativa PIP, en radianes)

## Parametros de Diseno

| Parametro | Valor | Descripcion |
|-----------|-------|-------------|
| r0 | 5 mm | Radio base de la leva |
| L_seguidor | 10 mm | Longitud del brazo seguidor |
| Rango operativo | 0 a ~1.75 rad (0° a ~100°) | Rango de delta_pip |
| Espesor leva | 5 mm (sugerido) | Espesor de extrusion |
| Diametro eje | 3 mm (sugerido) | Agujero central de montaje |

## Ecuacion del Perfil de la Leva

El perfil de la leva en coordenadas polares es:

```
r(theta) = r0 + L_seguidor * (c1 * theta + c2 * theta^2)
```

Donde:
- theta es el angulo de rotacion de la leva (equivalente a delta_pip, en radianes)
- r0 = 5 mm (radio base)
- L_seguidor = 10 mm (longitud del brazo seguidor)
- c1 = 0.020310
- c2 = -0.001216

Esto produce un desplazamiento radial que, a traves del brazo seguidor, genera la rotacion angular requerida en la falange distal.

---

## Paso 1: Crear un Nuevo Archivo de Pieza

1. Abrir SolidWorks
2. **Archivo > Nuevo > Pieza** (File > New > Part)
3. Seleccionar el plano **Frontal** (Front Plane)
4. Unidades: **MMGS** (milimetros, gramos, segundos)
   - Menu: **Herramientas > Opciones > Propiedades del documento > Unidades**
   - (Tools > Options > Document Properties > Units)

---

## Paso 2: Crear el Croquis Base

1. Click en la pestana **Croquis** (Sketch) en la barra de herramientas
2. Seleccionar **Plano Frontal** y hacer click en **Croquis** (Sketch)
3. Dibujar un **circulo** centrado en el origen con radio = 5 mm
   - **Herramientas de Croquis > Circulo** (Sketch Tools > Circle)
   - Centro en (0, 0), radio = 5 mm
4. Este circulo representa el radio base r0 de la leva

---

## Paso 3: Crear la Curva de Perfil (Equation Driven Curve)

1. Ir a **Herramientas > Entidades de croquis > Curva impulsada por ecuacion**
   - (Tools > Sketch Entities > Equation Driven Curve)
2. Seleccionar el tipo **Parametrica** (Parametric)
3. Ingresar las ecuaciones parametricas:

**Ecuacion para X:**
```
(5 + 10 * (0.020310 * t + (-0.001216) * t^2)) * cos(t)
```

**Ecuacion para Y:**
```
(5 + 10 * (0.020310 * t + (-0.001216) * t^2)) * sin(t)
```

**Parametros:**
- t1 (inicio) = **0**
- t2 (fin) = **1.75** (radianes, cubre el rango operativo completo)

4. Click en **Aceptar** (OK)

> **NOTA:** SolidWorks usa radianes por defecto en curvas parametricas. Si la curva no aparece correcta, verificar que las unidades angulares sean radianes.

---

## Paso 4: Cerrar el Perfil de la Leva

Para crear un solido, el perfil debe ser un contorno cerrado:

1. Agregar una linea desde el punto final de la curva (en t=1.75) hasta el origen
   - **Herramientas de Croquis > Linea** (Sketch Tools > Line)
2. Agregar una linea desde el origen hasta el punto inicial de la curva (en t=0)
3. Alternativamente, crear un arco que cierre el perfil por el interior:
   - Dibujar un arco de radio menor (ej. 4 mm) conectando los extremos de la curva

> **Metodo alternativo (mas limpio):**
> 1. Dibujar el circulo base completo (r = 5 mm)
> 2. Dibujar la curva de ecuacion como perfil exterior
> 3. Usar **Herramientas > Entidades de croquis > Recortar** (Trim) para eliminar la porcion del circulo exterior al perfil de la leva

---

## Paso 5: Extruir para Crear el Solido 3D

1. Salir del croquis: **Salir del croquis** (Exit Sketch)
2. Seleccionar el croquis cerrado
3. Ir a **Operaciones > Extrusion de saliente/base** (Features > Extruded Boss/Base)
4. Configurar:
   - Direccion: **Plano medio** (Mid Plane)
   - Profundidad: **5 mm** (2.5 mm a cada lado)
5. Click en **Aceptar** (OK)

---

## Paso 6: Agregar el Agujero de Montaje y Cunerito (Keyway)

### 6.1 Agujero Central

1. Seleccionar la cara frontal de la leva
2. Ir a **Operaciones > Asistente para taladro** (Features > Hole Wizard)
3. Configurar:
   - Tipo: **Taladro pasante** (Through All)
   - Diametro: **3 mm**
   - Posicion: centrado en el origen (0, 0)
4. Click en **Aceptar**

### 6.2 Cunerito (Keyway) para Fijacion al Eje

1. Crear un nuevo croquis en la cara frontal
2. Dibujar un rectangulo centrado en el agujero:
   - Ancho: 1 mm
   - Alto: 1.5 mm (radio del agujero + 0.5 mm de profundidad)
   - Centrado en el borde del agujero
3. Usar **Operaciones > Corte extruido** (Features > Extruded Cut)
   - Profundidad: **Pasante** (Through All)

---

## Paso 7: Crear la Pieza del Seguidor

El seguidor es un brazo rigido que transmite el movimiento de la leva a la falange distal.

### 7.1 Nuevo Archivo de Pieza

1. **Archivo > Nuevo > Pieza**
2. Plano Frontal, unidades MMGS

### 7.2 Croquis del Seguidor

1. Dibujar un rectangulo con esquinas redondeadas:
   - Largo: **10 mm** (L_seguidor)
   - Ancho: **3 mm**
   - Radio de redondeo: **1.5 mm** en ambos extremos
2. Agregar agujero en un extremo: diametro **2 mm** (para el pasador que sigue la leva)
3. Agregar agujero en el otro extremo: diametro **2 mm** (conexion a la falange distal)

### 7.3 Extruir

- Extrusion: **3 mm** (espesor del seguidor)
- Direccion: Plano medio

### 7.4 Funcionamiento

El extremo con el pasador seguidor se apoya contra el perfil de la leva. Cuando la leva rota (entrada = delta_pip), el seguidor se desplaza radialmente, generando una rotacion en la articulacion IFD que define theta_aux_fd.

---

## Paso 8: Verificacion del Perfil

Para verificar que el perfil de la leva es correcto:

### 8.1 Tabla de Coordenadas de Referencia

El archivo `diagrams/perfil_leva_coords.csv` contiene las coordenadas (x, y) del perfil de la leva calculadas con los coeficientes optimizados. Se puede importar en SolidWorks como curva de referencia:

1. **Insertar > Curva > Curva a traves de puntos XYZ** (Insert > Curve > Curve Through XYZ Points)
2. Seleccionar el archivo CSV
3. Comparar visualmente con la curva de ecuacion

### 8.2 Puntos Criticos del Perfil

| theta (rad) | theta (deg) | r (mm) | x (mm) | y (mm) |
|-------------|-------------|--------|--------|--------|
| 0.000 | 0.0 | 5.000 | 5.000 | 0.000 |
| 0.437 | 25.0 | 5.087 | 4.611 | 2.149 |
| 0.873 | 50.0 | 5.168 | 3.346 | 3.987 |
| 1.309 | 75.0 | 5.245 | 1.415 | 5.051 |
| 1.745 | 100.0 | 5.318 | -0.968 | 5.229 |

### 8.3 Desplazamiento Radial Total

- En theta = 0: r = 5.000 mm
- En theta = 1.75 rad: r = 5.000 + 10*(0.020310*1.75 + (-0.001216)*1.75^2) = 5.318 mm
- Desplazamiento total: 0.318 mm
- Angulo de salida generado: arctan(0.318 / 10) = 1.82° de desplazamiento angular adicional

---

## Paso 9: Calculo del Factor de Escala k

### Justificacion del L_seguidor = 10 mm

La relacion entre desplazamiento radial de la leva y angulo de salida del seguidor es:

```
delta_angulo_salida = arctan(delta_r / L_seguidor) ≈ delta_r / L_seguidor (para angulos pequenos)
```

Donde:
- delta_r = L_seguidor * (c1*theta + c2*theta^2) es el desplazamiento radial
- L_seguidor = 10 mm

Por lo tanto, el angulo de salida del seguidor es directamente:
```
angulo_salida(theta) = c1*theta + c2*theta^2 (en radianes)
```

El coeficiente c0 (29.26°) es el angulo base entre las falanges y no depende de la leva (es la geometria de montaje de la articulacion IFD).

---

## Paso 10: Ensamble Final en SolidWorks

### 10.1 Crear Ensamble

1. **Archivo > Nuevo > Ensamble** (File > New > Assembly)
2. Insertar la leva como componente fijo en el eje de la articulacion IFP
3. Insertar el seguidor

### 10.2 Relaciones de Posicion (Mates)

1. **Concentrica** (Concentric): Eje de la leva con el eje IFP
2. **Coincidente** (Coincident): Plano medio de la leva con plano medio del seguidor
3. **Tangente** (Tangent): Superficie exterior de la leva con el pasador del seguidor

### 10.3 Estudio de Movimiento

1. Ir a **Estudio de movimiento** (Motion Study) en la parte inferior
2. Agregar un **Motor rotatorio** en el eje de la leva
3. Rango: 0° a 100° (equivalente a 0 a 1.75 rad de delta_pip)
4. Verificar que el seguidor se desplaza segun el perfil esperado

---

## Resumen de Archivos para Importar

| Archivo | Uso |
|---------|-----|
| `diagrams/perfil_leva_coords.csv` | Coordenadas X,Y del perfil para importar como curva |
| `parametros_optimizados.json` | Todos los parametros del mecanismo |

---

## Notas de Fabricacion

- **Material sugerido:** Acero inoxidable (AISI 304) o aluminio 6061 para la leva
- **Acabado superficial:** Ra < 0.8 micrometros en la superficie de contacto
- **Tolerancia del perfil:** +/- 0.05 mm
- **Metodo de fabricacion:** CNC (fresado) o impresion 3D en resina de alta precision
- **Tratamiento superficial:** Considerar anodizado (aluminio) o pulido (acero) para reducir friccion
