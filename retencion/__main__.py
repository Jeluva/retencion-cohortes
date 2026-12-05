"""CLI: python -m retencion [--csv eventos.csv] [--png salida.png]"""
import argparse

import pandas as pd

from . import generar_eventos, graficar, matriz_retencion, resumen


def main() -> None:
    ap = argparse.ArgumentParser(description="Retención por cohortes semanales")
    ap.add_argument("--csv", help="CSV con columnas usuario,fecha (si falta, genera datos sintéticos)")
    ap.add_argument("--png", help="guarda el mapa de calor en este archivo")
    ap.add_argument("--guardar-csv", help="guarda los eventos generados")
    args = ap.parse_args()

    eventos = pd.read_csv(args.csv) if args.csv else generar_eventos()
    if args.guardar_csv:
        eventos.to_csv(args.guardar_csv, index=False)
    m = matriz_retencion(eventos)
    pd.options.display.float_format = "{:.0%}".format
    print(m.drop(columns="usuarios").assign(usuarios=m["usuarios"]).iloc[:, [-1, *range(m.shape[1] - 1)]])
    print("\nRetención promedio ponderada:")
    print(resumen(m)["retencion"].to_string())
    if args.png:
        graficar(m, args.png)
        print(f"\nGráfico guardado en {args.png}")


if __name__ == "__main__":
    main()
