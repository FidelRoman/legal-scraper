#!/usr/bin/env python3
"""
Scraper de la pestaña LAWYERS (abogados rankeados) de Chambers and Partners.
Por defecto solo Perú. Descubre las practice areas del país desde el nav de
cualquier página de ranking (patrón <slug>-<pais>-9:<id>:<loc>:1) y, en cada una,
abre la pestaña "Lawyers N" para extraer los abogados por "Band" (= Tier_Lawyer),
junto con su estudio.

Salida: data/chambers_lawyers_peru.csv con columnas
  Año, Pais, Tier_Lawyer, Segment, Title, Lawyer, Ranking

  - Title = estudio (firma) del abogado
  - Lawyer = nombre del abogado
  - Ranking = 'Chambers'

Uso:
  python3 scrapers/scrape_chambers_lawyers.py --year 2027
  python3 scrapers/scrape_chambers_lawyers.py --year 2027 --country peru --limit 3
"""
import argparse, csv, os, re, sys
from playwright.sync_api import sync_playwright

BASE = "https://chambers.com"

# País -> etiqueta para la columna Pais + locId de Chambers.
COUNTRIES = {
    "peru": {"pais": "Perú", "loc": 171},
    "uruguay": {"pais": "Uruguay", "loc": 226},
    "costa-rica": {"pais": "Costa Rica", "loc": 64},
    "panama": {"pais": "Panamá", "loc": 63},
}

# Extractor de abogados. Chambers agrupa a los individuos en bloques <li> con un
# <h3> de encabezado y varios <cmb-selectable-list-item>. El encabezado es "Band N"
# o una categoría con nombre (Eminent Practitioners, Senior Statespeople,
# Up and Coming, Associates to watch, ...). Cuando la pestaña "Lawyers" está activa,
# cada item es un abogado: p.mb-0 = nombre, el primer p.text-secondary sin "year"
# = estudio, y el link es /lawyer/. Tier_Lawyer = número de band o nombre de categoría.
EXTRACTOR = r"""
() => {
  const blocks = [...document.querySelectorAll('li')].filter(li => {
    const h3 = li.querySelector('h3');
    return h3 && li.querySelector('cmb-selectable-list-item') && li.querySelector('a[href*="/lawyer/"]');
  });
  const rows = [];
  const seen = new Set();
  blocks.forEach(li => {
    const htext = li.querySelector('h3').textContent.trim();
    const m = htext.match(/Band\s*(\d+)/i);
    const tier = m ? String(parseInt(m[1])) : htext;
    li.querySelectorAll('cmb-selectable-list-item').forEach(it => {
      const href = it.querySelector('a[href*="/lawyer/"]')?.getAttribute('href') || '';
      if (!href || seen.has(href)) return;  // solo abogados (firmas usan /department/); sin duplicar
      seen.add(href);
      const name = it.querySelector('p.mb-0')?.textContent.trim();
      const secs = [...it.querySelectorAll('p.text-secondary')].map(p => p.textContent.trim());
      const firm = secs.find(t => !/year/i.test(t)) || '';
      if (name) rows.push({ tier, lawyer: name, firm, href });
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
    seen, out = set(), []
    for s in slugs:
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def open_lawyers_tab(page):
    """Hace scroll para forzar el lazy-load de las pestañas y abre 'Lawyers N'.
    Devuelve True si encontró y clickeó la pestaña de abogados."""
    for y in range(0, 3000, 500):
        page.evaluate(f"window.scrollTo(0,{y})")
        page.wait_for_timeout(150)
    page.wait_for_timeout(400)
    clicked = page.evaluate(
        r"""() => {
          const t = [...document.querySelectorAll('button[role=tab]')]
            .find(e => /Lawyers\s*\d/i.test(e.textContent) && e.offsetParent !== null);
          if (t) { t.click(); return true; }
          return false;
        }"""
    )
    if clicked:
        try:
            page.wait_for_selector('a[href*="/lawyer/"]', timeout=8000)
        except Exception:
            pass
        page.wait_for_timeout(700)
    return clicked


def scrape(year, country, headless=True, limit=None):
    cfg = COUNTRIES[country]
    pais, loc = cfg["pais"], cfg["loc"]
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        ctx = browser.new_context(
            user_agent=("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"),
            viewport={"width": 1400, "height": 1000},
        )
        page = ctx.new_page()
        areas = discover_practice_areas(page, country, loc)
        if limit:
            areas = areas[:limit]
        print(f"Practice areas {pais} (Chambers): {len(areas)}", file=sys.stderr)
        for i, slug in enumerate(areas, 1):
            url = f"{BASE}/legal-rankings/{slug}?l=en-GB"
            data = {"h1": slug, "rows": []}
            for attempt in range(3):
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    page.wait_for_selector("cmb-selectable-list-item", timeout=20000)
                    open_lawyers_tab(page)
                    data = page.evaluate(EXTRACTOR)
                    break  # la página cargó; puede tener 0 abogados legítimamente
                except Exception as e:
                    print(f"  reintento {attempt+1} {slug}: {e}", file=sys.stderr)
                    page.wait_for_timeout(1500)
            seg = data["h1"]
            for r in data["rows"]:
                results.append({
                    "Año": year,
                    "Pais": pais,
                    "Tier_Lawyer": r["tier"],
                    "Segment": seg,
                    "Title": r["firm"],
                    "Lawyer": r["lawyer"],
                    "Ranking": "Chambers",
                })
            print(f"[{i}/{len(areas)}] {seg}: {len(data['rows'])} abogados", file=sys.stderr)
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2027)
    ap.add_argument("--country", default="peru", choices=list(COUNTRIES))
    ap.add_argument("--out", default=None)
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    out = a.out or f"data/chambers_lawyers_{a.country}.csv"
    rows = scrape(a.year, a.country, headless=not a.headed, limit=a.limit)

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Año", "Pais", "Tier_Lawyer", "Segment", "Title", "Lawyer", "Ranking"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nTOTAL: {len(rows)} filas -> {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
