"""Review evidence for the ICM inventory. Never import or run the indexed programs."""
import ast
from collections import Counter
from pathlib import Path
import re

ROOT = 'AutoDraw_Stage20/'
FIREFOX = 'AutoDraw-Stage-Firefox-Local-20261106-075246'


def data_role(rel):
    """Classify storage purpose only. No assertions about quality or recent calibration."""
    if rel in {'data', 'data/calibration', 'data/palettes', 'data/profiles'}:
        return 'ACTIVE', 'data namespace'
    if rel in {'data/generated_autodraw_plan', 'data/results'}:
        return 'GENERATED', 'output namespace'
    if rel == 'data/brush_paint_calibration.json':
        return 'ARCHIVED', 'stored brush calibration, freshness unverified'
    if rel.startswith('source/game_monitor/'):
        if rel == 'source/game_monitor/status.json':
            return 'ARCHIVED', 'monitor status snapshot'
        if re.fullmatch(r'source/game_monitor/autodraw-game-monitor-[0-9TZ-]+\.json', rel):
            return 'ARCHIVED', 'dated Game Monitor capture'
    if rel == 'data/'+FIREFOX+'.zip':
        return 'ARCHIVED', 'Firefox Stage capture archive, not an executable'
    if rel.startswith('data/'):
        group, _, item = rel[5:].partition('/')
        groups = {
            FIREFOX: ('Firefox Stage diagonal and vertical renders', ('png', 'html', 'json')),
            'renderer_result': ('Egret renderer manifest and reference PNGs', ('json', 'png')),
            'runtime': ('checked-in runtime snapshot, never current state', ('json',)),
            'test_monitor': ('monitor shape and brush trials', ('json',)),
            'a,b,c -test': ('monitor ABC before/after samples', ('json',)),
            'result_test_web_socket': ('WebSocket diagnostics', ('txt', 'json')),
            'result_SEMREF1': ('SEMREF1 A-side records, not independent B review', ('png', 'json')),
        }
        if group == 'test_monitor' and item in ('create.bat', 'create1.bat'):
            return 'EXPERIMENTAL', 'historical monitor batch helper'
        if group == 'a,b,c -test' and item in ('Monitor 0.1.2.js', 'Monitor 0.2.1.js', 'fps.js'):
            return 'LEGACY', 'diagnostic scripts stored with ABC runs'
        if group in groups:
            purpose, extensions = groups[group]
            if not item or not Path(item).suffix or Path(item).suffix[1:] in extensions:
                return 'ARCHIVED', purpose
    return 'UNKNOWN', 'unrecognized data path, inspect before use'


def adapter(tree):
    """Only docstrings, absolute reexports and a literal __all__ are admissible."""
    exported, public = {}, None
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue
        if isinstance(node, ast.ImportFrom) and not node.level and node.module:
            for alias in node.names:
                if alias.name == '*' or (alias.asname or alias.name) in exported:
                    return None
                exported[alias.asname or alias.name] = [node.module, alias.name]
        elif (isinstance(node, ast.Assign) and len(node.targets) == 1
              and isinstance(node.targets[0], ast.Name) and node.targets[0].id == '__all__'
              and isinstance(node.value, (ast.List, ast.Tuple)) and public is None
              and all(isinstance(x, ast.Constant) and isinstance(x.value, str) for x in node.value.elts)):
            public = [v.value for v in node.value.elts]
        else:
            return None
    if exported and public is not None and set(public) <= set(exported) and all(
            name.startswith('_') or name in public for name in exported):
        return dict(exports=exported, public=public)


def shared_target(paths, adapters, modules):
    """Prove matching provider names, preserving each physical import candidate."""
    contracts = [adapters.get(p) for p in paths]
    if not contracts or not contracts[0] or any(c != contracts[0] for c in contracts):
        return None
    providers = {v[0] for v in contracts[0]['exports'].values()}
    if len(providers) == 1:
        targets = modules.get(next(iter(providers)), set())
        if len(targets) == 1:
            return next(iter(targets))
    return None


def role(path, tree, contract):
    name = Path(path).name
    if name == '__init__.py':
        return 'package initializer'
    if contract:
        return 'compatibility exports'
    if name.startswith('test_') and any(
            isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith('test_')
            for n in ast.walk(tree)):
        if '/source/preparation/tests/' in path:
            return 'pytest discovery candidate'
        if path.startswith('photo_enhancer/'):
            return 'photo test candidate'
        return 'unittest discovery candidate'
    for node in tree.body:
        if isinstance(node, ast.If) and ast.unparse(node.test) == "__name__ == '__main__'":
            return 'standalone entry point'
    return 'unresolved'


def review(objects, symbols, adapters, groups, candidates):
    findings = {p: symbols.get(p, {}).get('role', 'unresolved') for p in candidates}
    duplicate_review = []
    for group in groups:
        key = 'compatibility exports' if all(p in adapters for p in group) else 'unresolved'
        duplicate_review.append(dict(paths=group, role=key, sha=objects[group[0]]['sha']))
    return dict(candidate_roles=findings, counts=Counter(findings.values()),
                duplicate_review=duplicate_review)


