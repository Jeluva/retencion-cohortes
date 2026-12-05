"""Funciones para analizar retención de usuarios por cohorte semanal.

Un evento es una fila (usuario, fecha). La cohorte de un usuario es la semana
de su primer evento; la retención de la semana N es el % de la cohorte que
volvió a tener actividad N semanas después.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def generar_eventos(usuarios: int = 500, semanas: int = 12, seed: int = 42) -> pd.DataFrame:
    """Genera eventos sintéticos: los usuarios se registran en distintas semanas
    y cada semana siguiente vuelven con una probabilidad que decae."""
    rng = np.random.default_rng(seed)
    inicio = pd.Timestamp("2026-01-05")  # un lunes
    filas = []
    for uid in range(1, usuarios + 1):
        alta = int(rng.integers(0, semanas))
        p_base = rng.uniform(0.35, 0.75)  # "enganche" propio del usuario
        for sem in range(alta, semanas):
            edad = sem - alta
            if edad == 0 or rng.random() < p_base * (0.85 ** edad):
                dia = int(rng.integers(0, 7))
                filas.append((uid, inicio + pd.Timedelta(weeks=sem, days=dia)))
    return pd.DataFrame(filas, columns=["usuario", "fecha"])


def _validar(eventos: pd.DataFrame) -> pd.DataFrame:
    faltan = {"usuario", "fecha"} - set(eventos.columns)
    if faltan:
        raise ValueError(f"Faltan columnas: {sorted(faltan)}")
    if eventos.empty:
        raise ValueError("No hay eventos")
    df = eventos[["usuario", "fecha"]].copy()
    df["fecha"] = pd.to_datetime(df["fecha"])
    return df


def asignar_cohortes(eventos: pd.DataFrame) -> pd.DataFrame:
    """Agrega 'semana' (lunes de la semana del evento), 'cohorte' (semana del
    primer evento del usuario) y 'edad' (semanas desde la cohorte)."""
    df = _validar(eventos)
    df["semana"] = df["fecha"].dt.to_period("W-SUN").dt.start_time
    df["cohorte"] = df.groupby("usuario")["semana"].transform("min")
    df["edad"] = ((df["semana"] - df["cohorte"]).dt.days // 7).astype(int)
    return df


def matriz_retencion(eventos: pd.DataFrame) -> pd.DataFrame:
    """Matriz cohorte x edad con la fracción de usuarios activos (0 a 1), más
    la columna 'usuarios' (tamaño de la cohorte). Las celdas que todavía no
    pasaron quedan en NaN."""
    df = asignar_cohortes(eventos)
    activos = df.groupby(["cohorte", "edad"])["usuario"].nunique().unstack("edad")
    tamano = df.groupby("cohorte")["usuario"].nunique()
    ultima = df["semana"].max()
    max_edad = (ultima - activos.index.to_series()).dt.days // 7
    columnas = range(int(max_edad.max()) + 1)
    matriz = activos.reindex(columns=columnas).fillna(0.0).div(tamano, axis=0)
    for cohorte, tope in max_edad.items():
        matriz.loc[cohorte, [c for c in columnas if c > tope]] = np.nan
    matriz.columns.name = None
    matriz.insert(0, "usuarios", tamano.astype(int))
    return matriz


def resumen(matriz: pd.DataFrame) -> pd.DataFrame:
    """Retención promedio ponderada por tamaño de cohorte, por semana."""
    pesos = matriz["usuarios"]
    filas = []
    for edad in [c for c in matriz.columns if c != "usuarios"]:
        col = matriz[edad].dropna()
        w = pesos.loc[col.index]
        filas.append({"edad": edad, "cohortes": len(col),
                      "retencion": float((col * w).sum() / w.sum())})
    return pd.DataFrame(filas).set_index("edad")


def graficar(matriz: pd.DataFrame, ruta: str | None = None):
    """Mapa de calor de la matriz. Si se pasa 'ruta' guarda el PNG."""
    import matplotlib
    if ruta:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    datos = matriz.drop(columns="usuarios")
    fig, ax = plt.subplots(figsize=(9, 5))
    im = ax.imshow(datos.values, cmap="YlGnBu", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(datos.columns)), [str(c) for c in datos.columns])
    ax.set_yticks(range(len(datos.index)), [f"{d:%d/%m} (n={n})" for d, n in zip(datos.index, matriz["usuarios"])])
    for i in range(datos.shape[0]):
        for j in range(datos.shape[1]):
            v = datos.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=7,
                        color="white" if v > 0.6 else "black")
    ax.set_xlabel("Semanas desde el alta")
    ax.set_ylabel("Cohorte (semana de alta)")
    ax.set_title("Retención semanal por cohorte")
    fig.colorbar(im, ax=ax, label="% de usuarios activos")
    fig.tight_layout()
    if ruta:
        fig.savefig(ruta, dpi=120)
        plt.close(fig)
    return fig
