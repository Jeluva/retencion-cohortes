# retencion-cohortes

Proyecto de práctica: análisis de **retención por cohortes semanales** con pandas, presentado en un notebook de Jupyter.
Dado un listado de eventos (`usuario`, `fecha`), calcula qué porcentaje de cada cohorte (semana del primer evento)
vuelve a tener actividad 1, 2, 3… semanas después.

## Qué incluye

- `retencion/core.py` con cinco funciones:
  - `generar_eventos`: datos sintéticos reproducibles (semilla fija).
  - `asignar_cohortes`: agrega cohorte, semana y edad a cada evento.
  - `matriz_retencion`: matriz cohorte × semana (las celdas futuras quedan en `NaN`).
  - `resumen`: curva promedio ponderada por tamaño de cohorte.
  - `graficar`: mapa de calor (matplotlib).
- `python -m retencion`: CLI que imprime la matriz y la curva, y opcionalmente guarda un PNG.
- `notebooks/analisis.ipynb`: el análisis paso a paso, ya ejecutado (se ve en GitHub). Se regenera con `notebooks/build_nb.py`.
- `tests/`: 5 tests con pytest.

Los datos son **sintéticos**: sirven para ver cómo funciona el análisis, no para sacar conclusiones de negocio.

## Cómo correrlo

Requiere Python 3.10+.

```bash
python3 -m venv .venv
.venv/bin/pip install pandas matplotlib nbconvert nbformat ipykernel nbclient pytest jupyterlab

# CLI con datos sintéticos
.venv/bin/python -m retencion --png retencion.png
# con tu propio CSV (columnas usuario,fecha)
.venv/bin/python -m retencion --csv eventos.csv

# Notebook interactivo
.venv/bin/jupyter lab notebooks/analisis.ipynb

# Tests
.venv/bin/python -m pytest -q
```

## Limitaciones

- La cohorte es semanal (semanas de lunes a domingo); no hay cohortes mensuales ni filtros por segmento.
- "Activo" significa tener al menos un evento en esa semana.
