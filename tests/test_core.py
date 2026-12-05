import pandas as pd
import pytest

from retencion import asignar_cohortes, generar_eventos, matriz_retencion, resumen


def eventos_chicos():
    # A: semanas 0,1,2 | B: semana 0 | C: alta semana 1, vuelve semana 2
    return pd.DataFrame({
        "usuario": ["A", "A", "A", "B", "C", "C"],
        "fecha": ["2026-01-05", "2026-01-13", "2026-01-20", "2026-01-06", "2026-01-14", "2026-01-21"],
    })


def test_cohortes_y_edad():
    df = asignar_cohortes(eventos_chicos())
    assert df[df.usuario == "C"]["edad"].tolist() == [0, 1]
    assert df[df.usuario == "A"]["cohorte"].nunique() == 1


def test_matriz():
    m = matriz_retencion(eventos_chicos())
    primera = m.iloc[0]
    assert primera["usuarios"] == 2
    assert primera[0] == 1.0 and primera[1] == 0.5 and primera[2] == 0.5
    assert m.iloc[1][1] == 1.0 and pd.isna(m.iloc[1][2])


def test_resumen_ponderado():
    r = resumen(matriz_retencion(eventos_chicos()))
    assert r.loc[0, "retencion"] == 1.0
    assert r.loc[1, "retencion"] == pytest.approx((2 * 0.5 + 1 * 1.0) / 3)


def test_generar_es_determinista():
    assert generar_eventos(50, 6, seed=1).equals(generar_eventos(50, 6, seed=1))


def test_validacion():
    with pytest.raises(ValueError):
        matriz_retencion(pd.DataFrame({"x": [1]}))
