"""E1. Index tracked objects without importing application code or reading captures."""
import ast
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from icm_review import adapter, data_role, review, role, shared_target
from check_markdown_docs import markdown_links, local_target

STAGE = 'AutoDraw_Stage20/'
AREAS = {
    'source/game_monitor': 'monitor', 'source/preparation': 'preparation',
    'source/executor': 'executor', 'geometry_models': 'geometry',
    'shared_image_processing': 'pipeline', 'data': 'data', 'tools': 'tools',
    'gameEngine': 'egret', 'tests': 'tests', 'testImages': 'tests',
    'testOnWin': 'tests', 'docs': 'docs', 'source': 'application',
}
ENTRY = {'integrated_app.py', 'launcher.py', 'run_source.bat', 'app_features.json'}


def classify(path):
    rel = path.removeprefix(STAGE)
    name = Path(path).name
    if path.startswith('.agents/'):
        return 'icm', 'EXTERNAL', 'vendored skill'
    if path.startswith('.github/workflows/') and path.endswith(('.yml', '.yaml')):
        return 'ci', 'ACTIVE', 'workflow definition'
    if path.startswith('photo_enhancer/'):
        return 'photo', 'ACTIVE', 'standalone utility'
    if rel == 'TEST_RESULTS.txt':
        return 'tests', 'LEGACY', 'historical text report'
    if '_HISTORY_' in name:
        return 'docs', 'FROZEN', 'snapshot'
    if rel in ENTRY or path == STAGE[:-1]:
        return 'application', 'ACTIVE', 'entry or configuration'
    if name.endswith('.md') or path in ('.github', '.github/workflows', '.agents'):
        return 'docs', 'ACTIVE', 'documentation or navigation'
    if rel.startswith(('build_', 'run_', 'requirements-', 'smoke_test')) or path == 'compileExe.bat':
        return 'build', 'ACTIVE', 'build or launch'
    if path in ('.gitattributes', '.gitignore', 'gitPull.bat', 'photo_enhancer'):
        return 'photo' if path == 'photo_enhancer' else 'build', 'ACTIVE', 'repository support'
    for prefix, area in AREAS.items():
        if rel == prefix or rel.startswith(prefix + '/'):
            if area == 'data':
                if rel.startswith(('data/results/', 'data/generated_autodraw_plan/')):
                    return area, 'GENERATED', 'result or generated corpus'
                if rel.startswith(('data/palettes/', 'data/profiles/', 'data/calibration/')):
                    return area, 'ACTIVE', 'configuration or calibration'
                return (area, *data_role(rel))
            if area == 'egret':
                return area, 'EXTERNAL', 'captured engine'
            if area == 'tests' or '/tests/' in path or name.startswith(('engine001_', 'fill001_')):
                return area, 'EXPERIMENTAL', 'test or research'
            if area == 'monitor' and name.endswith('.json'):
                return (area, *data_role(rel))
            return area, 'ACTIVE', 'component by directory'
    return 'unmapped', 'UNKNOWN', 'no ownership rule'


def git(repo, *args):
    return subprocess.check_output(['git', *args], cwd=repo).decode('utf-8')


def inventory(repo):
    objects = {}
    for record in git(repo, 'ls-tree', '-rtz', 'HEAD').split('\0'):
        if record:
            meta, path = record.split('\t', 1)
            mode, kind, sha = meta.split()
            area, status, reason = classify(path)
            objects[path] = dict(kind=kind, sha=sha, mode=mode, component=area,
                                 status=status, basis=reason, last=None)
    # First-parent history reports when a path entered this branch, including merges.
    last = {}
    for token in git(repo, 'log', '--first-parent', '--no-renames', '--format=%x00@%H',
                     '--name-only', '-z', 'HEAD').split('\0'):
        key = token.lstrip('\n')
        if re.fullmatch('@[0-9a-f]{40}', key):
            commit = key[1:]
        elif key:
            for p in (Path(key), *Path(key).parents):
                last.setdefault(p.as_posix(), commit)
    for path, item in objects.items():
        item['last'] = last.get(path)
    return objects


