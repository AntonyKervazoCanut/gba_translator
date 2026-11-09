"""Clôture D-1050 : la provenance absente ne certifie aucune capacité."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/analysis/es/013_PROVENANCE.md'
BASELINE = ROOT / 'docs/roms_baseline.json'


def test_provenance_record_targets_canonical_english_rom():
    # Arrange
    baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
    english = baseline['roms']['englishrom']
    # Act
    text = DOC.read_text(encoding='utf-8')
    # Assert : le constat vise la ROM EN canonique, pas une autre construction.
    assert english['sha256'] in text
    assert str(english['size_bytes']) in text


def test_provenance_record_never_promotes_absence_to_proof():
    text = DOC.read_text(encoding='utf-8')
    assert '**ne satisfait pas**' in text
    assert '**information\n   non fournie**' in text
    assert 'les exclusions restent en vigueur' in text
    assert "n'est ni relevé ni présenté comme capacité physique" in text
    for root in ('0x02021D18', '+0x14C', '0x457898', '0x457B80', '0x458F94'):
        assert root in text
