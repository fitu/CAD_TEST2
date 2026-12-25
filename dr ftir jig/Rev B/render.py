"""Render the three operator views from the verified CAD, using Blender."""

import json
from pathlib import Path
import subprocess
import tempfile

from build import Pose, scene
from fixture import BENCH_Z, INDEX_GAP

ROOT = Path(__file__).resolve().parent

SHOTS = {
    '01-load': Pose('load', swing=-90, suspended=75),
    '02-index': Pose('index', delta=100, index_lock=False),
    '03-test': Pose('test', delta=100, lift=0, test=True),
}


def export_meshes(pose):
    groups = []
    for name, workplane, role in scene('large', pose):
        vertices, triangles = workplane.val().tessellate(.35, .23)
        groups.append({
            'name': name,
            'role': role,
            'vertices': [(p.x / 1000, p.y / 1000, (p.z - BENCH_Z) / 1000) for p in vertices],
            'triangles': triangles,
        })
    return groups


def main():
    output = ROOT / 'views'
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='ftir-render-') as directory:
        cache = Path(directory)
        for label, pose in SHOTS.items():
            payload = {'parts': export_meshes(pose), 'bench_z': BENCH_Z, 'lift': INDEX_GAP}
            (cache / f'{label}.json').write_text(json.dumps(payload, separators=(',', ':')))
        subprocess.run(
            ['blender', '-b', '-t', '8', '--python-exit-code', '1', '-P', str(ROOT / 'studio.py'), '--',
             str(cache), str(output)], check=True,
        )


if __name__ == '__main__':
    main()
