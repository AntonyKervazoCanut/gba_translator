"""F-875 : sous-ensemble natif ES-025 lu dans le rapport de traitement.

Aucune ROM, sauvegarde ou source n'est modifiée. Garde les valeurs livrées sans
commande ni pagination et d'au plus trois lignes, mesurables par GetStringWidth
(police 2, celle des descriptions et de la fenêtre de combat) sans contexte.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONTROL = {0xF7, 0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD}


def main() -> None:
    treatment = json.loads((ROOT / 'docs/analysis/es/025_TRAITEMENT.json').read_text())
    native = []
    for entry in treatment['entries']:
        if 'texte' not in entry or 'ability_id' in entry:
            continue
        raw = bytes.fromhex(entry['encoded_hex'])
        if set(raw[:-1]) & CONTROL or entry['texte'].count('\n') > 2:
            continue
        native.append({**entry, 'references': entry['references'][:1],
                       'budget_px': entry['budget']['max_width']})
    reports = ROOT / 'output/reports'
    reports.mkdir(parents=True, exist_ok=True)
    (reports / 'es025-native-subset.json').write_text(json.dumps(
        {'entries': native}, ensure_ascii=False, indent=1) + '\n')
    print(len(native), 'fenêtres natives')


if __name__ == '__main__':
    main()