def module_index(objects):
    modules = defaultdict(set)
    for path in objects:
        if not path.endswith('.py') or path.startswith(('.agents/', STAGE+'data/')):
            continue
        bits = path.removesuffix('.py').removesuffix('/__init__').split('/')
        for i in range(len(bits)):
            modules['.'.join(bits[i:])].add(path)
    return modules


def dependencies(repo, objects):
    modules = module_index(objects)
    symbols, adapters, choices = {}, {}, []
    # Inspect the two compatibility packages before visiting their consumers.
    for path in objects:
        if re.fullmatch(r'AutoDraw_Stage20/source/(executor|preparation)/(models|image_processing)/[^/]+\.py', path):
            try:
                contract = adapter(ast.parse((repo/path).read_text(encoding='utf-8-sig')))
            except SyntaxError:
                continue
            if contract:
                adapters[path] = contract
    refs = defaultdict(set)
    names = defaultdict(set)
    unresolved, workflows, callbacks, errors = {}, {}, {}, []
    for path in objects:
        names[Path(path).name].add(path)
    for path, info in objects.items():
        file = repo / path
        ext = file.suffix
        if (info['kind'] != 'blob' or info['mode'] == '120000' or
                path.startswith(('.agents/', STAGE+'data/', STAGE+'gameEngine/')) or
                ext not in ('.py', '.js', '.md', '.bat', '.ps1', '.yml', '.yaml', '.html', '.json')):
            continue
        if ext == '.json' and file.name != 'app_features.json':
            continue
        source = file.read_text(encoding='utf-8-sig', errors='replace')

        def link(target, kind):
            if target in objects and path != target:
                refs[path].add((target, kind))

        if ext == '.md':
            for _, dest in markdown_links(source):
                pair = local_target(file, dest)
                if pair and pair[0].is_relative_to(repo):
                    link(pair[0].relative_to(repo).as_posix(), 'document')
            continue
        if ext == '.py':
            try:
                tree = ast.parse(source, filename=path)
            except SyntaxError as exc:
                errors.append([path, exc.lineno, exc.msg])
                continue
            imports, calls, ui = set(), set(), set()
            symbols[path] = dict(definitions=[], calls=[], role=role(path, tree, adapters.get(path)))
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    symbols[path]["definitions"].append((node.name, node.lineno))
                if isinstance(node, ast.Import):
                    imports.update(a.name for a in node.names)
                if isinstance(node, ast.ImportFrom):
                    base = node.module or ''
                    if node.level:
                        base = '.'.join((*file.parents[node.level-1].relative_to(repo).parts, base)).strip('.')
                    imports.add(base)
                    imports.update(base+'.'+a.name for a in node.names if base+'.'+a.name in modules)
                if isinstance(node, ast.Call):
                    func = ast.unparse(node.func)
                    if isinstance(node.func, (ast.Name, ast.Attribute)):
                        symbols[path]["calls"].append((func[:120], node.lineno))
                    if func.endswith(('import_module', '__import__')) and node.args:
                        arg = node.args[0]
                        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                            imports.add(arg.value)
                        else:
                            calls.add('dynamic import L'+str(node.lineno))
                    if func.endswith(('.bind', '.after', '.bind_all')) or any(
                            k.arg == 'command' for k in node.keywords):
                        ui.add((node.lineno, func[:100]))
            for name in sorted(imports):
                matches = modules.get(name, set())
                local = {p for p in matches if Path(p).parent == Path(path).parent}
                candidates = local or matches
                if not candidates:
                    calls.add(name)
                kind = 'import'
                if len(candidates) > 1:
                    provider = shared_target(candidates, adapters, modules)
                    choices.append(dict(source=path, module=name, paths=sorted(candidates), provider=provider))
                    kind = 'equivalent-adapter' if provider else 'possible-import'
                    if provider:
                        link(provider, 'canonical-provider')
                for target in candidates:
                    link(target, kind)
            if calls:
                unresolved[path] = sorted(calls)
            if ui:
                callbacks[path] = sorted(ui)
        if ext in ('.yml', '.yaml') and path.startswith('.github/workflows/'):
            triggers = source.split('\njobs:', 1)[0]
            events = re.findall(r'(?m)^  (push|workflow_dispatch|pull_request|schedule|workflow_call):', triggers)
            category = ('documentation' if file.name == 'docs-integrity.yml' else
                        'validation' if file.name == 'geometry-tests.yml' else
                        'replay' if 'replay' in file.name else
                        'research' if file.name.startswith(('engine001', 'fill001')) else 'review')
            workflows[path] = dict(triggers=events, category=category,
                trigger_source=triggers[:triggers.find('\npermissions:') if '\npermissions:' in triggers else None],
                filters=re.findall(r"""(?m)^\s+- ['"]?(!?(?:AutoDraw_Stage20/|\.github/|\.agents/|AGENTS\.md|\.gitattributes)[^'"\s]*)['"]?\s*$""", triggers),
                runners=sorted(set(re.findall(r'runs-on:\s*(.+)', source))),
                dispatch='workflow_dispatch' in events)
        for token in set(re.findall(r'[\w./-]+\.(?:py|js|json|bat|ps1|yml|txt|html)\b', source)):
            if token in objects:
                link(token, 'path')
            else:
                matches = names.get(Path(token).name, ())
                if len(matches) == 1:
                    link(next(iter(matches)), 'name-candidate')
    # Do not treat generated output as an orphan just because a static reference is absent.
    consumers = defaultdict(set)
    for src, edges in refs.items():
        for target, _ in edges:
            consumers[target].add(src)
    for path in objects:
        objects[path].update(dependencies=sorted(refs.get(path, ())),
                             consumers=sorted(consumers.get(path, ())))
    return dict(symbols=symbols, adapters=adapters, import_choices=choices, workflows=workflows, external_or_unresolved=unresolved,
                callback_sites=callbacks, syntax_errors=errors)


