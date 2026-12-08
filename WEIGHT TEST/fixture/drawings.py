"""Generate engineering layout, orthographic part views and exploded view."""
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import cadquery as cq
from build import OUT, PRINT, ROOT, build, configs

def iso(ax, assembly):
    for child in assembly.children:
        vertices, triangles = child.obj.val().tessellate(.6)
        pts = [v.toTuple() for v in vertices]
        collection = Poly3DCollection([[pts[i] for i in tri] for tri in triangles],
                                     facecolors=[child.color.toTuple()[:3]],
                                     edgecolors='none')
        ax.add_collection3d(collection)
    solids = assembly.toCompound().BoundingBox()
    ax.set_xlim(solids.xmin, solids.xmax)
    ax.set_ylim(solids.ymin, solids.ymax)
    ax.set_zlim(solids.zmin, solids.zmax)
    ax.set_box_aspect((solids.xlen, solids.ylen, solids.zlen))
    ax.view_init(elev=23, azim=-48)
    ax.set_axis_off()

def views(ax, part, axes):
    coords = []
    for edge in part.Edges():
        pts, _ = edge.sample(0.25)
        coords.append([(p.toTuple()[axes[0]],p.toTuple()[axes[1]]) for p in pts])
    ax.add_collection(LineCollection(coords, colors='#1f3042', linewidths=.7))
    ax.autoscale()
    ax.set_aspect('equal')
    ax.grid(alpha=.18)
    ax.set_xlabel('mm')
    ax.tick_params(labelsize=7)

with PdfPages(ROOT / 'Manufacturing drawings.pdf') as pdf:
    for name, cfg in configs.items():
        installed, exploded = build(name, **cfg)
        fig = plt.figure(figsize=(11.7,8.3), layout='constrained')
        fig.suptitle(f'WEIGHT TEST   |   {name.upper()} ROLLER   |   Assembly layout', fontsize=16)
        iso(fig.add_subplot(2,2,1, projection='3d'),installed)
        iso(fig.add_subplot(2,2,2, projection='3d'),exploded)
        fig.axes[0].set_title('Installed')
        fig.axes[1].set_title('Exploded')
        ax = fig.add_subplot(2,1,2)
        ax.set_axis_off()
        tip = cfg['body']/2 + cfg['inner_l'] + cfg['outer_l']
        values = [
            ['Roller axis Z above measuring face', cfg['radius']],
            ['Guide planes Y, either side of sensor', f'±{cfg["station"]}'],
            ['Journal post centers Y, either side of sensor', f'±{tip+25:g}'],
            ['Catch post centers X, either side of sensor', '±180'],
            ['Bench below measuring face', 243.5],
            ['Guard top above measuring face', f'{cfg["radius"]*(1+2**.5):.2f}'],
            ['Bench fixture envelope X × Y', f'450 × {2*(tip+25+34):g}'],
        ]
        ax.table(cellText=values, colLabels=['Assembly dimension', 'mm'], loc='center',
                 cellLoc='left', colWidths=[.68,.20])
        pdf.savefig(fig)
        plt.close(fig)
    notes = {
        'weight_saddle': '90° V, 62 axial contact length\nØ72 pocket × 18 deep, Ø84 outside\nPlate 90 × 86 × 8; two 5 × 27 strap slots\nThree radial Ø3.3 M4 pilot bores at 120°',
        'bench_foot': '90 × 68 × 12; 40.6 square post pocket\n4 × Ø6.6 bench holes, 68 × 46 pattern\nØ8.5 central hole; Ø15 × 5 underside recess',
        'catch_arm': '156 × 40 × 30\nØ8.5 through with Ø15 × 8 top recess\nPost axis 22 from outer end',
        'large_journal_guide': '15.6 wide slot; guide plane 10 thick\n2.5 under Ø15 journal; 6 above to bridge\n46 wide; 0.75 axial clearance at tip',
        'small_journal_guide': '8.6 wide slot; guide plane 10 thick\n2.5 under Ø8 journal; 6 above to bridge\n46 wide; 0.75 axial clearance at tip',
        'large_retainer': '46 × 10 × 6\n2 × Ø4.5 through at 35 pitch',
        'small_retainer': '46 × 10 × 6\n2 × Ø4.5 through at 35 pitch',
    }
    for page in (list(notes)[:3],list(notes)[3:]):
        fig, ax = plt.subplots(len(page),3,figsize=(11.7,8.3),layout='constrained',
                               gridspec_kw=dict(width_ratios=[1,1,1.3]))
        fig.suptitle('WEIGHT TEST   |   Printed components   |   Units mm',fontsize=16)
        for row,name in enumerate(page):
            shape = cq.importers.importStep(str(PRINT / f'{name}.step')).val()
            for col, axes in enumerate(((0,2),(1,2))):
                views(ax[row,col],shape,axes)
                ax[row,col].set_title(('Front','Side')[col],fontsize=10)
            ax[row,2].set_axis_off()
            ax[row,2].text(0,.85,name.replace('_',' ').title(),fontsize=11,weight='bold')
            ax[row,2].text(0,.65,notes[name],fontsize=9,va='top')
        pdf.savefig(fig)
        plt.close(fig)
