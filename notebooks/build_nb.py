"""Genera notebooks/analisis.ipynb (se ejecuta con nbconvert)."""
import nbformat as nbf

nb = nbf.v4.new_notebook()
c = nbf.v4.new_markdown_cell
k = nbf.v4.new_code_cell
nb.cells = [
    c("# Retención por cohortes\nProyecto de práctica: cuántos usuarios vuelven N semanas después de su primer evento. "
      "Usa datos sintéticos (o un CSV propio con columnas `usuario,fecha`)."),
    k("import sys; sys.path.insert(0, '..')\nimport pandas as pd\nfrom retencion import *\n"
      "eventos = generar_eventos(usuarios=500, semanas=12, seed=42)\neventos.head()"),
    c("## Cohortes\nCada usuario pertenece a la semana de su primer evento."),
    k("asignar_cohortes(eventos).groupby('cohorte')['usuario'].nunique().rename('usuarios')"),
    c("## Matriz de retención"),
    k("m = matriz_retencion(eventos)\nm.style.format('{:.0%}', subset=m.columns[1:]).background_gradient(cmap='YlGnBu', subset=m.columns[1:], vmin=0, vmax=1)"),
    c("## Curva promedio\nPonderada por el tamaño de cada cohorte."),
    k("r = resumen(m)\nr['retencion'].plot(marker='o', ylim=(0, 1), title='Retención promedio por semana');\nr"),
    c("## Mapa de calor"),
    k("graficar(m);"),
]
nbf.write(nb, "analisis.ipynb")
