#!/usr/bin/env python3
"""
Scraper de rankings Leaders League - multi-país (law firms).
Descubre los rankings de cada país vía la API pública
(https://api.leadersleague.com/ranking?country=<uuid>), filtra los de tipo
"law firm" del año pedido y extrae las firmas por nivel desde la página
server-rendered (https://www.leadersleague.com/en/rankings/<slug>).

Niveles -> Tier (verificado contra los datos históricos de Perú en el sheet):
  Leading=1, Excellent=2, Highly recommended=3, Recommended=4, Valuable practice=5

Salida: leadersleague_uy_cr.csv con columnas
  Año, Pais, Tier, Segment, Title, Ranking

Uso:
  python3 scrape_leadersleague.py --year 2026 --countries uruguay costa-rica
"""
import argparse, csv, os, re, sys
from playwright.sync_api import sync_playwright

WWW = "https://www.leadersleague.com"
API = "https://api.leadersleague.com"

# uuid = id de país en la API (endpoint /country)
COUNTRIES = {
    "uruguay": {"pais": "Uruguay", "uuid": "e952a9a8-6d5d-48b4-84fd-e4b66a6cc81e"},
    "costa-rica": {"pais": "Costa Rica", "uuid": "4dd11fac-56c4-47f8-8e08-65f9d9e9a65f"},
    "panama": {"pais": "Panamá", "uuid": "779f7696-341c-45b6-b706-921fc84901cc"},
    "peru": {"pais": "Perú", "uuid": "a87b0025-fa37-4ec0-a246-996df3d762f8"},
}

LEVEL_MAP = {
    "leading": 1,
    "excellent": 2,
    "highly recommended": 3,
    "recommended": 4,
    "valuable practice": 5,
}

# Extractor por página de ranking: cada nivel es un <section class="ranking">
# con <h2 class="ranking--level--title"> y una <div class="ranking--line"> por firma.
EXTRACTOR = r"""
() => {
  const rows = [];
  document.querySelectorAll('section.ranking').forEach(sec => {
    const lvl = sec.querySelector('.ranking--level--title')?.textContent.trim();
    if (!lvl) return;
    sec.querySelectorAll('.ranking--line').forEach(line => {
      const h3 = line.querySelector('h3');
      const name = h3 ? h3.textContent.trim().replace(/\s+/g, ' ') : null;
      if (name) rows.push({ level: lvl, title: name });
    });
  });
  return { h1: document.querySelector('h1')?.textContent.trim(), rows };
}
"""


def discover_rankings(req, country_uuid, year):
    """Lista los rankings law-firm del país y año vía la API pública.
    Devuelve [(slug, segment)] tomando el seo en_US de cada edición."""
    out = []
    page_num = 1
    while True:
        r = req.get(f"{API}/ranking", params={
            "country": country_uuid, "perpage": 100, "page": page_num,
        })
        d = r.json()
        for item in d.get("data", []):
            for content in item.get("contents", []):
                if str(content.get("year", ""))[:4] != str(year):
                    continue
                en = next((s for s in content.get("seos", [])
                           if s.get("lang") == "en_US" and s.get("status") == "PUB"), None)
                if not en or "-law-firm-" not in en["slug"]:
                    continue
                # título tipo "Arbitration - Law firm - Uruguay - 2026" -> segment "Arbitration"
                segment = re.split(r"\s+-\s+Law firm", en.get("title") or "", flags=re.I)[0].strip()
                out.append((en["slug"], segment or en["slug"]))
        if page_num >= int(d.get("lastpage") or 1):
            break
        page_num += 1
    # de-dup preservando orden
    seen, dedup = set(), []
    for slug, seg in out:
        if slug not in seen:
            seen.add(slug)
            dedup.append((slug, seg))
    return dedup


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
            rankings = discover_rankings(ctx.request, cfg["uuid"], year)
            if limit:
                rankings = rankings[:limit]
            print(f"[{pais}] rankings law-firm {year} (Leaders League): {len(rankings)}", file=sys.stderr)
            for i, (slug, seg) in enumerate(rankings, 1):
                url = f"{WWW}/en/rankings/{slug}"
                data = {"h1": slug, "rows": []}
                for attempt in range(3):
                    try:
                        page.goto(url, wait_until="domcontentloaded", timeout=60000)
                        page.wait_for_selector("section.ranking .ranking--line", timeout=20000)
                        page.wait_for_timeout(900)
                        data = page.evaluate(EXTRACTOR)
                        if data["rows"]:
                            break
                    except Exception as e:
                        print(f"  reintento {attempt+1} {slug}: {e}", file=sys.stderr)
                        page.wait_for_timeout(1500)
                for idx, r in enumerate(data["rows"]):
                    tier = LEVEL_MAP.get(r["level"].strip().lower())
                    if tier is None:
                        tier = max(LEVEL_MAP.values()) + 1
                        print(f"  aviso: nivel desconocido '{r['level']}' en {slug} -> Tier {tier}",
                              file=sys.stderr)
                    results.append({
                        "Año": year,
                        "Pais": pais,
                        "Tier": tier,
                        "Segment": seg,
                        "Title": r["title"],
                        "Ranking": "Leaders League",
                    })
                print(f"[{pais} {i}/{len(rankings)}] {seg}: {len(data['rows'])} firmas", file=sys.stderr)
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2026)
    ap.add_argument("--countries", nargs="+", default=["uruguay", "costa-rica"],
                    choices=sorted(COUNTRIES))
    ap.add_argument("--out", default="data/leadersleague_uy_cr.csv")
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
