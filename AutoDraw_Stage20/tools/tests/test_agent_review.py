import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, PngImagePlugin

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_review import digest, prepare, read, write


class Pairs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / 'out'
        self.base = self.root / 'baseline'
        self.new = self.root / 'candidate'
        self.pairs = [(self.base, self.new)]
        for i, folder in enumerate((self.base, self.new), 1):
            (folder / 'source').mkdir(parents=True)
            meta = PngImagePlugin.PngInfo()
            meta.add_text('version', folder.name)
            frame = Image.new('RGBA', (3, 2), (5, 9, 15, 0))
            frame.save(folder / 'source/01-original.png', pnginfo=meta)
            frame.save(folder / 'target.png')
            frame.putpixel((0, 0), (i, 2, 3, 255))
            frame.save(folder / 'egret-full-crop.png', pnginfo=meta)
            (folder / 'plan.json.gz').write_bytes(b'fixture')
            config = dict(case='example', source_sha256='a'*64, palette=[1, 2],
                          crop=[0, 0, 3, 2], board_size=[3, 2], inner_size=[3, 2])
            write(folder / 'results.json', dict(config=config, experiment='test', native_status='PASS',
                  mode='normal', smooth=False, run=str(i), github_sha=str(i)*40,
                  baseline_run='1', baseline_sha='1'*40, plan_sha256=digest(b'fixture'),
                  source_sha256='a'*64, native={'errors': 3}, baseline={'native': {'errors': 4}}))

    def test_neutral_and_reversible(self):
        for swap in (0, 1):
            out = self.root / str(swap)
            with patch('agent_review.secrets.randbelow', return_value=swap):
                prepare(self.pairs, out)
            key = read(out / 'key.json')['scenes']
            token, = key
            public = out / 'blind' / token
            self.assertEqual({'ref.png', 'A.png', 'B.png'}, {f.name for f in public.iterdir()})
            with Image.open(public / 'A.png') as a:
                self.assertNotIn('version', a.info)
                self.assertEqual(1 + swap, a.getpixel((0, 0))[0])
                self.assertEqual(0, a.getpixel((1, 1))[3])
            self.assertEqual(('baseline', 'candidate')[swap], key[token]['A'])
            with self.assertRaises(ValueError):
                prepare(self.pairs, out)

    def test_missing_input(self):
        (self.new / 'target.png').unlink()
        with self.assertRaises(FileNotFoundError):
            prepare(self.pairs, self.out)
        self.assertFalse(self.out.exists())

    def test_duplicate_scene(self):
        with self.assertRaisesRegex(ValueError, 'duplicate case'):
            prepare(self.pairs * 2, self.out)

    def test_bad_provenance(self):
        report = self.new / 'results.json'
        for key, value in [('baseline_run', '5'), ('baseline_sha', '0'*40),
                           ('smooth', True), ('plan_sha256', 'a'*64)]:
            data = read(self.base / 'results.json')
            data.update(run='2', github_sha='2'*40)
            data[key] = value
            report.write_text(json.dumps(data))
            with self.subTest(key=key), self.assertRaises(ValueError):
                prepare(self.pairs, self.out)
            self.assertFalse(self.out.exists())

    def test_wrong_arm(self):
        (self.new / 'v4-native.png').write_bytes((self.new / 'egret-full-crop.png').read_bytes())
        with self.assertRaisesRegex(ValueError, 'arm'):
            prepare(self.pairs, self.out)

    def test_mixed_runs(self):
        import shutil
        second = self.root / 'second'
        shutil.copytree(self.new, second)
        report = second / 'results.json'
        data = read(report)
        data['run'] = '3'
        report.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'mixed runs'):
            prepare(self.pairs + [(self.base, second)], self.out)

    def test_profile_routes(self):
        from icm_query import context
        root = Path(__file__).resolve().parents[2]
        for role in ('Visual Critic', 'Scientific Critic'):
            sources = context(root, role)['sources']
            prefix = 'AutoDraw_Stage20/docs/icm/agents/'
            self.assertIn(prefix + 'CONTEXT.md', sources)
            self.assertIn(prefix + role.upper().replace(' ', '_') + '.md', sources)
