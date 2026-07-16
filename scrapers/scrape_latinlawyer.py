#!/usr/bin/env python3
"""
Scraper de rankings Latin Lawyer 250 - multi-país.
El listado de https://latinlawyer.com/rankings/latin-lawyer-250/directory-area/<pais>
se carga por React desde un endpoint JSON público (getCategoryEntries). Cada firma
tiene un nivel general (Elite / Highly recommended / Recommended) y una lista de
áreas de práctica en las que está recomendada; se emite una fila por firma × área
con el nivel mapeado a Tier (Elite=1, Highly recommended=2, Recommended=3).

Salida: CSV con columnas
  Año, Pais, Tier, Segment, Title, Ranking

Uso:
  python3 scrape_latinlawyer.py --year 2026 --countries peru
  python3 scrape_latinlawyer.py --year 2026 --countries panama costa-rica uruguay
"""
import argparse, csv, os, sys
from playwright.sync_api import sync_playwright

BASE = "https://latinlawyer.com"

# El countryId se lee del DOM (data-filter-country-id) en cada página de país;
# "fallback" es un respaldo por si el atributo desapareciera del HTML.
COUNTRIES = {
    "peru": {"pais": "Perú", "fallback": "EB7BAF3695B3315F1C3BAD4D508FABF853FB05E0"},
    "panama": {"pais": "Panamá", "fallback": "38269D2288A71370126690C52E82AEA940090257"},
    "costa-rica": {"pais": "Costa Rica", "fallback": "DF7ECF94815DC550D64D12BAF918569A0C2F275C"},
    "uruguay": {"pais": "Uruguay", "fallback": "62048F1257BE13B77B09DA0B4F5F981E4B811129"},
}

# Grupos de tags en el JSON del endpoint
TAG_GROUP_LEVEL = 4015      # Elite / Highly recommended / Recommended
TAG_GROUP_PRACTICE = 4005   # áreas de práctica

TIER_BY_LEVEL = {
    "elite": 1,
    "highly recommended": 2,
    "recommended": 3,
}

# fetch same-origin al endpoint JSON (usa cookies/UA del navegador)
FETCHER = r"""
async (relationId) => {
  const params = new URLSearchParams({
    relationId,
    directoryRankingType: 'elite',
    directorySlug: 'latin-lawyer-250',
  });
  const res = await fetch(`/rankings/latin-lawyer-250/getCategoryEntries?${params}`, {
    headers: { 'Accept': 'application/json', 'X-Requested-With': 'XMLHttpRequest' },
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return await res.json();
}
"""


def scrape(year, countries, headless=True):
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        ctx = browser.new_context(
            user_agent=("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"),
            viewport={"width": 1400, "height": 1000},
        )
        page = ctx.new_page()
        for country in countries:
            cfg = COUNTRIES[country]
            pais = cfg["pais"]
            items = []
            for attempt in range(3):
                try:
                    page.goto(f"{BASE}/rankings/latin-lawyer-250/directory-area/{country}",
                              wait_until="domcontentloaded", timeout=60000)
                    page.wait_for_timeout(1200)
                    country_id = page.get_attribute(
                        "[data-filter-country-id]", "data-filter-country-id"
                    ) or cfg["fallback"]
                    data = page.evaluate(FETCHER, country_id)
                    items = data.get("items") or []
                    if items:
                        break
                except Exception as e:
                    print(f"  reintento {attempt+1} {country}: {e}", file=sys.stderr)
                    page.wait_for_timeout(1500)

            print(f"[{pais}] firmas encontradas: {len(items)}", file=sys.stderr)
            for it in items:
                title = (it.get("title") or "").strip()
                if not title:
                    continue
                tags = it.get("tags") or []
                levels = [t["name"] for t in tags if t.get("parent_id") == TAG_GROUP_LEVEL]
                practices = [t["name"] for t in tags if t.get("parent_id") == TAG_GROUP_PRACTICE]
                tier = TIER_BY_LEVEL.get(levels[0].strip().lower()) if levels else None
                if tier is None:
                    print(f"  aviso: {title} sin nivel reconocido {levels}, se omite", file=sys.stderr)
                    continue
                # sin áreas de práctica (hoy todas tienen >= 1) -> una fila genérica para no perderla
                for seg in (practices or ["General"]):
                    results.append({
                        "Año": year,
                        "Pais": pais,
                        "Tier": tier,
                        "Segment": seg,
                        "Title": title,
                        "Ranking": "Latin Lawyer 250",
                    })
                print(f"  {title}: {levels[0]} (Tier {tier}), {len(practices)} áreas", file=sys.stderr)
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2026)
    ap.add_argument("--countries", nargs="+", default=["peru"], choices=sorted(COUNTRIES))
    ap.add_argument("--out", default="data/latinlawyer_peru.csv")
    ap.add_argument("--headed", action="store_true")
    a = ap.parse_args()
    rows = scrape(a.year, a.countries, headless=not a.headed)

    # Asegurar que la carpeta data existe
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)

    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Año", "Pais", "Tier", "Segment", "Title", "Ranking"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nTOTAL: {len(rows)} filas -> {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
