#!/usr/bin/env python3
"""
Scraper de rankings Legal 500 - Perú (practice areas).
Recorre cada practice area de https://www.legal500.com/c/peru/practice-areas
y extrae las firmas por tier.

Salida: legal500_peru.csv con columnas
  Año, Tier, Segment, Title, Ranking, URL, Firms_to_watch

Uso:
  python3 scrape_legal500.py --year 2027
"""
import argparse, csv, json, sys, time
from playwright.sync_api import sync_playwright

BASE = "https://www.legal500.com"
INDEX = f"{BASE}/c/peru/practice-areas"

# JS que corre en cada página de practice area. Devuelve las firmas por tier.
# - Los tiers reales vienen numerados en un <h3 class="sr-only">Tier N</h3>.
# - El bloque "Tier 0" que aparece ANTES del Tier 1 es un spotlight publicitario -> se excluye.
# - El bloque "Tier 0" que aparece DESPUÉS del último tier numerado son las "Firms to watch"
#   -> se etiqueta como (tier máximo + 1).
EXTRACTOR = r"""
() => {
  const blocks = [...document.querySelectorAll('ul')]
    .filter(ul => ul.querySelector('h4') && ul.querySelector('a[href*="/rankings/ranking/"]'))
    .map(ul => {
      const sr = ul.querySelector('h3.sr-only')?.textContent.trim() || '';
      const m = sr.match(/Tier\s*(\d+)/i);
      const tierNum = m ? parseInt(m[1]) : null;
      const firms = [...ul.querySelectorAll('li')].map(li => {
        const h4 = li.querySelector('h4');
        const a = li.querySelector('a[href*="/rankings/ranking/"]');
        return { name: h4 ? h4.textContent.trim().replace(/\s+/g, ' ') : null,
                 url: a ? a.getAttribute('href') : null };
      }).filter(f => f.name);
      return { tierNum, firms };
    });
  const numbered = blocks.filter(b => b.tierNum >= 1);
  const maxTier = numbered.length ? Math.max(...numbered.map(b => b.tierNum)) : 0;
  const firstNumIdx = blocks.findIndex(b => b.tierNum >= 1);
  const rows = [];
  blocks.forEach((b, idx) => {
    let tierLabel;
    if (b.tierNum >= 1) { tierLabel = b.tierNum; }
    else { if (idx < firstNumIdx) return; tierLabel = maxTier + 1; }  // trailing = Firms to watch
    b.firms.forEach(f => rows.push({ tier: tierLabel, ftw: b.tierNum === 0, title: f.name, url: f.url }));
  });
  return { h1: document.querySelector('h1')?.textContent.trim(), maxTier, rows };
}
"""


def get_practice_area_urls(page):
    page.goto(INDEX, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(2500)
    hrefs = page.eval_on_selector_all(
        'a[href*="/c/peru/"]',
        """els => els.map(a => a.getAttribute('href'))"""
    )
    skip = ("practice-areas", "editorial", "/firms", "lawyers", "methodology",
            "about", "leading-rankings", "market-overview", "directory", "hall-of-fame")
    seen, urls = set(), []
    for h in hrefs:
        if not h or any(s in h for s in skip):
            continue
        # solo practice areas (una o dos secciones tras /c/peru/)
        tail = h.split("/c/peru/")[-1].strip("/")
        if not tail or tail.count("/") > 1:
            continue
        if h not in seen:
            seen.add(h)
            urls.append(h)
    return urls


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
        urls = get_practice_area_urls(page)
        if limit:
            urls = urls[:limit]
        print(f"Practice areas encontradas: {len(urls)}", file=sys.stderr)
        for i, href in enumerate(urls, 1):
            url = BASE + href
            for attempt in range(3):
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    page.wait_for_selector('a[href*="/rankings/ranking/"]', timeout=20000)
                    page.wait_for_timeout(1200)
                    data = page.evaluate(EXTRACTOR)
                    if data["rows"]:
                        break
                except Exception as e:
                    print(f"  reintento {attempt+1} {href}: {e}", file=sys.stderr)
                    page.wait_for_timeout(1500)
            seg = data["h1"]
            for r in data["rows"]:
                results.append({
                    "Año": year,
                    "Tier": r["tier"],
                    "Segment": seg,
                    "Title": r["title"],
                    "Ranking": "Legal 500",
                    "URL": BASE + r["url"] if r["url"] else "",
                    "Firms_to_watch": int(r["ftw"]),
                })
            print(f"[{i}/{len(urls)}] {seg}: {len(data['rows'])} firmas (maxTier={data['maxTier']})",
                  file=sys.stderr)
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2027)
    ap.add_argument("--out", default="data/legal500_peru.csv")
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    rows = scrape(a.year, headless=not a.headed, limit=a.limit)
    
    # Asegurar que la carpeta data existe
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    
    # Escribir localmente a CSV
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Año", "Tier", "Segment", "Title", "Ranking", "URL", "Firms_to_watch"])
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
            ws = sh.worksheet("Legal 500 Firms")
            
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
                    r["URL"] or "",  # Work Highlights
                    r["Ranking"]
                ])
            ws.append_rows(sheet_rows, value_input_option="RAW")
            print(f"Subido exitosamente a Google Sheets ('Legal 500 Firms'): {len(sheet_rows)} filas.", file=sys.stderr)
        else:
            print(f"No se encontró tools.json en {creds_path}, omitiendo subida a Google Sheets.", file=sys.stderr)
    except Exception as e:
        print(f"Error subiendo a Google Sheets: {e}", file=sys.stderr)



if __name__ == "__main__":
    main()
