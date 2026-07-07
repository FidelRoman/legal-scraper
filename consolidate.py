#!/usr/bin/env python3
"""
Consolida los rankings historicos (2024-2026) del Excel con la data 2027
scrapeada (Legal 500 + Chambers) en un dataset largo unico y actualiza el Excel.

Genera:
  - consolidated_rankings.csv  (dataset largo para el dashboard: todos los años)
  - Firmas por Ranking - actualizado.xlsx  (Excel original + 2027 anexado)
"""
import csv, sys, shutil, re, unicodedata
from collections import defaultdict
import openpyxl

SRC_XLSX = "/Users/fidel/Desktop/Firmas por Ranking.xlsx"
OUT_XLSX = "/Users/fidel/Desktop/Firmas por Ranking - actualizado.xlsx"

# ---- Normalizacion de marcas (para seguir la evolucion cross-fuente/año) ----
def strip_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))

# Alias -> nombre canonico de marca. Cubre las variantes principales entre
# Legal 500 y Chambers y entre años.
ALIASES = {
    "echecopar": "Estudio Echecopar",
    "estudio echecopar": "Estudio Echecopar",
    "estudio echecopar - member firm of baker mckenzie international": "Estudio Echecopar",
    "estudio echecopar -member of baker mckenzie international": "Estudio Echecopar",
    "rodrigo": "Rodrigo, Elías & Medrano Abogados",
    "rodrigo, elias & medrano abogados": "Rodrigo, Elías & Medrano Abogados",
    "miranda & amado": "Miranda & Amado",
    "miranda & amado abogados": "Miranda & Amado",
    "payet, rey, cauvi, perez abogados": "Payet, Rey, Cauvi, Pérez Abogados",
    "philippi prietocarrizosa ferrero du & uria": "Philippi Prietocarrizosa Ferrero DU & Uría",
    "ppu": "Philippi Prietocarrizosa Ferrero DU & Uría",
    "hernandez & cia": "Hernández & Cía",
    "hernandez & cia abogados": "Hernández & Cía",
    "cms grau": "CMS Grau",
    "muniz, olaya, melendez, castro, ono & herrera abogados": "Muñiz",
    "muniz": "Muñiz",
    "rebaza, alcazar & de las casas": "Rebaza, Alcázar & De Las Casas",
    "dla piper peru": "DLA Piper Perú",
    "dla piper": "DLA Piper Perú",
    "dentons peru": "Dentons Perú",
    "dentons": "Dentons Perú",
    "garrigues": "Garrigues",
    "cuatrecasas": "Cuatrecasas",
    "damma legal advisors": "Damma Legal Advisors",
    "vodanovic": "Vodanovic",
    "santivanez abogados": "Santiváñez Abogados",
    "bullard falla ezcurra+": "Bullard Falla Ezcurra +",
    "bullard falla ezcurra +": "Bullard Falla Ezcurra +",
}

def canon_firm(name):
    if not name:
        return name
    n = re.sub(r'\s+', ' ', str(name).strip())
    key = strip_accents(n).lower().rstrip('.').strip()
    if key in ALIASES:
        return ALIASES[key]
    # normaliza ALL-CAPS (p.ej. "RODRIGO") a Title Case si aplica
    if n.isupper() and len(n) > 3:
        tc = n.title()
        key2 = strip_accents(tc).lower().rstrip('.').strip()
        return ALIASES.get(key2, tc)
    return n


HEADER = ["Año", "Tier", "Segment", "Title", "Description", "Practice Head",
          "Testimonials", "Key Clients", "Work Highlights", "Ranking"]

# Mapea el segment de cada fuente a una practice area canonica comun,
# para comparar una firma entre Legal 500 y Chambers en la "misma" area.
PRACTICE_MAP = {
    # Legal 500
    "banking and finance": "Banking & Finance",
    "bankruptcy and restructuring": "Bankruptcy / Restructuring",
    "capital markets": "Capital Markets",
    "competition and antitrust": "Competition / Antitrust",
    "compliance": "Compliance",
    "corporate and m&a": "Corporate / M&A",
    "data privacy": "Data Privacy",
    "dispute resolution: arbitration": "Dispute Resolution: Arbitration",
    "dispute resolution: litigation": "Dispute Resolution: Litigation",
    "dispute resolution: white-collar": "Dispute Resolution: White-Collar",
    "electricity": "Energy: Power / Electricity",
    "hydrocarbons": "Energy: Oil & Gas / Hydrocarbons",
    "mining": "Mining",
    "environment": "Environment",
    "insurance": "Insurance",
    "intellectual property": "Intellectual Property",
    "international trade (it&c)": "International Trade",
    "labour and employment": "Labour & Employment",
    "life sciences and healthcare": "Life Sciences & Healthcare",
    "projects and infrastructure": "Projects & Infrastructure",
    "public law and regulation": "Public Law",
    "real estate": "Real Estate",
    "tmt (technology, media and telecoms)": "TMT",
    "tax": "Tax",
    # Chambers
    "banking & finance": "Banking & Finance",
    "bankruptcy/restructuring": "Bankruptcy / Restructuring",
    "competition/antitrust": "Competition / Antitrust",
    "consumer law": "Consumer Law",
    "corporate/m&a": "Corporate / M&A",
    "dispute resolution: arbitration ": "Dispute Resolution: Arbitration",
    "dispute resolution: white-collar crime": "Dispute Resolution: White-Collar",
    "dispute resolution: most in demand arbitrators": "Dispute Resolution: Arbitrators (individuals)",
    "energy & natural resources: mining": "Mining",
    "energy & natural resources: oil & gas": "Energy: Oil & Gas / Hydrocarbons",
    "energy & natural resources: power": "Energy: Power / Electricity",
    "intellectual property ": "Intellectual Property",
    "international trade/wto": "International Trade",
    "labour & employment": "Labour & Employment",
    "life sciences": "Life Sciences & Healthcare",
    "projects": "Projects & Infrastructure",
    "public law": "Public Law",
    "real estate ": "Real Estate",
    "tmt (telecoms, media, technology)": "TMT",
}

