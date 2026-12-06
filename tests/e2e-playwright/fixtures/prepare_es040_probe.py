"""Construit la ROM de sentinelles dans le dossier temporaire passé en argument."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.core.text_codec import TextEncoder


def prepare(directory):
    for name in ('scripts', 'src', 'languages', 'patches'):
        shutil.copytree(ROOT / name, directory / name)
    for name in ('docs', 'input'):
        (directory / name).symlink_to(ROOT / name)
    output = directory / 'output'
    output.mkdir()
    for name in ('extracted', 'differences'):
        if (ROOT / 'output' / name).exists():
            shutil.copytree(ROOT / 'output' / name, output / name)

    language = directory / 'languages/es-maint'
    entries = json.loads((language / 'system_texts.json').read_text())['entries']
    words = 'Luna Nube Rosa Lago Cielo Roca Foca Pino Gato Lobo Vela Nido Faro Muro Seda Palo'.split()
    records = []
    with (language / 'combined_es-maint.txt').open('a') as combined:
        for entry in entries:
            if entry['offset'] not in {'0x01F00D23', '0x01F06C7F'}:
                continue
            pages = [words[0]]
            text = words[0]
            raw = bytes.fromhex(entry['source_hex'])
            for token in re.findall(rb'\xfc\x01.|[\xfa\xfb]', raw):
                text += ''.join(f'<0x{value:02X}>' for value in token)
                if token in (b'\xfa', b'\xfb'):
                    pages.append(words[len(pages)])
                    text += pages[-1]
            combined.write(f"\n{entry['offset']}: {text}\n")
            records.append(dict(key=entry['offset'], site=entry['pointer_offsets'][0],
                                pages=pages, hex=TextEncoder.encode_pokemon(text).hex()))
    subprocess.run([sys.executable, 'scripts/build_language.py', 'es-maint'],
                   cwd=directory, check=True)
    (directory / 'sentinelles.json').write_text(json.dumps(records))


if __name__ == '__main__':
    prepare(Path(sys.argv[1]).resolve())
