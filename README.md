# motor-fases

Motor de scoring por fases de AltScore. Recibe una solicitud de crédito en JSON y devuelve un score entero de 0 a 1000, con el detalle de cada fase.

```
elegibilidad -> buro -> capacidad -> comportamiento -> consolidacion
```

Solo usa la biblioteca estándar de Python (3.11 o más). No hay nada que instalar para correrlo.

## Uso

```bash
python -m motor evaluar ejemplos/solicitud-ejemplo.json
python -m motor evaluar ejemplos/solicitud-ejemplo.json --formato json
python -m motor explicar ejemplos/solicitud-ejemplo.json      # detalle de cada fase
python -m motor validar ejemplos/solicitud-ejemplo.json
python -m motor version
```

Por defecto el motor usa el perfil de producción, así que el score que ves es el mismo que ve el cliente. Para probar con otro perfil: `--perfil dev`.

## Perfiles

La configuración vive en `config/`. Cada perfil hereda de `base.toml` y solo declara lo que cambia (sobre todo los pesos de la consolidación). Ver `docs/ARQUITECTURA.md`.

| Perfil | Para qué |
|---|---|
| `dev` | pruebas: pesos parejos |
| `produccion` | lo que corre con clientes: pesos aprobados por Riesgo |

## Tests

```bash
pip install pytest
python -m pytest
```

## Documentación

- `docs/ARQUITECTURA.md`: pipeline, contexto y cómo agregar una fase.
- `docs/FASES.md`: la fórmula de cada fase.
- `docs/adr/`: decisiones de diseño.
- `CHANGELOG.md`
