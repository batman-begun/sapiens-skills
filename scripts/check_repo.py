"""Structural checks only, no external dependencies."""
from pathlib import Path
import json, re, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
roles=json.loads((R/'PROJECT.json').read_text())['roles']
assert set(roles)==set('intent context knowledge constraints state artifacts verification evolution'.split())
for path in roles.values(): assert (R/path).is_file() and (R/path).stat().st_size, path
for s in json.loads((R/'catalog.json').read_text())['skills']:
    assert (R/s['entrypoint']).is_file(), s
for f in R.rglob('*.md'):
    for p in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        if '://' in p or p.startswith('#'): continue
        assert (f.parent/p.split('#')[0]).exists(), (f,p)
for f in R.rglob('*.svg'): ET.parse(f)
print('PASS: 8 roles, catalog entrypoints, Markdown links, SVG XML')
