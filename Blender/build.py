"""万兽之王  |  纯舞台    Blender 5.0
blender --background --factory-startup --python-exit-code 1 --python build.py
"""
from pathlib import Path
folder=Path(__file__).resolve().parent
def run(filename):
    p=folder/filename
    exec(compile(p.read_text(encoding='utf-8'),str(p),'exec'),globals())
for script in ['base.py','sequence.py','screen.py','kinetics.py','stage.py','fixtures.py']:
    run(script)
build_fixtures()
run('extras.py')
run('beasts.py')
build_beasts()
run('bandplus.py')
build_bandplus()
effects()
configure_canvases()
for light_item in D.lights:
    if light_item.type!='SUN':performance_light(light_item)
run('hardware.py')
run('finishing.py')
sc.frame_set(F(8,100))
sc.camera=angles[5]
bpy.context.view_layer.update()
if test:
    print('CHECK',upper.location.z,lower.location.z,lion.location.z,desk.name,sc.frame_current,flush=True)
    sc.render.resolution_x=960;sc.render.resolution_y=480;sc.cycles.samples=3
    sc.render.filepath=str(source/'test.png')
    bpy.ops.render.render(write_still=True)
else:
    if (folder/'title.py').exists():run('title.py')
    run('finish.py')

