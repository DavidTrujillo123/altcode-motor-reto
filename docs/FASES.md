# Fases (v1)

Todos los puntajes van de 0 a 1000 (se acotan) y se redondean a centavos.

## 1. Elegibilidad

Rechaza (score 0) si:

- la edad está fuera de `edad_minima`..`edad_maxima` (`E01_EDAD`);
- la antigüedad laboral es menor a `antiguedad_minima_meses` (`E02_ANTIGUEDAD`);
- hay una deuda o una mora en el buró de más de `mora_maxima_dias` (`E03_MORA_GRAVE`).

## 2. Buró

```
base = (score - score_minimo) / (score_maximo - score_minimo) * 1000
puntaje = base - penalizacion_por_consulta * max(0, consultas_6m - consultas_libres)
               - penalizacion_mora[tramo de peor_mora_12m]
```

## 3. Capacidad de pago

```
ingreso_variable = promedio(variable_6m) * factor_ingreso_variable
ingreso = centavos(fijo_mensual + ingreso_variable)
cuota_nueva = cuota francesa del monto pedido (tasa_anual / 12, plazo_meses)
dti = 4 decimales((suma de cuotas actuales + cuota_nueva) / ingreso)
puntaje = 1000 - (dti - dti_base) * pendiente_dti
```

## 4. Comportamiento

```
utilizacion = 4 decimales(saldo de tarjetas / cupo de tarjetas)
puntaje = 1000 - utilizacion * peso_utilizacion
          - penalizacion_mora_30 (si alguna deuda tiene 30 días de mora o más)
          - penalizacion_mora_15 (si no, y alguna tiene 15 o más)
```

## 5. Consolidación

```
score_bruto = suma(peso[c] * puntaje[c]) para c en buró, capacidad, comportamiento
score = redondear_score(score_bruto)      # ADR-012: al entero más cercano, mitades hacia arriba
```

Los pesos salen del perfil y del producto (`[pesos.consumo]`, `[pesos.automotriz]`).
