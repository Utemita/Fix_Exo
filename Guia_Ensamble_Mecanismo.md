# Guia de Ensamble del Mecanismo Exoesqueleto

## 1. Lista de Eslabones (Bill of Materials)

### 1.1 Eslabones Principales

| # | Nombre | Longitud (mm) | Cantidad | Descripcion |
|---|--------|--------------|----------|-------------|
| 1 | Bancada 1 | 50.83 | 1 | Base fija del mecanismo (5B#1) |
| 2 | Bancada 2 | 62.94 | 1 | Base fija del mecanismo (4B#1) |
| 3 | Link 1 | 46.64 | 1 | Manivela de entrada (5B#1) |
| 4 | Link 2 | 67.40 | 1 | Acoplador (5B#1) |
| 5 | Link 3 | 108.86 | 1 | Biela principal (5B#1 y 5B#2) |
| 6 | Link 4 | 84.22 | 1 | Manivela secundaria (5B#1 y 4B#1) |
| 7 | Link 5 | 53.41 | 1 | Biela (4B#1) y semi-bancada (5B#2) |
| 8 | Link 6 | 109.19 | 1 | Biela (5B#2) |
| 9 | Link 7 | 69.78 | 1 | Manivela (5B#2 y 4B#2) |
| 10 | Link 8 | 66.59 | 1 | Biela (4B#2) |
| 11 | Link 10 | 54.49 | 1 | Acoplador (4B#2) |

### 1.2 Soportes Falangeales

| # | Nombre | Dimension (mm) | Descripcion |
|---|--------|---------------|-------------|
| 12 | hsp | 56.79 | Altura del soporte proximal |
| 13 | dsp | 11.42 | Distancia horizontal soporte proximal |
| 14 | Falange Proximal (Fp) | 49.00 | Longitud anatomica |
| 15 | Falange Medial (Fm) | 26.00 | Longitud anatomica |
| 16 | Falange Distal (Fd) | 24.00 | Longitud anatomica |

### 1.3 Componente Especial: Leva (CAM)

| # | Nombre | Parametro | Descripcion |
|---|--------|-----------|-------------|
| 17 | Leva DIP | Ver Guia_Leva_SolidWorks.md | Perfil polinomial en articulacion IFP |

### 1.4 Transmision

| # | Nombre | Valor | Descripcion |
|---|--------|-------|-------------|
| 18 | Par de engranes | Ratio 2.93:1 | Transmision motor-manivela |

### 1.5 Juntas y Pasadores

| # | Tipo | Cantidad | Ubicacion |
|---|------|----------|-----------|
| 19 | Pasador revoluta | ~12 | Todas las articulaciones del mecanismo |
| 20 | Eje de la leva | 1 | Articulacion IFP |

---

## 2. Orden de Ensamble

### Paso 1: Preparar la Bancada

1. Colocar la bancada como base fija. La bancada tiene dos longitudes funcionales:
   - Bancada1 = 50.83 mm (distancia entre pivotes del mecanismo 5B#1)
   - Bancada2 = 62.94 mm (distancia entre pivotes del mecanismo 4B#1)
2. Orientar la bancada a **-78.62 grados** respecto al eje horizontal del dedo.
3. Posicionar la bancada con las traslaciones de montaje:
   - X = 66.92 mm desde la articulacion MCF
   - Y = -12.62 mm desde la articulacion MCF

### Paso 2: Montar el Par de Engranes

1. Instalar el motor en la posicion de la manivela de entrada.
2. Montar el engranaje con relacion **2.93:1**.
3. La entrada del motor se conecta a Link1 y Link4 a traves del engranaje.
4. El offset angular de la transmision es: **Theta_offset = -79.07°**

### Paso 3: Ensamblar el Mecanismo de 5 Barras #1

1. Conectar **Link1** (46.64 mm) al pivote de la bancada 1 (entrada del engranaje).
2. Conectar **Link4** (84.22 mm) al pivote de la bancada 1 (salida del engranaje).
3. Conectar **Link2** (67.40 mm) entre el extremo de Link1 y el punto P del acoplador.
4. Conectar **Link3** (108.86 mm) entre el punto medio de Bancada1 y el punto P.
5. El punto P es el punto de acoplamiento del mecanismo 5B#1.

### Paso 4: Ensamblar el Mecanismo de 4 Barras #1

1. Conectar **Link5** (53.41 mm) entre el extremo de Link4 y el soporte proximal.
2. La bancada del 4B#1 es **Bancada2** (62.94 mm), orientada a 90 grados.
3. El angulo de salida theta4 controla la orientacion de la falange proximal.
4. Montar los soportes en la falange proximal:
   - Soporte 1: a distancia c1 = sqrt(hsp^2 + dsp^2) = sqrt(56.79^2 + 11.42^2) = 57.93 mm
   - Soporte 2: calculado con la geometria de (Fp - dsp) y hsp

### Paso 5: Fijar la Falange Proximal

1. La falange proximal (49 mm) se orienta segun:
   ```
   theta_fp = theta4 + arctan2(hsp, dsp)
   theta_fp = theta4 + arctan2(56.79, 11.42)
   ```
2. El extremo de la falange proximal define la articulacion IFP (PIP).

### Paso 6: Ensamblar el Mecanismo de 5 Barras #2

1. El sistema de referencia secundario se define entre los soportes s1 y m4.
2. Conectar **Link6** (109.19 mm) en el marco local del 5B#2.
3. Conectar **Link7** (69.78 mm) como manivela del 5B#2.
4. La bancada local es Link5/2 = 26.71 mm.
5. El acoplador de entrada es (Fp - 2*dsp) = (49 - 2*11.42) = 26.16 mm.

### Paso 7: Ensamblar el Mecanismo de 4 Barras #2

1. Conectar **Link8** (66.59 mm) como biela del 4B#2.
2. Conectar **Link10** (54.49 mm) como acoplador del 4B#2.
3. La bancada local es c1 = 57.93 mm.
4. La salida theta4m2 controla la falange medial a traves de:
   ```
   theta_fm = theta4m2 + Theta_Aux_FM
   theta_fm = theta4m2 + 75.57°
   ```

### Paso 8: Montar la Leva en la Articulacion IFP

1. **Ubicacion:** Montar la leva coaxial con el eje de la articulacion IFP.
2. **Entrada de la leva:** La rotacion de la leva es controlada por delta_pip = theta_fm - theta_fp.
3. **Seguidor:** Un brazo seguidor de ~10 mm conectado a la falange distal.
4. **Funcion:** La leva impone el angulo DIP segun:
   ```
   theta_aux_fd = 29.26° + 0.0203 * delta_pip + (-0.0012) * delta_pip^2
   ```
5. Ver detalles de fabricacion en [Guia_Leva_SolidWorks.md](Guia_Leva_SolidWorks.md).

### Paso 9: Conectar la Falange Distal

1. La falange medial (26 mm) se extiende desde la articulacion IFP.
2. La articulacion IFD se encuentra al final de la falange medial.
3. La falange distal (24 mm) se conecta en la articulacion IFD.
4. El angulo absoluto de la falange distal es:
   ```
   theta_fd = theta_fm + theta_aux_fd
   ```

---

## 3. Coordenadas de Montaje en el Dedo

Para alinear el mecanismo con el dedo real, aplicar la siguiente transformacion rigida:

```
Punto_dedo = R * Punto_mecanismo + t

Donde:
  R = matriz de rotacion de -78.62°
  t = [66.92 mm, -12.62 mm]
```

### Interpretacion

- El mecanismo debe rotarse -78.62 grados (en sentido horario) respecto a su orientacion natural.
- Luego trasladarse 66.92 mm en X y -12.62 mm en Y respecto a la articulacion MCF del dedo.
- El origen del sistema de coordenadas es la articulacion metacarpofalangica (MCF).

---

## 4. Verificacion del Ensamble

Despues del ensamble, verificar:

1. **Rango de movimiento:** El motor debe barrer 0° a 85° de entrada.
2. **Sin interferencias:** Ningun eslabon debe chocar con otro en todo el rango.
3. **Continuidad:** El mecanismo debe moverse suavemente sin posiciones de bloqueo.
4. **Monotonia DIP:** La falange distal debe flexionarse progresivamente (sin inversiones).
5. **Rangos angulares esperados:**
   - MCP: 0° a ~56°
   - PIP: 0° a ~100°
   - DIP: 0° a ~70°

---

## 5. Notas Importantes

- Todas las dimensiones estan en milimetros salvo donde se indique lo contrario.
- Los angulos estan en grados salvo donde se indique radianes.
- El mecanismo es planar (2D), todas las articulaciones son de tipo revoluta.
- La leva es el unico componente que requiere fabricacion CNC o impresion 3D de precision.
- El resto de los eslabones pueden fabricarse como barras planas con agujeros en los extremos.
