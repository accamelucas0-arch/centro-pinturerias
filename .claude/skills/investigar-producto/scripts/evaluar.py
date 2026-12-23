#!/usr/bin/env python3
"""Calcula el margen de un producto y lo pasa por los filtros. Los datos ausentes no se inventan."""
import argparse

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--precio", type=float, required=True, help="precio de venta total")
p.add_argument("--costo", type=float, help="costo total del proveedor (todas las unidades)")
p.add_argument("--flete", type=float, help="flete a cargo del vendedor")
p.add_argument("--comision", type=float, help="%% de la plataforma")
p.add_argument("--impuestos", type=float, help="%% sobre la venta")
p.add_argument("--competidor", type=float, help="precio del comparable más barato")
p.add_argument("--vendidos", type=int, nargs="+", help="vendidos visibles por publicación")
p.add_argument("--fotos", choices=["si", "no"])
p.add_argument("--min-vendidos", type=int, default=1000)
p.add_argument("--min-publicaciones", type=int, default=2)
p.add_argument("--min-margen", type=float, default=10000)
a = p.parse_args()
if a.precio <= 0:
    p.error("--precio tiene que ser mayor que cero")

pesos = lambda v: ("-" if v < 0 else "") + "$" + f"{abs(v):,.0f}".replace(",", ".")
filtros = []

faltan = [n for n in ("costo", "flete", "comision", "impuestos") if getattr(a, n) is None]
if faltan:
    filtros.append((None, "Margen: falta " + ", ".join(faltan)))
else:
    m = a.precio * (1 - (a.comision + a.impuestos) / 100) - a.costo - a.flete
    filtros.append((m >= a.min_margen, f"Margen: {pesos(m)} por venta ({m / a.precio:.0%}), mínimo {pesos(a.min_margen)}"))

if a.vendidos is None:
    filtros.append((None, "Demanda: faltan los vendidos visibles"))
else:
    ok = sum(v >= a.min_vendidos for v in a.vendidos)
    filtros.append((ok >= a.min_publicaciones, f"Demanda: {ok} publicaciones con {a.min_vendidos}+ vendidos, mínimo {a.min_publicaciones}"))

if a.competidor is None:
    filtros.append((None, "Competencia: falta el comparable más barato"))
else:
    filtros.append((a.competidor > a.precio / 2, f"Competencia: comparable a {pesos(a.competidor)} contra {pesos(a.precio)}"))

filtros.append((None if a.fotos is None else a.fotos == "si", "Fotos reales del proveedor"))

for ok, t in filtros:
    print({True: "PASA ", False: "NO   ", None: "FALTA"}[ok], t)
r = [ok for ok, _ in filtros]
print("\nVeredicto:", "NO CONVIENE" if False in r else "FALTAN DATOS" if None in r else "PASA LOS FILTROS")