def correlate(tasks, records):
    """Return source locators, not dispositions. Never infer success from a reference."""
    from collections import defaultdict
    by_key = defaultdict(set)
    sha_prefixes = defaultdict(set)
    identifiers = re.compile(
        r'\b(?:DEC-\d{3}|INV-\d{3}|S[1-5]V\d+[A-Z]?\d?|S4\.[1-6]|P[23][A-E]|(?:SKC|SEMREF|AWEAK|NG|VIS|AQA|NH|CTR)\d+|P4[A-D]\d+[A-Z]?|'
        r'V\d{2}(?:-P\d+[A-Z]?)?|A[1-9]\d?(?:\.\d{1,2})?(?!\.\d)|'
        r'FILL-001-RS|INT-006R|CORP-00[12]|MON-001|GEOM-001|STRONG(?:-14000)?)\b', re.I)

    for record in records:
        loc = record['locator']
        for run in record['runs']:
            by_key['run:'+run].add(loc)
        for sha in record['sha']:
            if len(sha) == 40:
                for length in range(7, 13):
                    sha_prefixes[sha[:length]].add(sha)
                by_key['sha:'+sha].add(loc)
        for match in identifiers.finditer(record['title']):
            by_key['topic:'+match[0].upper()].add(loc)
        if record['source'].startswith(('ENGINE', 'CHALK', 'FILL')):
            by_key['document:'+record['source']].add(loc)

    summary = Counter()
    for task in tasks:
        keys = set()
        guide = task['scope']
        guide['locators'] = {k: sorted(loc for loc in by_key.get('topic:'+k, ())
                                       if loc.startswith('DECISIONS#')) for k in guide['decisions']}
        for origin in ('text', 'section'):
            value = task[origin]
            for run in re.findall(r'(?:actions/runs/|\bCI\s*#?)(\d{8,})', value, re.I):
                keys.add((origin, 'run:'+run))
            for sha in re.findall(r'\b(?:[0-9a-f]{40}|[0-9a-f]{7,12})\b', value):
                if not any(c.isalpha() for c in sha):
                    continue
                matches = sha_prefixes.get(sha, set())
                if len(matches) == 1:
                    sha = next(iter(matches))
                keys.add((origin, 'sha:'+sha))
            for doc in re.findall(r'\]\(([\w.-]+\.md)', value):
                keys.add((origin, 'document:'+doc))
            for m in identifiers.finditer(value):
                keys.add((origin, 'topic:'+m[0].upper()))
        hits = [dict(origin=origin, key=key, sections=sorted(by_key[key]))
                for origin, key in sorted(keys) if key in by_key]
        if any(h['origin'] == 'text' and h['key'].startswith(('run:', 'sha:', 'document:')) for h in hits):
            label = 'DIRECT_REFERENCE'
        elif any(h['origin'] == 'text' for h in hits):
            label = 'TOPIC_ONLY'
        elif hits:
            label = 'SECTION_ONLY'
        else:
            label = 'NO_MATCH'
        task.update(correlation=label, evidence_links=hits)
        summary[label] += 1
    return summary


# Inclusive upper bounds for the immutable bd051bd snapshot. The guide is a
# scope decision, not a claim that every requested action took place.
SCOPE = (
    (13, 'S5 variants', 'DEC-067 DEC-069 DEC-075', 'require exact replay or visual evidence'),
    (16, 'S5 handoff', 'DEC-051 DEC-052', 'research scope only'),
    (30, 'S4 maps', 'DEC-044 DEC-048 DEC-051', 'separate research handoff from blind validation'),
    (71, 'S4-R1 source', 'DEC-044 DEC-045 DEC-047', 'preserve source provenance and holdouts'),
    (142, 'BPRED', 'DEC-041 DEC-042 DEC-043', 'retain negative outcomes and bounded scope'),
    (144, 'P4D19', 'DEC-041', 'deferred, no automatic restart'),
    (214, 'B1-R', 'DEC-034 DEC-036 DEC-037 DEC-038 DEC-039', 'verify exact accepted arm'),
    (244, 'early color research', 'DEC-032 DEC-033 DEC-034', 'comparison only after restart'),
    (280, 'early ENGINE', 'DEC-029 DEC-034', 'historical reference, verify exact version'),
    (299, 'FILL series and Brush Lab', 'DEC-023 DEC-029', 'check run and geometry separately'),
    (301, 'code reuse', 'DEC-031', 'check dynamic consumers manually'),
    (370, 'FILL and geometry', 'DEC-021 DEC-023 DEC-029 DEC-030', 'do not transfer live evidence across runs'),
    (379, 'deferred quality and resources', 'DEC-026 DEC-029', 'use current TASKS for priority'),
    (387, 'FILL masks and replay', 'DEC-021 DEC-023', 'check capture binding'),
)


def scope_guide(ordinal):
    if not 1 <= ordinal <= 387:
        raise ValueError('unmapped historical task')
    _, topic, decisions, action = next(row for row in SCOPE if ordinal <= row[0])
    return dict(topic=topic, decisions=decisions.split(), action=action)
