"""Read-only context recovery and local dependency audit for AutoDraw."""
import argparse
import json
import re
from pathlib import Path

from check_markdown_docs import heading_anchors, local_target, markdown_links

CONTROL = ('PROJECT_STATUS', 'TASKS', 'ROADMAP')
ROUTES = ('S0', 'S1', 'S2', 'S3', 'build', 'S0-S3', 'S4', 'S5', 'S5/vertices', 'S5/contours', 'S5/fill',
          'S5/egret', 'S6', 'live', 'architecture', 'experiments')


def state_errors(pages, register, results):
    errors = []
    focus = [re.findall(r'^Фокус — (.+)$', pages[name], re.M) for name in CONTROL]
    if any(len(rows) != 1 or rows != focus[0] for rows in focus):
        return ['missing or conflicting focus']
    project, stage, experiment = focus[0][0].split(' / ') if focus[0][0].count(' / ') == 2 else ('', '', '')
    ids = re.findall(r'^\| ([A-Za-z0-9.-]+) \|', register.split('\n## ', 1)[0], re.M)
    ids = [key for key in ids if key != 'ID']
    if not ids or len(ids) != len(set(ids)) or ids[0] != experiment:
        errors.append('duplicate ID or stale register')
    first = results.split('\n', 1)[0]
    if first != '## ' + experiment or not project or not stage:
        errors.append('results entry disagrees with focus')
    section = results.split('\n## ', 1)[0]
    if project + ' ' + stage not in section:
        errors.append('evidence belongs to another stage')
    anchor = 'TEST_RESULTS.md#' + experiment.lower()
    if anchor not in pages['PROJECT_STATUS'] or anchor not in next(
            (line for line in register.splitlines() if line.startswith('| ' + experiment + ' |')), ''):
        errors.append('missing link to current evidence')
    tasks = pages['TASKS']
    opened = re.findall(r'^- \[ \] \*\*([^*]+)\*\*', tasks, re.M)
    if project not in opened or len(opened) != len(set(opened)):
        errors.append('missing active task or duplicate task')
    if re.search(r'^\s*[-*+]\s+\[[xX]\]', tasks, re.M):
        errors.append('closed checkbox in active tasks')
    for key in opened:
        if re.search(r'(?im)^- \[ \] \*\*' + re.escape(key) + r'\*\*\s*—\s*(CLOSED|DONE|CANCELLED|ЗАКРЫТО)\b', tasks):
            errors.append('closed task ' + key)
    return errors


def reachable(graph, start):
    seen, pending = set(), [start]
    while pending:
        node = pending.pop()
        if node not in seen:
            seen.add(node)
            pending.extend(graph.get(node, ()))
    return seen


def audit(root):
    root = root.resolve()
    repo = root.parent
    docs = root / 'docs'
    entry = repo / 'AGENTS.md'
    context = docs / 'icm'
    read = lambda p: p.read_text(encoding='utf-8')
    pages = {name: read(docs / (name + '.md')) for name in CONTROL}
    errors = state_errors(pages, read(context / 'experiments/CONTEXT.md'),
                          read(docs / 'TEST_RESULTS.md'))
    routes = {context / name / 'CONTEXT.md' for name in ROUTES}
    main = context / 'CONTEXT.md'
    local = {root / area / 'CONTEXT.md' for area in (
        '.', 'source', 'source/preparation', 'source/executor', 'source/game_monitor',
        'geometry_models', 'shared_image_processing', 'data', 'gameEngine', 'tests', 'tools')}
    local.update(repo / area / 'CONTEXT.md' for area in ('photo_enhancer', '.github/workflows'))
    routes.update(local)
    routing = set(context.rglob('*.md')) | {entry} | local
    graph = {}
    anchors = {}
    for path in sorted(set(root.rglob('*.md')) | routing):
        targets = set()
        if not path.is_file():
            errors.append('missing route: ' + str(path))
            graph[path] = set()
            continue
        content = read(path)
        for _, dest in markdown_links(content):
            pair = local_target(path, dest)
            if pair is None:
                continue
            target, fragment = pair
            if not target.is_relative_to(repo):
                if path in routing:
                    errors.append('outside repo: ' + dest)
                continue
            targets.add(target)
            if path not in routing:
                continue
            if not target.exists():
                errors.append(f'{path}: unresolved {dest}')
            elif fragment and target.suffix == '.md':
                if target not in anchors:
                    anchors[target] = heading_anchors(read(target))
                if fragment not in anchors[target]:
                    errors.append('bad evidence anchor: ' + dest)
        graph[path] = targets
    # Ignore the global catalogue and history when testing targeted navigation.
    direct = {p: graph[p] & routing for p in routing}
    if main not in direct[entry]:
        errors.append('entry does not route to map')
    for path in sorted((routing - {entry}) | routes | {main}):
        if path not in reachable(direct, main):
            errors.append('unreachable route: ' + str(path))
        if path.name == 'CONTEXT.md' and (not path.is_file() or '\n## Check\n' not in read(path)):
            errors.append('missing check: ' + str(path))
    for name in (*CONTROL, 'README', 'AI_WORK_GUIDE'):
        if docs / (name + '.md') not in graph[entry]:
            errors.append('entry missing ' + name)
    return errors, {str(p.relative_to(repo)): sorted(str(t.relative_to(repo)) for t in targets)
                    for p, targets in graph.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--graph', type=Path)
    args = parser.parse_args()
    errors, graph = audit(Path(__file__).resolve().parents[1])
    if args.graph:
        args.graph.write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(dict(documents=len(graph), errors=errors), ensure_ascii=False))
    raise SystemExit(int(bool(errors)))
