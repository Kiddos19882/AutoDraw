"""Local discovery only. No execution of application code or historical commands."""
from collections import deque
import json
import re
from pathlib import Path

from capability_catalog import find_capabilities
from icm_inventory import git, report, STAGE
from icm_ledger import make_ledger

CONTRACT = {
    'application': 'CONTEXT.md', 'build': 'docs/icm/build/CONTEXT.md',
    'geometry': 'geometry_models/CONTEXT.md', 'pipeline': 'shared_image_processing/CONTEXT.md',
    'monitor': 'source/game_monitor/CONTEXT.md', 'preparation': 'source/preparation/CONTEXT.md',
    'executor': 'source/executor/CONTEXT.md', 'egret': 'gameEngine/CONTEXT.md',
    'tools': 'tools/CONTEXT.md', 'tests': 'tests/CONTEXT.md', 'docs': 'docs/icm/CONTEXT.md',
    'data': 'data/CONTEXT.md', 'ci': '../.github/workflows/CONTEXT.md',
    'photo': '../photo_enhancer/CONTEXT.md', 'icm': 'docs/icm/architecture/CONTEXT.md',
}
# Topic aliases choose files only. Facts always come from the checkout.
ENGINEER = r'algorithm[ _-]?engineer|open[ _-]?evolve|инженер[ _-]+алгоритм'
REVIEWER = r'code[ _-]?reviewer|pr[ _-]?agent|ревьюер[ _-]+кода|ревью[ _-]+кода'
TOPICS = (
    (ENGINEER + '|' + REVIEWER, 'docs/icm/agents/CONTEXT.md'),
    (ENGINEER, 'docs/icm/agents/ALGORITHM_ENGINEER.md'),
    (REVIEWER, 'docs/icm/agents/CODE_REVIEWER.md'),
    (r'агент|agent|критик|critic|слеп.{0,6}сравн', 'docs/icm/agents/CONTEXT.md'),
    (r'visual[ _-]?critic|визуальн.{0,6}критик', 'docs/icm/agents/VISUAL_CRITIC.md'),
    (r'scientific[ _-]?critic|научн.{0,6}критик', 'docs/icm/agents/SCIENTIFIC_CRITIC.md'),
    (r'фото|photo|интерьер', 'photo'),
    (r'windows|сборк|собра|упаков|pyinstaller', 'build'),
    (r'палитр|palette|профил', 'data'),
    (r'drawingplan|формат план|модел[ьи] геометр', 'geometry'),
    (r'монитор|bridge|game.?monitor|мост', 'monitor'),
    (r'chalk|расход|сесси|калибров|live', 'docs/icm/live/CONTEXT.md'),
    (r'мыш|исполн|stage.?6|executor', 'executor'),
    (r'отклон|отказ|неудач|отрицательн', 'docs/icm/experiments/REJECTED.md'),
    (r'эксперимент|исследован|одобр|принят|strong|a\d+|v4', 'docs/icm/experiments/CONTEXT.md'),
    (r'ограничен|инвариант|запре|наруш', 'docs/ENGINEERING_INVARIANTS.md'),
    (r'подготов|preparation|зонирован', 'preparation'),
    (r'обработк|crop|масштаб', 'pipeline'),
    (r'оптимиз|вершин|v5', 'docs/icm/S5/vertices/CONTEXT.md'),
    (r'залив|заполн|пробел', 'docs/icm/S5/fill/CONTEXT.md'),
    (r'контур|границ', 'docs/icm/S5/contours/CONTEXT.md'),
    (r'egret|кист', 'docs/icm/S5/egret/CONTEXT.md'),
    (r'интерфейс|вкладк|\bui\b', 'application'),
    (r'workflow|actions|\bci\b', 'ci'),
    (r'тест|проверк', 'tests'),
    (r'аудит|icm', 'tools'),
)


def context(root, query):
    files = ['../AGENTS.md', 'docs/README.md', 'docs/PROJECT_STATUS.md',
             'docs/TASKS.md', 'docs/ROADMAP.md', 'docs/AI_WORK_GUIDE.md', 'docs/icm/CONTEXT.md']
    topics = [target for pattern, target in TOPICS if re.search(pattern, query, re.I)]
    for stage in re.findall(r'\bs([0-6])\b', query, re.I):
        topics.append('docs/icm/S'+stage+'/CONTEXT.md')
    if not topics:
        topics.append('docs/icm/experiments/CONTEXT.md')
    if 'preparation' in topics:
        topics.append('docs/icm/S4/CONTEXT.md')
    result = {}
    for name in dict.fromkeys(files+[CONTRACT.get(k, k) for k in topics]):
        p = (root/name).resolve()
        content = p.read_text(encoding='utf8')
        if name == 'docs/README.md':
            content = content.split('\n## ', 1)[0]
        result[p.relative_to(root.parent).as_posix()] = content
    return dict(documents=len(result), characters=sum(map(len, result.values())), sources=result)


