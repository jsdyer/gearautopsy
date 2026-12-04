"""Validate the curated FCC exhibit metadata and build Gear Autopsy."""
from datetime import date
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

from public_pages import publish_pages

ROOT = Path(__file__).resolve().parents[1]
source = json.loads((ROOT / 'data/devices.json').read_text())
seen = set()
kinds = {'Internal photos', 'External photos', 'Test report', 'User manual', 'ID label'}
for device in source['devices']:
    identity = device['id']
    if not re.fullmatch(r'[A-Z0-9][A-Z0-9-]{3,18}', identity) or identity in seen:
        raise ValueError(f'Unexpected FCC ID: {identity}')
    seen.add(identity)
    if not device['exhibits'] or date.fromisoformat(device['reviewed']) > date.fromisoformat(source['reviewed']):
        raise ValueError(f'Empty or undated record: {identity}')
    date.fromisoformat(device['date'])
    document_ids=set()
    index = urlsplit(device['index'])
    if index.scheme != 'https' or index.netloc != 'fccid.io' or index.path != '/' + identity:
        raise ValueError(f'Unverified source: {device["index"]}')
    for exhibit in device['exhibits']:
        if exhibit['id'] in document_ids or date.fromisoformat(exhibit['available']) > date.fromisoformat(device['reviewed']):
            raise ValueError(f'Duplicate or unreleased exhibit: {identity}')
        document_ids.add(exhibit['id'])
        mirror = urlsplit(exhibit['mirror'])
        if (not re.fullmatch(r'\d{6,9}', exhibit['id']) or exhibit['kind'] not in kinds
                or mirror.scheme != 'https' or mirror.netloc != 'fccid.io'
                or not mirror.path.startswith('/' + identity + '/')
                or not mirror.path.endswith('-' + exhibit['id'])):
            raise ValueError(f'Unverified exhibit: {exhibit}')
        exhibit['official'] = 'https://apps.fcc.gov/eas/GetApplicationAttachment.html?id=' + exhibit['id']

dist = ROOT / 'dist'
shutil.rmtree(dist, ignore_errors=True)
shutil.copytree(ROOT / 'web', dist)
publish_pages(dist, (dist / 'index.html').read_text(encoding='utf-8'), json.loads((ROOT / 'tool.json').read_text()), source)
(dist / 'catalogue.json').write_text(json.dumps(source, ensure_ascii=False, separators=(',', ':')))
(dist / '.nojekyll').touch()
print(f'{len(seen)} devices, {sum(len(item["exhibits"]) for item in source["devices"])} linked exhibits')
