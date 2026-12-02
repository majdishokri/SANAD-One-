"""Local, read-only challenge asset audit; not a submission generator."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

REQUIRED = ('Train.csv', 'Test.csv', 'SampleSubmission.md', 'StarterNotebook.ipynb', 'SourceManifest.csv', 'AllowedDatasets.csv')


def read_table(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        if not headers or len(set(headers)) != len(headers) or any(not h for h in headers):
            raise ValueError('invalid CSV headers')
        rows = list(reader)
        if any(None in r or None in r.values() for r in rows):
            raise ValueError('malformed CSV row')
    return headers, rows


def sha256_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def audit(root, id_column=None, filename_column=None, sha_column=None):
    root = Path(root).resolve()
    result = {'status': 'blocked', 'files': {}, 'missing': [], 'errors': [], 'checks': {}, 'scope': 'local assets only; no model inference or official scoring'}
    for name in REQUIRED:
        p = root / name
        if not p.is_file():
            result['missing'].append(name)
            continue
        result['files'][name] = {'bytes': p.stat().st_size, 'sha256': sha256_file(p)}
    if result['missing']:
        return result
    try:
        for name in ('Train.csv', 'Test.csv', 'SourceManifest.csv', 'AllowedDatasets.csv'):
            headers, rows = read_table(root / name)
            result['files'][name].update(columns=headers, rows=len(rows))
        notebook = json.loads((root / 'StarterNotebook.ipynb').read_text(encoding='utf-8-sig'))
        if not isinstance(notebook.get('cells'), list) or notebook.get('nbformat') != 4:
            raise ValueError('invalid starter notebook')
        result['checks']['starter_notebook_cells'] = len(notebook['cells'])
        sample = (root / 'SampleSubmission.md').read_text(encoding='utf-8-sig')
        result['checks']['sample_evidence_headers'] = sum(line.strip() == '### Evidence' for line in sample.splitlines())
        if not result['checks']['sample_evidence_headers']:
            raise ValueError('sample has no Evidence headings; inspect official format')
        if not all((id_column, filename_column, sha_column)):
            result['status'] = 'schema_review_required'
            return result
        _, test = read_table(root / 'Test.csv')
        if id_column not in result['files']['Test.csv']['columns']:
            raise ValueError('unknown test ID column')
        ids = [r[id_column].strip() for r in test]
        if not ids or any(not i for i in ids) or len(ids) != len(set(ids)):
            raise ValueError('empty or duplicate Test IDs')
        result['checks']['unique_test_ids'] = len(ids)
        headers, manifest = read_table(root / 'SourceManifest.csv')
        if filename_column not in headers or sha_column not in headers:
            raise ValueError('unknown manifest columns')
        sources = (root / 'sources').resolve()
        counts = {'verified': 0, 'missing': 0, 'hash_mismatch': 0, 'invalid': 0}
        for row in manifest:
            name, expected = row[filename_column], row[sha_column].strip().lower()
            target = (sources / name).resolve()
            if not name or not target.is_relative_to(sources) or len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
                counts['invalid'] += 1
            elif not target.is_file():
                counts['missing'] += 1
            elif sha256_file(target) != expected:
                counts['hash_mismatch'] += 1
            else:
                counts['verified'] += 1
        result['checks']['manifest'] = counts
        if manifest and counts['verified'] == len(manifest):
            result['status'] = 'assets_verified'
    except (OSError, ValueError, TypeError, KeyError, AttributeError, csv.Error) as exc:
        result['errors'].append(str(exc))
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('root', type=Path)
    p.add_argument('--id-column')
    p.add_argument('--filename-column')
    p.add_argument('--sha-column')
    a = p.parse_args()
    result = audit(a.root, a.id_column, a.filename_column, a.sha_column)
    print(json.dumps(result, indent=2))
    if result['status'] != 'assets_verified':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