def report(repo):
    objects = inventory(repo)
    extra = dependencies(repo, objects)
    summary = dict(objects=len(objects), types=Counter(i['kind'] for i in objects.values()),
                   statuses=Counter(i['status'] for i in objects.values()),
                   components=Counter(i['component'] for i in objects.values()),
                   no_history=sum(not i['last'] for i in objects.values()),
                   relations=Counter(k for i in objects.values() for _, k in i['dependencies']),
                   workflow_classes=Counter(w['category'] for w in extra['workflows'].values()),
                   undetected_triggers=sum(not w['triggers'] for w in extra['workflows'].values()),
                   workflows=len(extra['workflows']), parse_errors=len(extra['syntax_errors']))
    candidates = [p for p, obj in objects.items() if p.endswith(('.py', '.js'))
                  and not obj['consumers'] and obj['component'] not in ('icm', 'egret', 'data')]
    duplicates = defaultdict(list)
    for path, row in objects.items():
        if row['kind'] == 'blob' and path.endswith(('.md', '.py', '.js', '.yml')):
            duplicates[row['sha']].append(path)
    extra['review_only'] = dict(no_static_consumers=candidates,
                                identical_blobs=[sorted(v) for v in duplicates.values() if len(v) > 1])
    checks = review(objects, extra['symbols'], extra['adapters'],
                    extra['review_only']['identical_blobs'], candidates)
    extra['review_only'].update(checks)
    summary.update(candidate_roles=checks['counts'],
                   duplicate_roles=Counter(g['role'] for g in checks['duplicate_review']),
                   import_choices=len(extra['import_choices']),
                   unresolved_choices=sum(not c['provider'] for c in extra['import_choices']))
    summary.update(no_static_consumers=len(candidates),
                   identical_groups=len(extra['review_only']['identical_blobs']))
    return dict(head=git(repo, 'rev-parse', 'HEAD').strip(), summary=summary,
                objects=objects, **extra)


if __name__ == '__main__':
    import sys
    data = report(Path(__file__).resolve().parents[2])
    Path(sys.argv[1]).write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    print('ICM inventory', json.dumps(data['summary']))
