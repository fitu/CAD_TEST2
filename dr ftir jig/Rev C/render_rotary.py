"""Render photo-style operator views from the Rev C CAD."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

from build_rotary import Pose, scene
from fixture import BENCH_Z, INDEX_GAP
from indexing import LOAD_INDEX, ROOT

SHOTS = {
    '01-load': Pose('load', LOAD_INDEX, swing=-90, rotary_locked=False, suspended=75),
    '02-axial': Pose('axial', 100, axial_locked=False),
    '03-angle': Pose('angle', 100, 45),
    '04-test': Pose('test_045', 100, 45, lift=0, test=True),
}


def export_meshes(pose):
    groups = []
    for name, shape, role in scene('large', pose):
        vertices, triangles = shape.val().tessellate(.24, .2)
        groups.append({
            'name': name,
            'role': role,
            'vertices': [(p.x/1000, p.y/1000, (p.z-BENCH_Z)/1000) for p in vertices],
            'triangles': triangles,
        })
    return groups


def main():
    output = ROOT / 'views'
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='ftir-rotary-', dir=ROOT.parent.parent.parent) as folder:
        cache = Path(folder)
        for name in sys.argv[1:] or SHOTS:
            pose = SHOTS[name]
            payload = {'parts': export_meshes(pose), 'bench_z': BENCH_Z, 'lift': INDEX_GAP,
                       'carriage_y': pose.delta}
            (cache / f'{name}.json').write_text(json.dumps(payload, separators=(',', ':')))
        subprocess.run(['blender', '-b', '-t', '8', '--python-exit-code', '1',
                        '-P', str(ROOT / 'studio_rotary.py'), '--', str(cache), str(output)], check=True)


if __name__ == '__main__':
    main()
