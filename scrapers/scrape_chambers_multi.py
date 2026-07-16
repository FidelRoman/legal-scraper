#!/usr/bin/env python3
"""
Scraper de rankings Chambers and Partners - multi-país.
Descubre las practice areas de cada país desde el nav de una página de ranking
(patrón <slug>-<pais>-9:<id>:<locId>:1) y extrae las firmas por "Band" (= Tier).
Mismo extractor que scrape_chambers.py (Perú), parametrizado por país
(Uruguay locId=226, Costa Rica locId=64) y con columna Pais.

Salida: chambers_uy_cr.csv con columnas
  Año, Pais, Tier, Segment, Title, Ranking

Uso:
  python3 scrape_chambers_multi.py --year 2026 --countries uruguay costa-rica
"""
import argparse, csv, os, re, sys
from playwright.sync_api import sync_playwright

BASE = "https://chambers.com"

# locId = id de jurisdicción en las URLs 9:<practiceId>:<locId>:1 (guía 9 = Latin America)
COUNTRIES = {
    "uruguay": {"pais": "Uruguay", "loc": 226},
    "costa-rica": {"pais": "Costa Rica", "loc": 64},
    "panama": {"pais": "Panamá", "loc": 168},
    "peru": {"pais": "Perú", "loc": 171},
}

# Extractor por página. Chambers agrupa cada "Band" en un <li.col-*> con un
# <h3>Band N</h3> y varios <cmb-selectable-list-item> (una firma cada uno).
EXTRACTOR = r"""
() => {
  const bandBlocks = [...document.querySelectorAll('li')].filter(li => {
    const h3 = li.querySelector('h3');
    return h3 && /Band\s*\d/i.test(h3.textContent) && li.querySelector('cmb-selectable-list-item');
  });
  const rows = [];
  bandBlocks.forEach(li => {
    const m = li.querySelector('h3').textContent.match(/Band\s*(\d+)/i);
    const band = m ? parseInt(m[1]) : null;
    li.querySelectorAll('cmb-selectable-list-item').forEach(it => {
      const name = it.querySelector('p.mb-0')?.textContent.trim();
      if (name) rows.push({ band, title: name });
    });
  });
  return { h1: document.querySelector('h1')?.textContent.trim(), rows };
}
"""


def discover_practice_areas(page, country, loc):
    seed = f"{BASE}/legal-rankings/banking-finance-{country}-9:6:{loc}:1?l=en-GB"
    page.goto(seed, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_selector("cmb-selectable-list-item", timeout=25000)
    html = page.content()
    slugs = re.findall(rf'legal-rankings/([a-z0-9-]+-{country}-9:\d+:{loc}:1)', html)
    # de-dup preservando orden
    seen, out = set(), []
    for s in slugs:
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def scrape(year, countries, headless=True, limit=None):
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
            areas = discover_practice_areas(page, country, cfg["loc"])
            if limit:
                areas = areas[:limit]
            print(f"[{pais}] practice areas (Chambers): {len(areas)}", file=sys.stderr)
            for i, slug in enumerate(areas, 1):
                url = f"{BASE}/legal-rankings/{slug}?l=en-GB"
                data = {"h1": slug, "rows": []}
                for attempt in range(3):
                    try:
                        page.goto(url, wait_until="domcontentloaded", timeout=60000)
                        page.wait_for_selector("cmb-selectable-list-item", timeout=20000)
                        page.wait_for_timeout(900)
                        data = page.evaluate(EXTRACTOR)
                        if data["rows"]:
                            break
                    except Exception as e:
                        print(f"  reintento {attempt+1} {slug}: {e}", file=sys.stderr)
                        page.wait_for_timeout(1500)
                seg = data["h1"]
                for r in data["rows"]:
                    results.append({
                        "Año": year,
                        "Pais": pais,
                        "Tier": r["band"],
                        "Segment": seg,
                        "Title": r["title"],
                        "Ranking": "Chambers",
                    })
                print(f"[{pais} {i}/{len(areas)}] {seg}: {len(data['rows'])} firmas", file=sys.stderr)
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2026)
    ap.add_argument("--countries", nargs="+", default=["uruguay", "costa-rica"],
                    choices=sorted(COUNTRIES))
    ap.add_argument("--out", default="data/chambers_uy_cr.csv")
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    rows = scrape(a.year, a.countries, headless=not a.headed, limit=a.limit)

    # Asegurar que la carpeta data existe
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)

    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Año", "Pais", "Tier", "Segment", "Title", "Ranking"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nTOTAL: {len(rows)} filas -> {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