def canon_practice(segment):
    key = re.sub(r'\s+', ' ', str(segment).strip()).lower()
    if "most in demand arbitrators" in key:
        return "Dispute Resolution: Arbitrators (individuals)"
    return PRACTICE_MAP.get(key, str(segment).strip())


def read_sheet(ws):
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or r[0] is None:
            continue
        rows.append(r)
    return rows


def load_scraped(fn, extra_col):
    out = []
    for r in csv.DictReader(open(fn, encoding="utf-8")):
        out.append(r)
    return out


def main():
    wb = openpyxl.load_workbook(SRC_XLSX)
    l500_ws = wb["Legal 500 Firms"]
    cham_ws = wb["Chambers Firms"]
    cons_ws = wb["Consolidado"]

    # --- data 2027 scrapeada ---
    l500_new = list(csv.DictReader(open("legal500_peru.csv", encoding="utf-8")))
    cham_new = list(csv.DictReader(open("chambers_peru.csv", encoding="utf-8")))

    # --- anexar 2027 a las hojas del Excel (col A..J) ---
    def append_rows(ws, newrows, extra_note):
        for r in newrows:
            note = r.get(extra_note, "")
            row = [int(r["Año"]), int(float(r["Tier"])), r["Segment"], r["Title"],
                   None, None, None, None, note or None, r["Ranking"]]
            ws.append(row)

    append_rows(l500_ws, l500_new, "URL")          # guarda URL en Work Highlights
    append_rows(cham_ws, cham_new, "Years_ranked")  # guarda "years ranked"
    append_rows(cons_ws, l500_new, "URL")
    append_rows(cons_ws, cham_new, "Years_ranked")
    wb.save(OUT_XLSX)
    print(f"Excel actualizado -> {OUT_XLSX}", file=sys.stderr)

    # --- dataset largo para el dashboard (todos los años, ambas fuentes) ---
    long_rows = []

    def add(year, tier, segment, title, source, extra=""):
        long_rows.append({
            "year": int(year), "source": source, "segment": str(segment).strip(),
            "practice": canon_practice(segment),
            "tier": int(float(tier)), "title": str(title).strip(),
            "firm": canon_firm(title), "extra": extra,
        })

    # historicos del Excel (Legal 500 + Chambers, 2024-2026)
    for r in read_sheet(l500_ws):
        if r[3] and r[0] and int(r[0]) < 2027:
            add(r[0], r[1] or 0, r[2], r[3], "Legal 500")
    for r in read_sheet(cham_ws):
        if r[3] and r[0] and int(r[0]) < 2027:
            add(r[0], r[1] or 0, r[2], r[3], "Chambers")
    # 2027 scrapeado
    for r in l500_new:
        add(r["Año"], r["Tier"], r["Segment"], r["Title"], "Legal 500",
            "Firms to watch" if r.get("Firms_to_watch") == "1" else "")
    for r in cham_new:
        add(r["Año"], r["Tier"], r["Segment"], r["Title"], "Chambers", r.get("Years_ranked", ""))

    with open("consolidated_rankings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["year", "source", "segment", "practice", "tier", "title", "firm", "extra"])
        w.writeheader()
        w.writerows(long_rows)

    print(f"Dataset largo -> consolidated_rankings.csv ({len(long_rows)} filas)", file=sys.stderr)
    yrs = defaultdict(lambda: defaultdict(int))
    for r in long_rows:
        yrs[r["source"]][r["year"]] += 1
    for s in yrs:
        print(f"  {s}: {dict(sorted(yrs[s].items()))}", file=sys.stderr)


if __name__ == "__main__":
    main()
