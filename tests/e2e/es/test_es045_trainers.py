"""Construit es-maint avec des sentinelles privées dans une copie temporaire."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from scripts.audit_es016_preparation import snapshot
from scripts.check_translation_integrity import load_last_wins
from src.core.es045_gender import PRODUCTION_USES, make_script, ptr, validate_reader
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from tests.unit.test_es045_long_dialogues import ROWS, condensed_probe

ROOT = Path(__file__).resolve().parents[3]
TRAINERS = {
    0x01F31CBA: r'Primera sonda de entrenador\nFin de la primera prueba larga',
    0x01F31CEF: 'Segunda sonda de entrenador',
    0x01F352F0: r'Tercera sonda<0xFB>Prueba del tercer campo\nFin de la tercera prueba',
    0x01F35323: 'Cuarta sonda del campo de derrota',
}


@pytest.mark.rom
@pytest.mark.private_build
def test_production_es045_matches_every_live_reader():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    path = ROOT / 'output/roms/GenedRom-es-maint.gba'
    if not os.environ.get('ES045_PROBE_REPORT'):
        subprocess.run(['make', 'build-es-maint', f'PYTHON={sys.executable}'], cwd=ROOT, check=True)
    built = path.read_bytes()
    analysis = ROOT / 'docs/analysis/es'
    preparation = json.loads((analysis / '045_PREPARATION.json').read_text())['entrees']
    report = json.loads((analysis / '045_TRAITEMENT.json').read_text())['entrees']
    texts, _ = load_last_wins(ROOT / 'languages/es-maint/combined_es-maint.txt')
    records = []
    assert len(preparation) == len(report) == 396
    for origin, entry in zip(preparation, report):
        assert origin['offset'] == entry['offset']
        key = int(entry['offset'], 16)
        if entry['decision'] == 'exclu':
            assert key not in texts
            continue
        raw = TextEncoder.encode_pokemon(texts[key].replace(r'\n', '\n'), SPANISH_GLYPH_CHARS)
        original = snapshot(source, key)
        commands = snapshot(raw, 0)['commands']
        assert [c['hex'] for c in commands] == [c['hex'] for c in original['commands']]
        sites = [int(site, 16) for site in entry['lecteurs']]
        for site in sites:
            assert source[site:site + 4] == ptr(key)
            target = int.from_bytes(built[site:site + 4], 'little') - 0x08000000
            assert built[target:target + len(raw)] == raw, (entry['offset'], hex(site))
        for hit in origin['motifs_interieurs']:
            site = int(hit['site'], 16)
            assert built[site:site + 4] == source[site:site + 4]
        if origin['motifs_interieurs']:
            end = key + original['bytes_including_ff']
            assert built[key:end] == source[key:end]
        record = dict(key=key, pointers=sites, expected_hex=raw.hex(), commands=commands)
        if use := PRODUCTION_USES.get(key):
            msg, tail = validate_reader(source, source, key, use)
            hook = use.reader + 4
            start = int.from_bytes(built[hook + 1:hook + 5], 'little') - 0x08000000
            expected = make_script(start, use, msg, tail)
            assert built[hook:hook + 5] == b'\x05' + ptr(start)
            assert built[start:start + len(expected)] == expected
            record.update(
                producer=use.producer,
                buffers={str(index + 2): {
                    'words': words,
                    'hex': [TextEncoder.encode_pokemon(word, SPANISH_GLYPH_CHARS).hex()
                            for word in words],
                } for index, _, _, words in use.buffers},
            )
        records.append(record)
    assert len(records) == 395
    for cmd in (0x01E57D3A, 0x01E89C7A):
        assert built[cmd - 4:cmd + 12] == source[cmd - 4:cmd + 12]
        assert built[cmd + 20:cmd + 24] == source[cmd + 20:cmd + 24]
    audit = json.loads((ROOT / 'languages/pt/data/pt70_audit.json').read_text())
    marlon = next(row for row in audit['entries'] if int(row['offset'], 16) == 0x01F31CEF)
    for match in marlon['pcm_matches']:
        start = match['wave_base']
        end = start + 16 + int.from_bytes(source[start + 12:start + 16], 'little')
        assert built[start:end] == source[start:end]
    if dest := os.environ.get('ES045_PROBE_REPORT'):
        Path(dest).write_text(json.dumps({'rom': str(path), 'records': records, 'production': True}))


def verify_probes(root, texts, uses):
    source = (root / 'input/roms/englishrom.gba').read_bytes()
    path = root / 'output/roms/GenedRom-es-maint.gba'
    built = path.read_bytes()
    audit = json.loads((root / 'languages/pt/data/pt70_audit.json').read_text())
    pt = {int(row['offset'], 16): row for row in audit['entries']}
    records = []
    for key, text in texts.items():
        raw = TextEncoder.encode_pokemon(text.replace(r'\n', '\n'), SPANISH_GLYPH_CHARS)
        commands = [entry['hex'] for entry in snapshot(source, key)['commands']]
        assert len(raw) <= 512
        target_commands = snapshot(raw, 0)['commands']
        assert [entry['hex'] for entry in target_commands] == commands
        if key in uses:
            sites = [uses[key].reader]
        elif key in TRAINERS:
            sites = pt[key]['references']
        else:
            sites = ROWS[key]['pointer_offsets']
        for site in sites:
            target = int.from_bytes(built[site:site + 4], 'little') - 0x08000000
            assert source[site:site + 4] == (0x08000000 + key).to_bytes(4, 'little')
            assert built[target:target + len(raw)] == raw, f'{key:#010x} au lecteur {site:#010x}'
            if key in TRAINERS:
                end = key + len(bytes.fromhex(pt[key]['source_hex']))
                assert target != key and len(raw) > end - key
                assert built[key:end] == source[key:end]
        record = dict(key=key, pointers=sites, expected_hex=raw.hex(), commands=target_commands)
        if key in uses:
            use = uses[key]
            record.update(producer=use.producer, spanish=use.spanish,
                          spanish_hex=[TextEncoder.encode_pokemon(word, SPANISH_GLYPH_CHARS).hex()
                                       for word in use.spanish])
        records.append(record)
    for cmd in (0x01E57D3A, 0x01E89C7A):
        assert built[cmd - 4:cmd + 12] == source[cmd - 4:cmd + 12]
        assert built[cmd + 20:cmd + 24] == source[cmd + 20:cmd + 24]
    for match in pt[0x01F31CEF]['pcm_matches']:
        wave = match['wave_base']
        end = wave + 16 + int.from_bytes(source[wave + 12:wave + 16], 'little')
        assert built[wave:end] == source[wave:end]
    return {'rom': str(path), 'records': records}


@pytest.mark.rom
@pytest.mark.private_build
@pytest.mark.slow
def test_make_build_with_temporary_es045_probes(tmp_path):
    from src.core.es045_gender import USES as uses

    for directory in ('docs', 'patches', 'input'):
        (tmp_path / directory).symlink_to(ROOT / directory, target_is_directory=True)
    # Les scripts résolvent __file__ pour déterminer la racine du build.
    for directory in ('scripts', 'src'):
        shutil.copytree(ROOT / directory, tmp_path / directory)
    shutil.copytree(ROOT / 'languages', tmp_path / 'languages')
    shutil.copy2(ROOT / 'Makefile', tmp_path / 'Makefile')
    # Le pilote régénère les caches absents et remplace un CSV périmé.
    # Les extraits existants sont lus dans leur emplacement initial.
    output = ROOT / 'output'
    caches = list((output / 'extracted/extracted_texts').glob('*rom_texts.json'))
    differences = output / 'differences'
    if (differences / 'pointer_text_differences.json').exists():
        caches.extend(differences.glob('*.json'))
    caches.extend((output / 'translation').glob('generic_base_trilingual.csv'))
    for cache in caches:
        target = tmp_path / 'output' / cache.relative_to(output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(cache)
    probes = {key: condensed_probe(row) for key, row in ROWS.items()}
    source = (tmp_path / 'input/roms/englishrom.gba').read_bytes()
    for key in uses:
        probes[key] = condensed_probe({'source_hex': snapshot(source, key)['raw_hex']})
    probes.update(TRAINERS)
    probes[0x01F3068C] = ('Sonda<0xFB><0xFD><0x01> sabe<0xFA>cuidar de sí <0xFD><0x02>'
                          '<0xFB>Sonda<0xFA>Sonda<0xFB>Sonda<0xFC><0x08><0x18><0xFA>Fin')
    probes[0x01F3932D] = r'<0xFD><0x01> viene\ncon <0xFD><0x02><0xFA>por aquí'
    combined = tmp_path / 'languages/es-maint/combined_es-maint.txt'
    with combined.open('a', encoding='utf-8') as stream:
        for key, value in probes.items():
            stream.write(f'\n0x{key:08X}: {value}\n')
    protected = combined.with_name('protected_entries.yaml')
    manifest = yaml.safe_load(protected.read_text(encoding='utf-8'))
    manifest['entries'] = [row for row in manifest['entries']
                           if int(str(row['offset']), 0) not in probes]
    manifest['entries'].extend({'offset': hex(key), 'name': 'Sentinelle ES-045', 'expected': value}
                               for key, value in probes.items())
    protected.write_text(yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False), encoding='utf-8')
    subprocess.run(['make', 'build-es-maint', f'PYTHON={sys.executable}'], cwd=tmp_path, check=True)
    report = verify_probes(tmp_path, probes, uses)
    if dest := os.environ.get('ES045_PROBE_REPORT'):
        Path(dest).write_text(json.dumps(report), encoding='utf-8')
