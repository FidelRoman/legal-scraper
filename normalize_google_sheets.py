#!/usr/bin/env python3
"""
Normaliza el nombre de las firmas y de los sectores (practice areas/segments) en las distintas hojas de Google Sheets
utilizando las tablas 'Firms' (en la hoja 'Normalizar') y 'Segments' (en la hoja 'Segments') como mapeo base.
"""

import gspread
import sys
import os
import re
import unicodedata

# Agregar ruta para importar canon_firm de consolidate.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from consolidate import canon_firm, canon_practice
except ImportError:
    # Fallbacks si no se puede importar
    def canon_firm(name):
        return str(name).strip()
    def canon_practice(seg):
        return str(seg).strip()

SPREADSHEET_KEY = '1vEVRL3jUO2ZFT0Dx_2ha15BYCoUGmgOHeMneacu0Vhg'
CREDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools.json')

# Mapeos explícitos para las firmas que sabemos que faltan o tienen formatos especiales
MISSING_MAP = {
    'Campos | Arbitraje e Infraestructura': 'CAMPOS | Arbitraje e Infraestructura',
    'Campos / Arbitraje E Infraestructura': 'CAMPOS | Arbitraje e Infraestructura',
    'QA LEGAL': 'Quiñones Alayza Abogados',
    'CMS GRAU': 'CMS Grau',
    'RODRIGO': 'Rodrigo, Elías & Medrano Abogados',
    'Philippi Prietocarrizosa Ferrero Du & Uría': 'Philippi, Prietocarrizosa Ferrero DU & Uría',
    'Clarkemodet Peru': 'ClarkeModet Peru',
    'Estudio De La Flor, García Montufar Arata & Asociados Abogados': 'Estudio De la Flor, García Montufar Arata & Asociados Abogados',
    'Estudio Lazo & De Romaña': 'Lazo & De Romaña',
    'Lazo & De Romaña': 'Lazo & De Romaña',
    '+Value': '+Value',
    '+Laboral': '+Laboral',
    'DLA Piper LLP (US)': 'DLA Piper Perú',
    'Baker McKenzie LLP': 'Estudio Echecopar',
    'CMS': 'CMS Grau',
    'Vodanovic Legal': 'Vodanovic',
}

# Mapeos explícitos para los sectores que sabemos que faltan o tienen ligeras variaciones
MISSING_SEGMENTS_MAP = {
    'Capital Markets': 'Capital Markets',
    'Dispute Resolution: Arbitration': 'Dispute Resolution: Arbitration',
    'Dispute Resolution: Litigation': 'Dispute Resolution: Litigation',
    'Intellectual Property': 'Intellectual Property',
    'Real Estate': 'Real Estate',
    'Peru Best Litigation Support & Expert Witnesses LOCAL in Construction - Engineering': 'Litigation Support & Expert Witnesses in Construction - Engineering',
}

