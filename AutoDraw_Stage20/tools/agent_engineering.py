"""Optional ICM engineering backends. Preview by default, no provider configuration here."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parents[2]


def input_file(name):
    path = Path(name).resolve()
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f'missing or empty input: {path}')
    return str(path)


def command(args):
    out = args.output.resolve()
    if out.is_relative_to(REPO) or out.exists():
        raise ValueError('use a new output path outside the repository')
    if not out.parent.is_dir():
        raise ValueError("output parent must be an existing directory")
    prefix = [sys.executable, '-I', '-m']
    if args.role == 'review':
        return prefix + ['pr_agent.cli', '--diff-file', input_file(args.diff),
                         '--json-output', str(out), 'review']
    if args.iterations < 1:
        raise ValueError('iterations must be positive')
    return prefix + ['openevolve.cli', input_file(args.seed), input_file(args.evaluator),
                     '--config', input_file(args.config), '--iterations', str(args.iterations),
                     '--output', str(out)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    roles = parser.add_subparsers(dest='role', required=True)
    review = roles.add_parser('review', allow_abbrev=False)
    review.add_argument('--diff', required=True)
    evolve = roles.add_parser('evolve', allow_abbrev=False)
    for option in ('seed', 'evaluator', 'config'):
        evolve.add_argument('--' + option, required=True)
    evolve.add_argument('--iterations', type=int, required=True)
    for role in (review, evolve):
        role.add_argument('--output', type=Path, required=True)
        role.add_argument('--execute', action='store_true',
                          help='Run installed backend. May send inputs to a model and execute generated code.')
    args = parser.parse_args(argv)
    try:
        cmd = command(args)
        print(json.dumps(cmd, ensure_ascii=False), flush=True)
        if args.execute:
            out = args.output.resolve()
            subprocess.run(cmd, cwd=out.parent, check=True)
            if args.role == 'review':
                json.loads(Path(input_file(out)).read_text(encoding='utf-8'))
            elif not out.is_dir() or not any(out.iterdir()):
                raise ValueError('no evolution artifacts')
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