def impact(data, query):
    """Follow candidate consumers. Do not propagate through catalogues to every module."""
    objects = data['objects']
    start = [p for p in (query, STAGE+query) if p in objects]
    if not start:
        start = [p for p, s in data['symbols'].items()
                 if any(name.casefold() == query.casefold() for name, _ in s['definitions'])]
    if not start:
        return {}
    seen, edges = set(start), {}
    pending = deque(start)
    while pending:
        current = pending.popleft()
        for target in objects[current]['consumers']:
            if target in seen:
                continue
            seen.add(target)
            edges[target] = [current, [k for p, k in objects[target]['dependencies'] if p == current]]
            if target.endswith(('.py', '.js')):
                pending.append(target)
    return dict(changed=start, via=edges, tests=sorted(p for p in seen if '/test' in p),
                workflows=sorted(p for p in seen if p in data['workflows']),
                docs=sorted(p for p in seen if p.endswith('.md')), level='E1 candidates only')


def coverage(root, data, ledger):
    objects = data['objects']
    missing = [p for p, row in objects.items() if row['component'] not in CONTRACT
               or not (root/CONTRACT[row['component']]).is_file()]
    stages = [s for s in range(7) if (root/f'docs/icm/S{s}/CONTEXT.md').is_file()]
    actual = {p for p in objects if re.fullmatch(r'\.github/workflows/[^/]+\.ya?ml', p)}
    unknown = [p for p, row in objects.items() if row['status'] == 'UNKNOWN']
    workflow_errors = sorted(actual.symmetric_difference(data['workflows']))
    problems = []
    if missing or len(stages) != 7:
        problems.append('missing routes')
    if workflow_errors or not actual:
        problems.append('workflow inventory')
    if data['syntax_errors'] or data['summary']['no_history']:
        problems.append('incomplete history or syntax errors')
    if any(not refs for t in ledger['tasks'] for refs in t['scope']['locators'].values()):
        problems.append('missing historical decision')
    if ledger['summary']['marks'] != 387:
        problems.append('task snapshot coverage')
    return dict(head=data['head'], objects=len(objects), component_routes=len(CONTRACT),
                unknown=len(unknown), missing=missing,
                review={k: data['summary'][k] for k in ('candidate_roles', 'duplicate_roles',
                                                         'import_choices', 'unresolved_choices')}, stages=stages, workflows=len(actual),
                workflow_errors=workflow_errors, ledger=ledger['summary'], errors=problems)


def query_cli(parser, root, audit):
    group = parser.add_mutually_exclusive_group()
    for option in ('find', 'impact', 'context', 'experiment', 'history'):
        group.add_argument('--'+option, metavar='QUERY')
    for option in ('coverage', 'audit'):
        group.add_argument('--'+option, action='store_true')
    group.add_argument('--graph', type=Path)
    args = parser.parse_args()
    if args.context:
        return context(root, args.context)
    if args.find:
        candidates = find_capabilities(root, args.find)
        if not candidates:
            for pattern, target in TOPICS:
                if re.search(pattern, args.find, re.I):
                    candidates.append(dict(route=CONTRACT.get(target, target), evidence='topic only'))
        return candidates
    if args.history:
        all_paths = git(root.parent, 'ls-tree', '-rt', '--name-only', 'HEAD').splitlines()
        paths = [p for p in (args.history, STAGE+args.history) if p in all_paths]
        if not paths:
            return []
        return git(root.parent, 'log', '-30', '--format=%H %cs %s', '--',
                   ':(literal)'+paths[0]).splitlines()
    if args.experiment:
        key = args.experiment.upper()
        ledger = make_ledger(root/'docs')
        return ([r for r in ledger['evidence'] if key in r['tags'] or key in r['mentions']]
                + [r for r in ledger['tasks'] if key == r['id'].upper()])
    if args.impact:
        return impact(report(root.parent), args.impact)
    errors, graph = audit(root)
    if args.graph:
        args.graph.write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding='utf-8')
    if args.coverage or args.audit:
        result = coverage(root, report(root.parent), make_ledger(root/'docs'))
        result['errors'].extend(errors)
        if args.audit:
            from check_markdown_docs import audit as markdown_audit
            from capability_catalog import inspect_capability_consumers
            checked = markdown_audit(root)
            result['markdown'] = checked['status']
            result['historical_warnings'] = checked['historical_link_warnings']
            cycles = inspect_capability_consumers(root)['preparation_root_import_cycles']
            result['cycles'] = cycles
            if cycles or checked['status'] != 'PASS':
                result['errors'].append('markdown or import cycle')
        return result
    return dict(documents=len(graph), errors=errors)
