#!/usr/bin/env python3
"""Consulta Mercado Libre, redes y anuncios con Apify. Cada corrida tiene un tope de resultados y de gasto.

La clave se guarda en el entorno y el proxy la agrega a cada pedido. Este script nunca la pide ni la muestra.
Fuera de ese entorno se puede usar la variable APIFY_TOKEN.
"""
import argparse, json, os, sys, urllib.error, urllib.parse, urllib.request

API = "https://api.apify.com/v2"
q = urllib.parse.quote

# fuente: (extractor, USD por resultado en el plan gratis el 23/12/2026, entrada)
FUENTES = {
    "mercadolibre": ("topapi/mercadolibre-scraper", 0.00045, lambda t, n: {"mode": "search", "searchQueries": [t], "country": "AR", "maxItems": n}),
    "meta-ads": ("curious_coder/facebook-ads-library-scraper", 0.00075, lambda t, n: {"count": n, "urls": [{"url": f"https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=AR&q={q(t)}&search_type=keyword_unordered&media_type=all"}]}),
    "google-ads": ("silva95gustavo/google-ads-scraper", 0.0019, lambda t, n: {("domains" if "." in t else "queries"): [t], "region": "AR", "resultsLimit": n}),
    "instagram": ("apify/instagram-hashtag-scraper", 0.0026, lambda t, n: {"hashtags": [t.lstrip("#").replace(" ", "")], "resultsType": "posts", "resultsLimit": n}),
    "tiktok": ("clockworks/tiktok-scraper", 0.0037, lambda t, n: {"searchQueries": [t], "resultsPerPage": n, "searchSection": "/video", "videoSearchSorting": "MOST_LIKED", "videoSearchDateFilter": "LAST_3_MONTHS"}),
    "tendencias": ("apify/google-trends-scraper", 0.006, lambda t, n: {"searchTerms": [t], "geo": "AR", "timeRange": "", "maxItems": n}),
}


def pedir(url, datos=None):
    h = {"Content-Type": "application/json"}
    if os.environ.get("APIFY_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["APIFY_TOKEN"]
    r = urllib.request.Request(url, json.dumps(datos).encode() if datos is not None else None, h)
    try:
        with urllib.request.urlopen(r, timeout=320) as f:
            return json.load(f)
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode(errors="replace")[:400]
        if e.code in (401, 403):
            sys.exit(f"Apify rechazó el acceso ({e.code}). Falta la clave o todavía no se activó.\n{cuerpo}")
        sys.exit(f"Error {e.code} de Apify: {cuerpo}")
    except (urllib.error.URLError, TimeoutError) as e:
        sys.exit(f"No se pudo conectar con Apify: {e}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("fuente", choices=[*FUENTES, "cuenta"])
    p.add_argument("termino", nargs="?", help="producto, hashtag, marca o dominio")
    p.add_argument("-n", type=int, default=20, help="resultados (1 a 200)")
    p.add_argument("--tope", type=float, default=0.25, help="gasto máximo en USD (hasta 1)")
    p.add_argument("--salida", help="archivo JSON donde guardar los resultados")
    p.add_argument("--simular", action="store_true", help="muestra el pedido sin ejecutarlo")
    a = p.parse_args()

    if a.fuente == "cuenta":
        d = pedir(f"{API}/users/me/limits")["data"]
        usado, limite = d["current"].get("monthlyUsageUsd"), d["limits"].get("maxMonthlyUsageUsd")
        print(f"Conectado. Uso del mes: USD {usado} de {limite}")
        return
    if not a.termino:
        p.error("falta el término a buscar")
    if not 1 <= a.n <= 200 or not 0 < a.tope <= 1:
        p.error("-n va de 1 a 200 y --tope de 0 a 1 dólar")

    actor, precio, entrada = FUENTES[a.fuente]
    datos = entrada(a.termino, a.n)
    print(f"{actor}: hasta {a.n} resultados, unos USD {a.n * precio:.3f}, tope USD {a.tope}", file=sys.stderr)
    if a.simular:
        print(json.dumps(datos, ensure_ascii=False, indent=2))
        return
    par = urllib.parse.urlencode({"maxTotalChargeUsd": a.tope, "maxItems": a.n, "timeout": 280, "format": "json"})
    r = pedir(f"{API}/acts/{actor.replace('/', '~')}/run-sync-get-dataset-items?{par}", datos)
    texto = json.dumps(r, ensure_ascii=False, indent=1)
    if a.salida:
        with open(a.salida, "w", encoding="utf-8") as f:
            f.write(texto)
        print(f"{len(r)} resultados en {a.salida}")
        if r:
            print("Campos:", ", ".join(r[0]))
    else:
        print(texto)


main()
