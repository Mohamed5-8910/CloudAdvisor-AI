from __future__ import annotations
import base64, csv, hashlib, io, shutil, sysconfig, tarfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
archive = root / 'work' / 'owlready2-0.51.tar.gz'
site = Path(sysconfig.get_paths()['purelib'])
prefix = 'owlready2-0.51/'
target = site / 'owlready2'
dist = site / 'owlready2-0.51.dist-info'
if target.exists() or dist.exists():
    raise SystemExit('Refusing to overwrite existing Owlready2 package files')
site_resolved = site.resolve()
installed = []
with tarfile.open(archive, 'r:gz') as tf:
    for member in tf.getmembers():
        if not member.isfile() or not member.name.startswith(prefix):
            continue
        rel = member.name[len(prefix):]
        if not rel or rel.startswith(('doc/', 'test/')) or '.egg-info/' in rel:
            continue
        if rel in {'setup.py','setup.cfg','setup_develop_mode.py','pyproject.toml','MANIFEST.in','PKG-INFO','README.rst','TODO.rst','.readthedocs.yaml','owlready2_optimized.c','owlready2_optimized.pyx'}:
            continue
        out = target / rel
        resolved = out.resolve()
        if site_resolved not in resolved.parents:
            raise SystemExit(f'Unsafe archive path: {rel}')
        out.parent.mkdir(parents=True, exist_ok=True)
        src = tf.extractfile(member)
        if src is None:
            continue
        with src, out.open('wb') as dst:
            shutil.copyfileobj(src, dst)
        installed.append(out)
    metadata = tf.extractfile(prefix + 'PKG-INFO')
    if metadata is None:
        raise SystemExit('Missing package metadata')
    dist.mkdir()
    (dist / 'METADATA').write_bytes(metadata.read())

(dist / 'INSTALLER').write_text('manual-source-install\n', encoding='utf-8')
(dist / 'top_level.txt').write_text('owlready2\n', encoding='utf-8')
(dist / 'WHEEL').write_text('Wheel-Version: 1.0\nGenerator: official-manual-source-install\nRoot-Is-Purelib: true\nTag: py3-none-any\n', encoding='utf-8')
rows = []
for file in installed:
    data = file.read_bytes()
    digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode('ascii')
    rows.append((file.relative_to(site).as_posix(), 'sha256=' + digest, str(len(data))))
for name in ['METADATA','INSTALLER','top_level.txt','WHEEL']:
    file = dist / name
    data = file.read_bytes()
    digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode('ascii')
    rows.append((file.relative_to(site).as_posix(), 'sha256=' + digest, str(len(data))))
rows.append(((dist / 'RECORD').relative_to(site).as_posix(), '', ''))
with (dist / 'RECORD').open('w', newline='', encoding='utf-8') as f:
    csv.writer(f).writerows(rows)
print(f'Installed Owlready2 0.51 manual pure-Python package files into {target}; Cython extension omitted; {len(installed)} files copied.')
