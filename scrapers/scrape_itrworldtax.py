#!/usr/bin/env python3
"""
Scraper de rankings ITR World Tax - multi-país.
Extrae las firmas por tier de cada área de práctica tributaria desde
https://www.itrworldtax.com/Jurisdiction/<pais>/Rankings/<id>

Salida: CSV con columnas
  Año, Pais, Tier, Segment, Title, Ranking

Uso:
  python3 scrape_itrworldtax.py --year 2026 --countries peru
  python3 scrape_itrworldtax.py --year 2026 --countries panama costa-rica uruguay
"""
import argparse, csv, os, sys
from playwright.sync_api import sync_playwright

BASE = "https://www.itrworldtax.com"

# id = número de la URL Jurisdiction/<slug>/Rankings/<id> (nav de jurisdicciones del sitio)
COUNTRIES = {
    "peru": {"pais": "Perú", "id": 45},
    "uruguay": {"pais": "Uruguay", "id": 46},
    "costa-rica": {"pais": "Costa Rica", "id": 101},
    "panama": {"pais": "Panamá", "id": 108},
}

# JS que corre sobre la página de rankings. Devuelve las firmas por tier de cada área.
# - Cada área es un <div class="panel rankings"> con su nombre en <h5 class="panel-title">.
# - Los tiers son divs dentro de .tierList con un <h6>Tier N</h6>; el número de la clase
#   css (tierN) NO es confiable: "Other notable" es tier4 en unas áreas y tier5 en otras
#   -> se usa el texto del <h6>.
# - Bloques sin número ("Other notable", "Active" en mercados sin tiers) se etiquetan como
#   (tier máximo del área + 1), igual que la convención de "Firms to watch" en Legal 500;
#   si el área no tiene tiers numerados quedan como Tier 1.
# - Los tiers 2+ están dentro de un div.collapse pero SÍ están en el DOM (no requiere clicks).
EXTRACTOR = r"""
() => {
  const rows = [];
  const segments = [];
  document.querySelectorAll('.panel.rankings').forEach(panel => {
    const seg = panel.querySelector('h5.panel-title')?.textContent.trim();
    if (!seg) return;
    const blocks = [...panel.querySelectorAll('.tierList h6')].map(h6 => {
      const label = h6.textContent.trim();
      const m = label.match(/Tier\s*(\d+)/i);
      const ul = h6.nextElementSibling;
      const firms = ul ? [...ul.querySelectorAll('li.list-group-item')].map(li => {
        const a = li.querySelector('a[href*="/Firm/"]');
        return { name: a ? a.textContent.trim().replace(/\s+/g, ' ') : null,
                 url: a ? a.getAttribute('href') : null };
      }).filter(f => f.name) : [];
      return { tierNum: m ? parseInt(m[1]) : null, label, firms };
    });
    const numbered = blocks.filter(b => b.tierNum >= 1);
    const maxTier = numbered.length ? Math.max(...numbered.map(b => b.tierNum)) : 0;
    blocks.forEach(b => {
      const tierLabel = b.tierNum >= 1 ? b.tierNum : maxTier + 1;
      b.firms.forEach(f => rows.push({ segment: seg, tier: tierLabel, label: b.label, title: f.name, url: f.url }));
    });
    segments.push({ segment: seg, maxTier });
  });
  return { segments, rows };
}
"""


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
            url = f"{BASE}/Jurisdiction/{country}/Rankings/{cfg['id']}"
            data = {"segments": [], "rows": []}
            for attempt in range(3):
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    page.wait_for_selector(".panel.rankings", timeout=20000)
                    page.wait_for_timeout(1200)
                    data = page.evaluate(EXTRACTOR)
                    if data["rows"]:
                        break
                except Exception as e:
                    print(f"  reintento {attempt+1} {country}: {e}", file=sys.stderr)
                    page.wait_for_timeout(1500)

            segments = data["segments"]
            if limit:
                segments = segments[:limit]
                keep = {s["segment"] for s in segments}
                data["rows"] = [r for r in data["rows"] if r["segment"] in keep]
            print(f"[{pais}] áreas encontradas: {len(segments)}", file=sys.stderr)
            for i, s in enumerate(segments, 1):
                n = sum(1 for r in data["rows"] if r["segment"] == s["segment"])
                print(f"[{pais} {i}/{len(segments)}] {s['segment']}: {n} firmas (maxTier={s['maxTier']})",
                      file=sys.stderr)
            for r in data["rows"]:
                results.append({
                    "Año": year,
                    "Pais": pais,
                    "Tier": r["tier"],
                    "Segment": r["segment"],
                    "Title": r["title"],
                    "Ranking": "ITR World Tax",
                })
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2026)
    ap.add_argument("--countries", nargs="+", default=["peru"], choices=sorted(COUNTRIES))
    ap.add_argument("--out", default="data/itrworldtax_peru.csv")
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
