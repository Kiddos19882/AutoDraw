"""Derive a searchable evidence index; never upgrade a claim from a keyword."""
import json
import re
from collections import Counter
from pathlib import Path

from check_markdown_docs import git_blob_sha
from icm_review import correlate, scope_guide

SNAPSHOT = 'TASKS_HISTORY_bd051bd.md'
SERIES = re.compile(
    r'(?<![\w])(?:A(?:211|[1-9]\d?)(?:\.\d{1,2})?(?!\.\d)|Strong(?:-14000)?|V[45]-T[123]|V5-T4|GEO1|'
    r'(?:BPRED|ENGINE|FILL|INT|GEOM|CORP|CHALK|MON)-?\d+[A-Z]?|'
    r'S[0-6](?:V\d+[A-Z]?|-R\d+(?:\.\d+)?)?|P4[A-Z]\d+|DEC-\d{3}|INV-\d+)'
    r'(?![\w])', re.I)


def review(number, text, active):
    # Ordinals refer only to the hash-verified snapshot, never a moving checklist.
    decisions = {
        17: ('SUPERSEDED', 'DEC-051: research handoff only'),
        19: ('EVIDENCE_FOUND', 'S4.6 E2: see TEST_RESULTS; owner eligibility separate'),
        28: ('EVIDENCE_FOUND', 'S4.6 E2: compare contract fields individually'),
        128: ('EVIDENCE_FOUND', 'S2V2_ISOTONIC_ALPHA_RESULTS'),
        130: ('EVIDENCE_FOUND', 'S2V1_ALPHA_AA_RESULTS'),
        131: ('EVIDENCE_FOUND', 'S2_PHYSICAL_ALPHA_AA_CALIBRATION_PREREG'),
        133: ('EVIDENCE_FOUND', 'S1_NATIVE_SOURCE_GEOMETRY_RESULTS'),
        135: ('EVIDENCE_FOUND', 'S1_SOURCE_GEOMETRY_NATIVE_PREREG'),
        137: ('EVIDENCE_FOUND', 'S0_CORPUS_MATERIALIZATION_RESULTS'),
        139: ('EVIDENCE_FOUND', 'S0_CORPUS_INVENTORY_AND_SPLIT_PREREG'),
    }
    if number in decisions:
        return decisions[number]
    match = re.match(r'\*\*([A-Z]+-\d+(?:-95)?)\*\*', text)
    if match and match[1] in active and match[1] != 'ENGINE-001':
        return ('BLOCKED' if 'BLOCKED' in active[match[1]] else 'TRACKED',
                'TASKS.md: '+match[1])
    if re.search(r'\bBLOCKED\b|заблокирован', text, re.I):
        return 'BLOCKED_THEN', 'Historical blocker, verify newer evidence'
    if re.search(r'operator|live|E4|E5|game replay|игр[аеуы]|сессии', text, re.I):
        return 'REVIEW_RUNTIME', 'Check run/session, captures and later reports before disposition'
    if re.search(r'visual review|human|user review|визуальн', text, re.I):
        return 'REVIEW_VISUAL', 'Need decision for this exact variant'
    if re.search(r'\bCI\b|E[23]|[0-9a-f]{7,40}', text):
        return 'REVIEW_EVIDENCE', 'Compare later TEST_RESULTS and exact SHA/run'
    return 'REVIEW_SCOPE', 'Compare scope with ROADMAP and decisions before any restart'


def historical_tasks(docs):
    manifest = json.loads((docs/'HISTORY_SNAPSHOT_PROVENANCE.json').read_text(encoding='utf8'))
    entry = next(row for row in manifest['snapshots'] if row['archive'] == 'docs/'+SNAPSHOT)
    raw = (docs/SNAPSHOT).read_bytes()
    if git_blob_sha(raw) != entry['git_blob_sha']:
        raise ValueError('Refuse ordinal mapping on altered task snapshot')
    active = dict(re.findall(r'^- \[ \] \*\*([^*]+)\*\*(.*)$',
                             (docs/'TASKS.md').read_text(encoding='utf8'), re.M))
    rows, section = [], ''
    for line, text in enumerate(raw.decode().splitlines(), 1):
        if text.startswith(('#', '**')):
            section = text[:160]
        if text.startswith('- [ ] '):
            n = len(rows)+1
            status, basis = review(n, text[6:], active)
            rows.append(dict(id=f'bd051bd-{n:03}', line=line, section=section,
                             scope=scope_guide(n), status=status, basis=basis, source=SNAPSHOT, text=text[6:]))
    if len(rows) != 387:
        raise ValueError('Expected all 387 archived marks')
    return rows


