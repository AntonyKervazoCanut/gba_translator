"""Bilan F-1047 après D-1050 : aucune inconnue moteur n'est promue en preuve."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/analysis/es/013_QUALIFICATION.md'
RESIDUAL = ROOT / 'docs/analysis/es/013_RESIDUAL.json'
BASELINE = ROOT / 'docs/roms_baseline.json'


def _load():
    return (
        DOC.read_text(encoding='utf-8'),
        json.loads(RESIDUAL.read_text(encoding='utf-8')),
    )


def test_qualification_targets_canonical_rom_and_residual_report():
    # Arrange
    text, report = _load()
    english = json.loads(BASELINE.read_text(encoding='utf-8'))['roms']['englishrom']
    # Assert : même ROM EN que le rapport résiduel et la base de référence.
    assert report['source_sha256'] == english['sha256']
    assert english['sha256'] in text
    assert '013_PROVENANCE.md' in text and '013_RESIDUAL.md' in text


def test_residual_unknowns_stay_unknown_in_report():
    _, report = _load()
    deco = report['decorations']
    assert len(deco['keys']) == 54
    assert deco['window'] is None and deco['font'] is None
    assert deco['pixel_budget'] is None
    assert deco['external_header_consumer_proven'] is False
    assert len(report['unrooted_system']['keys']) == 6
    buffer = report['buffer']
    assert buffer['address'] == '0x02021D18'
    assert buffer['physical_capacity_proven'] is None
    assert buffer['contract_limit_unchanged'] == 512
    assert buffer['native_limit_check'] is False


def test_qualification_keeps_exclusions_and_certifies_nothing():
    text, report = _load()
    assert 'qualification\ninsuffisante pour lever les exclusions' in text
    assert 'Exclusions maintenues.' in text
    assert "sans certificat d'inaccessibilité ni injection" in text
    assert 'allocation physique et borne sûre non démontrées' in text
    assert '512 reste uniquement le plafond contractuel' in text
    assert 'Ni 110 ni 112 px certifiés' in text
    assert '0x4556F6 reste également exclu' in text
    for table in report['unrooted_system']['tables']:
        # Aucune racine LE32 vers la base ou l'intérieur des trois tables.
        assert table['base_references'] == []
        assert table['interior_references'] == []
        assert f"0x{int(table['offset'], 16):06X}" in text


def test_routes_final_decision_matches_residual_report():
    # Arrange
    routes = (ROOT / 'docs/analysis/es/013_ROUTES.md').read_text(encoding='utf-8')
    _, report = _load()
    final = routes.split('## Décision finale après F-1047', 1)
    # Assert : la clôture F-1044 garde les 60 exclusions conservatoires.
    assert len(final) == 2, 'décision finale F-1044 absente de 013_ROUTES.md'
    section = final[1]
    routed = 20 + 124 + 25 + 6
    assert f'**{routed} clés routées**' in section
    residual = len(report['decorations']['keys']) + len(report['unrooted_system']['keys'])
    assert residual == 60 and 'Ces 60 exclusions résiduelles, le fragment `4556F6`' in section
    assert '**conservatoires**' in section and '512 octets' in section
    for table in report['unrooted_system']['tables']:
        assert f"`{int(table['offset'], 16):06X}`" in section
