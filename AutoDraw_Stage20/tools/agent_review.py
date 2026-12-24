"""Prepare neutral PNG pairs from two native Egret runs. Never execute a plan."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import secrets
import tempfile

from PIL import Image


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate JSON field')
    return result


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique,
                      parse_constant=lambda token: require(False, token))


def write(path, data):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def image(path):
    with Image.open(path, formats=['PNG']) as src:
        require(src.n_frames == 1, 'animated input')
        # A fresh buffer removes textual chunks, EXIF and source filenames.
        return Image.frombytes('RGBA', src.size, src.convert('RGBA').tobytes())


def png(frame):
    buffer = io.BytesIO()
    frame.save(buffer, format='PNG')
    return buffer.getvalue()


def load_run(folder):
    report = folder / 'results.json'
    data = read(report)
    cfg = data['config']
    require(data['native_status'] == 'PASS' and data['smooth'] is False,
            'expected successful native render with smoothing OFF')
    require(re.fullmatch('[0-9a-f]{40}', data['github_sha']) and
            re.fullmatch('[1-9][0-9]*', data['run']), 'invalid GitHub run or SHA')
    require(data['plan_sha256'] == digest((folder / 'plan.json.gz').read_bytes()),
            'plan hash mismatch')
    require(cfg['source_sha256'] == data['source_sha256'] and
            re.fullmatch('[0-9a-f]{64}', data['source_sha256']), 'source mismatch')
    frame = image(folder / 'egret-full-crop.png')
    require(list(frame.size) == cfg['crop'][2:], 'crop size mismatch')
    info = {k: data[k] for k in ('run', 'github_sha', 'plan_sha256', 'source_sha256')}
    info.update(report=str(report.resolve()), report_sha256=digest(report.read_bytes()))
    return data, info, frame


def prepare_pair(base, candidate, folder):
    old, left, a = load_run(base)
    new, right, b = load_run(candidate)
    require(old['run'] != new['run'], 'expected two distinct runs')
    require((old['github_sha'], old['run']) == (new['baseline_sha'], new['baseline_run']),
            'wrong baseline')
    for k in ('case', 'source_sha256', 'palette', 'crop', 'inner_size', 'board_size'):
        require(old['config'][k] == new['config'][k], 'different ' + k)
    require(old['mode'] == new['mode'], 'renderer mode mismatch')
    require((base / 'target.png').read_bytes() == (candidate / 'target.png').read_bytes(),
            'different targets')
    ref = image(candidate / 'source/01-original.png')
    require(ref == image(base / 'source/01-original.png'), 'different originals')
    frozen = candidate / 'v4-native.png'
    if frozen.exists() or new['experiment'] == 'ENGINE001_S5_INDEPENDENT_V5_TRANSFER_T3':
        require(a == image(frozen), 'wrong frozen baseline arm')
    case = new['config']['case']
    require(isinstance(case, str) and case.strip(), 'missing case')
    values = [('baseline', a), ('candidate', b)]
    if secrets.randbelow(2):
        values.reverse()
    folder.mkdir()
    frames = {'ref': ref, 'A': values[0][1], 'B': values[1][1]}
    hashes = {}
    for label, frame in frames.items():
        data = png(frame)
        (folder / (label + '.png')).write_bytes(data)
        hashes[label] = digest(data)
    return dict(case=case, baseline=left, candidate=right, A=values[0][0], hashes=hashes)


def prepare(pairs, output):
    require(pairs and not output.exists(), 'need pairs and a fresh destination')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        root = Path(temp) / 'review'
        public = root / 'blind'
        public.mkdir(parents=True)
        scenes = {}
        runs = set()
        for base, candidate in pairs:
            token = secrets.token_hex(12)
            row = prepare_pair(base, candidate, public / token)
            scenes[token] = row
            runs.add(tuple((row[k]['run'], row[k]['github_sha']) for k in ('baseline', 'candidate')))
        require(len(runs) == 1, 'mixed runs')
        require(len({s['case'] for s in scenes.values()}) == len(pairs), 'duplicate case')
        write(root / 'key.json', dict(version=1, scenes=scenes))
        root.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--pair', type=Path, nargs=2, action='append', required=True,
                        metavar=('BASELINE', 'CANDIDATE'))
    args = parser.parse_args()
    prepare(args.pair, args.output)