def sections(path):
    current, start = [], 1
    for n, line in enumerate(path.read_text(encoding='utf8').splitlines(), 1):
        if current and (line.startswith('#') or re.match(r'^\*\*(?:20\d\d-|ENGINE-001|BPRED-)', line)):
            yield start, '\n'.join(current)
            current, start = [], n
        current.append(line)
    if current:
        yield start, '\n'.join(current)


def index(docs):
    rows, ids = [], set()
    extra = docs/'icm/experiments/CONTEXT.md'
    for path in [*sorted(docs.glob('*.md')), extra]:
        if path == extra:
            body = path.read_text(encoding='utf8')
            for line, text in enumerate(body.splitlines(), 1):
                if not text.startswith('| ') or not re.search(r'actions/runs/|DEC-0|TEST_RESULTS.md#', text):
                    continue
                fields = text.split('|')
                rows.append(dict(locator=f'icm/experiments/CONTEXT#L{line}',
                                 source='icm/experiments/CONTEXT.md', line=line, title=text,
                                 tags=[fields[1].strip().upper()], mentions=[],
                                 sha=re.findall(r'\[([0-9a-f]{8})\]', text),
                                 runs=re.findall(r'actions/runs/(\d+)', text),
                                 levels=[], outcomes=[], links=re.findall(r'\]\(([^)]+)\)', text)))
            continue
        if '_HISTORY_' in path.name or not (
                path.stem.startswith(('ENGINE', 'BPRED', 'FILL', 'CHALK', 'GEOM', 'INT', 'CORP'))
                or path.stem in {'TEST_RESULTS', 'DECISIONS', 'ENGINEERING_INVARIANTS',
                                 'WORK_LOG', 'EXPERIMENT_STANDARD'}):
            continue
        for line, body in sections(path):
            if not body.strip():
                continue
            key = path.stem+'#L'+str(line)
            if key in ids:
                raise ValueError('duplicate source locator '+key)
            ids.add(key)
            title = body.strip().splitlines()[0]
            tags = sorted({m[0].upper() for m in SERIES.finditer(
                title+' '+path.stem.replace('_', '-')+' '+body[:320])})
            rows.append(dict(locator=key, source=path.name, line=line, title=title[:240],
                             tags=tags, mentions=sorted({m[0].upper() for m in SERIES.finditer(body)}),
                             sha=sorted(set(re.findall(r'\b[0-9a-f]{40}\b', body))),
                             runs=sorted(set(re.findall(r'actions/runs/(\d+)', body))),
                             levels=sorted(set(re.findall(r'\bE[0-5]\b', body))),
                             outcomes=sorted(set(re.findall(
                                 r'\b(?:FAIL|PASS|NOT_RUN|UNKNOWN|PARTIAL|REJECTED|BLOCKED|VISUAL_ACCEPTED_USER)\b', body))),
                             links=re.findall(r'\]\(([^)\n]+)\)', body)))
    return rows


def missing_series(records):
    """Coverage of experiment sources only. Administrative mentions are not runs."""
    terms = set()
    for row in records:
        if row['source'] in {'WORK_LOG.md', 'ENGINEERING_INVARIANTS.md', 'EXPERIMENT_STANDARD.md'}:
            continue
        terms.update(row['tags'])
        terms.update(row['mentions'])
    return [i for i in range(1, 43) if 'A'+str(i) not in terms]


def make_ledger(docs):
    tasks = historical_tasks(docs)
    records = index(docs)
    summary = dict(correlation=correlate(tasks, records), tasks=Counter(r['status'] for r in tasks), marks=len(tasks),
                   sections=len(records), documents=len({r['source'] for r in records}),
                   missing_A=missing_series(records))
    return dict(summary=summary, tasks=tasks, evidence=records)


if __name__ == '__main__':
    import sys
    data = make_ledger(Path(__file__).resolve().parents[1]/'docs')
    Path(sys.argv[1]).write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    print('ICM ledger', json.dumps(data['summary']))
