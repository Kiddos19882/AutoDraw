"""Archive a pair of independent reviews. Structural checks never confer acceptance."""
import argparse
from pathlib import Path
import secrets
import re

from agent_review import digest, read, require, write, image, load_run


def fields(row, keys):
    require(type(row) is dict and set(row) == set(keys.split()), 'expected fields: ' + keys)


def words(row, keys):
    for key in keys.split():
        require(isinstance(row[key], str) and row[key].strip(), 'missing text: ' + key)


def visual(row):
    if row['status'] != 'PASS':
        fields(row, 'status choice reason')
        require(row['status'] in ('UNKNOWN', 'BLOCKED', 'FAIL') and row['choice'] is None,
                'invalid response cannot count as tie')
        words(row, 'reason')
        return
    fields(row, 'status choice contours fill details confidence limitations')
    require(row['choice'] in ('A', 'B', 'tie'), 'invalid choice')
    require(row['confidence'] in ('high', 'medium', 'low'), 'invalid confidence')
    words(row, 'contours fill details limitations')


def scientific(row, candidate):
    fields(row, 'run github_sha claims alternative check chalk')
    for key in ('run', 'github_sha'):
        require(row[key] == candidate[key], 'unexpected ' + key)
    require(row['chalk'] == 'UNKNOWN', 'Egret cannot establish game CHALK')
    words(row, 'alternative check')
    require(type(row['claims']) is list and row['claims'], 'no claims')
    seen = set()
    for item in row['claims']:
        fields(item, 'claim level status source method limitations')
        words(item, 'claim source method limitations')
        require(item['claim'].strip() not in seen, 'duplicate claim')
        seen.add(item['claim'].strip())
        require(item['level'] in ('E0', 'E1', 'E2', 'E3'), 'unsupported Egret evidence')
        require(item['status'] in ('PASS', 'FAIL', 'PARTIAL', 'BLOCKED', 'NOT_RUN',
                                    'SKIPPED', 'UNKNOWN'), 'invalid status')
        require(item['level'] != 'E0' or item['status'] not in ('PASS', 'FAIL'),
                'hypothesis cannot establish outcome')


def validate(root, key, votes, findings):
    require(key['version'] == 1 and key['scenes'], 'empty or unsupported review')
    scenes = key['scenes']
    require(type(votes) is dict and votes.keys() == scenes.keys(), 'wrong visual scenes')
    require(type(findings) is dict and set(findings) == {s['case'] for s in scenes.values()},
            'wrong scientific scenes')
    results = {}
    for token, scene in scenes.items():
        require(re.fullmatch('[0-9a-f]{24}', token), 'bad scene ID')
        reports = {}
        case = scene['case']
        vote = votes[token]
        visual(vote)
        scientific(findings[case], scene['candidate'])
        fields(scene['hashes'], 'ref A B')
        for label, expected in scene['hashes'].items():
            file = root / 'blind' / token / (label + '.png')
            require(digest(file.read_bytes()) == expected, 'blind PNG changed')
        for role in ('baseline', 'candidate'):
            info = scene[role]
            report = Path(info['report'])
            require(digest(report.read_bytes()) == info['report_sha256'], 'report changed')
            data, _, frame = load_run(report.parent)
            reports[role] = data
            label = 'A' if scene['A'] == role else 'B'
            require(frame == image(root / 'blind' / token / (label + '.png')), 'label mismatch')
            require(image(report.parent / 'source/01-original.png') ==
                    image(root / 'blind' / token / 'ref.png'), 'reference changed')
            require(all(data[k] == info[k] for k in ('run', 'github_sha', 'plan_sha256')),
                    'run binding mismatch')
            require(data['config']['case'] == case, 'case mismatch')
        require(scene['A'] in ('baseline', 'candidate'), 'bad key')
        other = 'candidate' if scene['A'] == 'baseline' else 'baseline'
        choices = {'A': scene['A'], 'B': other, 'tie': 'tie', None: None}
        base = reports['baseline']['native']
        original = base.get('full', base)
        rescored = reports['candidate']['baseline']['native']
        differences = {k: {'original': original[k], 'rescored': rescored[k]}
                       for k in sorted(original.keys() & rescored.keys())
                       if original[k] != rescored[k]}
        results[case] = dict(token=token, status=vote['status'], choice=choices[vote['choice']],
                             baseline_differences=differences,
                             missing_original_metrics=sorted(rescored.keys() - original.keys()))
    return results


def record(root, visual_file, scientific_file):
    attempt = root / 'attempts' / secrets.token_hex(12)
    attempt.mkdir(parents=True)
    try:
        for name, path in [('visual', visual_file), ('scientific', scientific_file),
                           ('key', root / 'key.json')]:
            (attempt / (name + '.json')).write_bytes(path.read_bytes())
        results = validate(root, read(attempt / 'key.json'), read(attempt / 'visual.json'),
                           read(attempt / 'scientific.json'))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        write(attempt / 'invalid.json', dict(status='FAIL', reason=str(exc)))
        raise ValueError(f'{attempt}: {exc}') from exc
    write(attempt / 'summary.json', dict(scenes=results))
    return attempt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'visual', 'scientific'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        print(record(args.root, args.visual, args.scientific))
    except ValueError as exc:
        parser.error(str(exc))
