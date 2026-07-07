#!/usr/bin/env python3
"""
Scraper de rankings Chambers and Partners - Perú.
Descubre las practice areas de Perú desde el nav de cualquier página de ranking
(patrón <slug>-peru-9:<id>:171:1) y extrae las firmas por "Band" (= Tier).

Salida: chambers_peru.csv con columnas
  Año, Tier, Segment, Title, Ranking, URL, Years_ranked

Uso:
  python3 scrape_chambers.py --year 2027
"""
import argparse, csv, re, sys
from playwright.sync_api import sync_playwright

BASE = "https://chambers.com"
SEED = f"{BASE}/legal-rankings/banking-finance-peru-9:6:171:1?l=en-GB"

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
      const yp = [...it.querySelectorAll('p.text-secondary')]
                   .map(p => p.textContent.trim()).find(t => /year/i.test(t)) || '';
      const href = it.querySelector('a[href*="/department/"]')?.getAttribute('href')
                || it.querySelector('a[href*="/ranked-lawyer/"]')?.getAttribute('href') || '';
      if (name) rows.push({ band, title: name, yrs: yp, href });
    });
  });
  return { h1: document.querySelector('h1')?.textContent.trim(), rows };
}
"""


def discover_practice_areas(page):
    page.goto(SEED, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_selector("cmb-selectable-list-item", timeout=25000)
    html = page.content()
    slugs = re.findall(r'legal-rankings/([a-z0-9-]+-peru-9:\d+:171:1)', html)
    # de-dup preservando orden
    seen, out = set(), []
    for s in slugs:
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def scrape(year, headless=True, limit=None):
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        ctx = browser.new_context(
            user_agent=("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"),
            viewport={"width": 1400, "height": 1000},
        )
        page = ctx.new_page()
        areas = discover_practice_areas(page)
        if limit:
            areas = areas[:limit]
        print(f"Practice areas Perú (Chambers): {len(areas)}", file=sys.stderr)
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
                    "Tier": r["band"],
                    "Segment": seg,
                    "Title": r["title"],
                    "Ranking": "Chambers",
                    "URL": BASE + r["href"] if r["href"] else "",
                    "Years_ranked": r["yrs"],
                })
            print(f"[{i}/{len(areas)}] {seg}: {len(data['rows'])} firmas", file=sys.stderr)
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2027)
    ap.add_argument("--out", default="data/chambers_peru.csv")
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    rows = scrape(a.year, headless=not a.headed, limit=a.limit)
    
    # Asegurar que la carpeta data existe
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    
    # Escribir localmente a CSV
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Año", "Tier", "Segment", "Title", "Ranking", "URL", "Years_ranked"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nTOTAL: {len(rows)} filas -> {a.out}", file=sys.stderr)

    # Subir a Google Sheets
    try:
        import gspread
        creds_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools.json")
        if os.path.exists(creds_path):
            print("Subiendo resultados a Google Sheets...", file=sys.stderr)
            gc = gspread.service_account(filename=creds_path)
            sh = gc.open_by_key("1vEVRL3jUO2ZFT0Dx_2ha15BYCoUGmgOHeMneacu0Vhg")
            ws = sh.worksheet("Chambers Firms")
            
            sheet_rows = []
            for r in rows:
                sheet_rows.append([
                    int(r["Año"]),
                    int(float(r["Tier"])) if r["Tier"] is not None else None,
                    r["Segment"],
                    r["Title"],
                    "",  # Description
                    "",  # Practice Head
                    "",  # Testimonials
                    "",  # Key Clients
                    r["Years_ranked"] or "",  # Work Highlights (holds Years_ranked)
                    r["Ranking"]
                ])
            ws.append_rows(sheet_rows, value_input_option="RAW")
            print(f"Subido exitosamente a Google Sheets ('Chambers Firms'): {len(sheet_rows)} filas.", file=sys.stderr)
        else:
            print(f"No se encontró tools.json en {creds_path}, omitiendo subida a Google Sheets.", file=sys.stderr)
    except Exception as e:
        print(f"Error subiendo a Google Sheets: {e}", file=sys.stderr)



if __name__ == "__main__":
    main()
