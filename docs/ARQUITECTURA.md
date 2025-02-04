# Arquitectura

## Pipeline

`motor/pipeline.py` corre las fases en el orden de la lista `FASES` sobre un único `Contexto`:

1. `FaseElegibilidad` (`motor/fases/f1_elegibilidad.py`)
2. `FaseBuro` (`f2_buro.py`)
3. `FaseCapacidad` (`f3_capacidad.py`)
4. `FaseComportamiento` (`f4_comportamiento.py`)
5. `FaseConsolidacion` (`f5_consolidacion.py`)

Si una fase devuelve `aprobado=False`, el pipeline corta y el score queda en 0.

Todo corre dentro de `localcontext(CONTEXTO)` (`motor/utils/dinero.py`): 28 dígitos, mitad hacia arriba.

## Contexto

`motor.modelos.Contexto` es el estado compartido:

- `solicitud` y `config` (solo lectura);
- `puntajes`: puntaje de cada fase, por nombre (`"buro"`, `"capacidad"`, `"comportamiento"`);
- lo que deja capacidad: `ingreso_computable`, `cuota_nueva`, `dti`;
- lo que deja consolidación: `score_bruto`, `score_final`;
- `trazas`: el `ResultadoFase` de cada fase, en orden.

`Contexto` no usa slots: una fase nueva puede dejar atributos propios para las que vienen después.

## Agregar una fase

1. Crear `motor/fases/fN_nombre.py` con una clase que herede de `Fase`, con su `nombre` y su método `evaluar(self, ctx) -> ResultadoFase`.
2. Registrarla en `FASES` (`motor/pipeline.py`), en el lugar que le corresponde.
3. Si usa parámetros, agregarlos a `config/base.toml` en su propia tabla.
4. Tests en `tests/`.

## Precisión

Los valores intermedios se cuantizan en puntos fijos para que el score no dependa del orden de las operaciones:

| Valor | Cuantización |
|---|---|
| ingreso computable, cuotas | centavos (0.01) |
| dti, utilización | 4 decimales |
| puntaje de cada fase | centavos (0.01) |

Con eso, la consolidación (pesos de 2 decimales por puntajes de 2 decimales) es exacta.
