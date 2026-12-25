"""Bench and camera settings for the Rev C operator views."""

import json
from pathlib import Path
import sys

import bpy

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'Rev B'))
import studio  # noqa: E402

studio.PALETTE.update({
    'dial': ((.026, .10, .18), .43, .32),
    'bearing': ((.51, .61, .70), .79, .25),
    'marking': ((.92, .95, .99), .04, .45),
})
studio.CAMERAS = {
    '01-load': ((-1.65, 1.60, 1.29), (0, .13, .28), 48),
    '02-axial': ((-1.50, .84, .92), (-.04, .07, .21), 51),
    '03-angle': ((-.085, .756, .372), (-.006, .545, .288), 58),
    '04-test': ((-1.10, .84, .86), (.01, .09, .265), 52),
}


def main():
    cache, output = map(Path, sys.argv[sys.argv.index('--')+1:])
    for name in studio.CAMERAS:
        source = cache / f'{name}.json'
        if not source.is_file():
            continue
        payload = json.loads(source.read_text())
        scene = studio.setup_scene(name, payload)
        if name == '01-load':
            for obj in scene.objects:
                if obj.name.startswith(('Illustrative web sling', 'Illustrative hoist spreader')):
                    obj.location.y += payload['carriage_y']/1000
        scene.cycles.samples = 12
        scene.render.resolution_x, scene.render.resolution_y = 1152, 768
        scene.view_settings.exposure = -.45
        scene.render.filepath = str(output / f'{name}.jpg')
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