def main():
    print("Iniciando proceso de normalización general en Google Sheets...")
    
    # 1. Autenticar y abrir el Google Sheet
    gc = gspread.service_account(filename=CREDS_FILE)
    sh = gc.open_by_key(SPREADSHEET_KEY)
    
    # ------------------ SECCIÓN 1: NORMALIZACIÓN DE FIRMAS ------------------
    print("\n--- SECCIÓN 1: NORMALIZACIÓN DE FIRMAS ---")
    
    # 2. Corregir errores #NAME? en LeadersLeague Firms (fórmulas '=+ Value' y '=+ Laboral')
    print("1. Buscando y corrigiendo errores #NAME? en la hoja 'LeadersLeague Firms'...")
    ll_ws = sh.worksheet('LeadersLeague Firms')
    
    # Leemos la columna Title (Col D) con renderización de fórmula para encontrar '=+'
    ll_titles_formula = ll_ws.col_values(4, value_render_option='FORMULA')
    
    updates = []
    # Buscamos patrones '=+'
    for idx, formula in enumerate(ll_titles_formula):
        if formula and str(formula).strip().startswith('=+'):
            clean_val = str(formula).replace('=+', '').replace('=', '').strip()
            # Si limpiado es "Value" o "Laboral", anteponer '+' ya que es su nombre real
            if clean_val in ['Value', 'Laboral']:
                clean_val = '+' + clean_val
            print(f"  Fórmula encontrada en fila {idx+1}: '{formula}' -> Corrigiendo a texto plano: '{clean_val}'")
            updates.append({
                'range': f'D{idx+1}',
                'values': [[clean_val]]
            })
            
    if updates:
        # Hacemos una actualización batch
        ll_ws.batch_update(updates, value_input_option='RAW')
        print(f"  Se corrigieron {len(updates)} celdas de fórmulas con error #NAME?.")
    else:
        print("  No se encontraron errores de fórmula #NAME? en la columna Title.")

    # 3. Leer el mapeo de la pestaña 'Normalizar' (tabla Firms)
    print("2. Cargando mapeo de firmas desde la hoja 'Normalizar'...")
    norm_ws = sh.worksheet('Normalizar')
    norm_data = norm_ws.get_all_records()
    
    norm_map = {r['Title'].strip(): r['Firm normalized'].strip() for r in norm_data if r.get('Title')}
    print(f"  Mapeo de firmas cargado con {len(norm_map)} firmas.")

    # 4. Escanear hojas para identificar firmas faltantes en el mapeo
    print("3. Escaneando hojas de rankings para buscar firmas faltantes...")
    ranking_sheets = {
        'Legal 500 Firms': {'col': 4, 'header': 'Title'},
        'Chambers Firms': {'col': 4, 'header': 'Title'},
        'LeadersLeague Firms': {'col': 4, 'header': 'Title'},
        'Consolidado': {'col': 4, 'header': 'Title'},
        'Legal 500 Lawyers': {'col': 3, 'header': 'Firm'}
    }
    
    all_unique_titles = set()
    for ws_name, info in ranking_sheets.items():
        ws = sh.worksheet(ws_name)
        col_vals = [v.strip() for v in ws.col_values(info['col'])[1:] if v and v.strip()]
        all_unique_titles.update(col_vals)
        
    print(f"  Total de títulos únicos encontrados en todas las hojas: {len(all_unique_titles)}")
    
    # Considerar coincidencia case-insensitive y espacios
    def clean_key(s):
        return re.sub(r'\s+', ' ', s.strip()).lower()
        
    norm_map_clean = {clean_key(k): v for k, v in norm_map.items()}
    norm_vals_clean = {clean_key(v) for v in norm_map.values()}
    
    missing_titles = []
    for t in all_unique_titles:
        t_clean = clean_key(t)
        # Falta si no es clave exacta, ni val case-insensitive, ni valor normalizado directo
        if t not in norm_map and t_clean not in norm_map_clean and t_clean not in norm_vals_clean:
            missing_titles.append(t)
            
    print(f"  Firmas faltantes en la hoja 'Normalizar': {len(missing_titles)}")
    
    # 5. Agregar mapeo para las firmas faltantes
    if missing_titles:
        print("4. Generando nombres normalizados para firmas faltantes y actualizando 'Normalizar'...")
        new_rows = []
        for title in sorted(missing_titles):
            if title in MISSING_MAP:
                normalized = MISSING_MAP[title]
            elif clean_key(title) in norm_map_clean:
                normalized = norm_map_clean[clean_key(title)]
            else:
                normalized = canon_firm(title)
                
            print(f"  Faltante: '{title}' -> Normalizado: '{normalized}'")
            new_rows.append([title, normalized])
            norm_map[title] = normalized
            norm_map_clean[clean_key(title)] = normalized
            
        norm_ws.append_rows(new_rows, value_input_option='RAW')
        print(f"  Se agregaron {len(new_rows)} nuevas filas a la pestaña 'Normalizar'.")
    else:
        print("  No hay firmas faltantes en la hoja 'Normalizar'.")

    # 6. Normalizar y actualizar en batch las firmas en cada hoja
    print("5. Actualizando columnas con nombres de firmas normalizados en todas las hojas...")
    for ws_name, info in ranking_sheets.items():
        print(f"  Normalizando firmas en hoja '{ws_name}'...")
        ws = sh.worksheet(ws_name)
        
        all_vals = ws.col_values(info['col'])
        header = all_vals[0]
        rows_to_update = all_vals[1:]
        
        updated_vals = []
        changed_count = 0
        for idx, val in enumerate(rows_to_update):
            v_strip = val.strip() if val else ""
            if v_strip:
                norm_val = norm_map.get(v_strip)
                if not norm_val:
                    norm_val = norm_map_clean.get(clean_key(v_strip), v_strip)
                    
                if norm_val != val:
                    changed_count += 1
                updated_vals.append([norm_val])
            else:
                updated_vals.append([""])
                
        if changed_count > 0:
            col_letter = chr(64 + info['col'])
            range_str = f"{col_letter}2:{col_letter}{len(updated_vals) + 1}"
            ws.update(range_str, updated_vals, value_input_option='RAW')
            print(f"    -> Se actualizaron {changed_count} celdas en la hoja '{ws_name}'.")
        else:
            print(f"    -> Sin cambios requeridos en la hoja '{ws_name}'.")


    # ------------------ SECCIÓN 2: NORMALIZACIÓN DE SEGMENTOS ------------------
    print("\n--- SECCIÓN 2: NORMALIZACIÓN DE SEGMENTOS/SECTORES ---")
    
    # 7. Leer el mapeo de la pestaña 'Segments' (tabla Segments)
    print("6. Cargando mapeo de sectores desde la hoja 'Segments'...")
    seg_ws = sh.worksheet('Segments')
    seg_data = seg_ws.get_all_records()
    
    seg_map = {r['Segment'].strip(): r['Segment Normalized'].strip() for r in seg_data if r.get('Segment')}
    print(f"  Mapeo de sectores cargado con {len(seg_map)} sectores.")
    
    # 8. Escanear hojas para identificar segmentos faltantes
    print("7. Escaneando columnas Segment para buscar sectores faltantes...")
    ranking_sheets_segs = {
        'Legal 500 Firms': {'col': 3, 'header': 'Segment'},
        'Chambers Firms': {'col': 3, 'header': 'Segment'},
        'LeadersLeague Firms': {'col': 3, 'header': 'Segment'},
        'Consolidado': {'col': 3, 'header': 'Segment'}
    }
    
    all_unique_segs = set()
    for ws_name, info in ranking_sheets_segs.items():
        ws = sh.worksheet(ws_name)
        col_vals = [v.strip() for v in ws.col_values(info['col'])[1:] if v and v.strip()]
        all_unique_segs.update(col_vals)
        
    print(f"  Total de sectores únicos encontrados en todas las hojas: {len(all_unique_segs)}")
    
    seg_map_clean = {clean_key(k): v for k, v in seg_map.items()}
    seg_vals_clean = {clean_key(v) for v in seg_map.values()}
    
    missing_segs = []
    for s in all_unique_segs:
        s_clean = clean_key(s)
        if s not in seg_map and s_clean not in seg_map_clean and s_clean not in seg_vals_clean:
            missing_segs.append(s)
            
    print(f"  Sectores faltantes en la hoja 'Segments': {len(missing_segs)}")
    
    # 9. Agregar mapeo para los sectores faltantes
    if missing_segs:
        print("8. Generando nombres normalizados para sectores faltantes y actualizando 'Segments'...")
        new_seg_rows = []
        for seg in sorted(missing_segs):
            if seg in MISSING_SEGMENTS_MAP:
                normalized = MISSING_SEGMENTS_MAP[seg]
            elif clean_key(seg) in seg_map_clean:
                normalized = seg_map_clean[clean_key(seg)]
            else:
                normalized = canon_practice(seg)
                
            print(f"  Faltante: '{seg}' -> Normalizado: '{normalized}'")
            new_seg_rows.append([seg, normalized])
            seg_map[seg] = normalized
            seg_map_clean[clean_key(seg)] = normalized
            
        seg_ws.append_rows(new_seg_rows, value_input_option='RAW')
        print(f"  Se agregaron {len(new_seg_rows)} nuevas filas a la pestaña 'Segments'.")
    else:
        print("  No hay sectores faltantes en la hoja 'Segments'.")
        
    # 10. Normalizar y actualizar en batch los sectores en cada hoja
    print("9. Actualizando columnas Segment con nombres normalizados en todas las hojas...")
    for ws_name, info in ranking_sheets_segs.items():
        print(f"  Normalizando sectores en hoja '{ws_name}'...")
        ws = sh.worksheet(ws_name)
        
        all_vals = ws.col_values(info['col'])
        header = all_vals[0]
        rows_to_update = all_vals[1:]
        
        updated_vals = []
        changed_count = 0
        for idx, val in enumerate(rows_to_update):
            v_strip = val.strip() if val else ""
            if v_strip:
                norm_val = seg_map.get(v_strip)
                if not norm_val:
                    norm_val = seg_map_clean.get(clean_key(v_strip), v_strip)
                    
                if norm_val != val:
                    changed_count += 1
                updated_vals.append([norm_val])
            else:
                updated_vals.append([""])
                
        if changed_count > 0:
            col_letter = chr(64 + info['col'])
            range_str = f"{col_letter}2:{col_letter}{len(updated_vals) + 1}"
            ws.update(range_str, updated_vals, value_input_option='RAW')
            print(f"    -> Se actualizaron {changed_count} celdas en la hoja '{ws_name}'.")
        else:
            print(f"    -> Sin cambios requeridos en la hoja '{ws_name}'.")

    print("\n¡Proceso de normalización de firmas y sectores completado con éxito!")

if __name__ == '__main__':
    main()
