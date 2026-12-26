from pathlib import Path
import numpy as np, bpy, gzip,json,struct
home=Path(__file__).resolve().parent
root=home.parent/'Blender'
bpy.ops.wm.open_mainfile(filepath=str(root/'万兽之王_纯舞台.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
meshes={};objects=[]
with gzip.open(home/'models.gz','wb',compresslevel=5) as buf:
 for num,kind in [('03.3','lift'),('03.1','west'),('03.2','east'),('02.11','drum'),('02.12','keys'),('02.13','monitor'),('12.1','grand')]:
    # Capture all model placements in fully exposed reference pose.
    sc.frame_set(38161 if kind!='grand' else 178009)
    if kind=='lift':
        lift=bpy.data.objects['LIFT | 中央雕塑总升降']
        for fc in lift.animation_data.drivers:fc.mute=True
        lift.location.z=0.
        bpy.context.view_layer.update()
    col=next(c for c in bpy.data.collections if c.name.startswith(num+' '))
    for ob in col.all_objects:
        if ob.type!='MESH':continue
        objtype=kind
        if ob.get('网页组'):objtype=ob['网页组']
        name=ob.data.name
        objects.append([objtype,name,list(float(x) for row in ob.matrix_world for x in row)])
        if name in meshes:continue
        big=len(ob.data.polygons)>160000
        me=ob.data
        if big:
            mod=ob.modifiers.new('LOD','DECIMATE');mod.ratio=(290000 if kind=='lift' else 164000)/len(ob.data.polygons)
            obE=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            me=obE.to_mesh()
        me.calc_loop_triangles()
        pos=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',pos.ravel())
        idx=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',idx.ravel())
        m=np.empty(len(idx),'i');me.loop_triangles.foreach_get('material_index',m)
        mats=[]
        for mat in me.materials:
            colr=list(mat.diffuse_color[:3]);em=0
            if mat.use_nodes and mat.node_tree.nodes.get('Surface') and mat.node_tree.nodes['Surface'].type=='EMISSION':em=1
            if big:colr=list(ob.get('网页底色', [.77,.381,.087] if kind!='east' else [.55,.689,.82]))
            mats.append(colr+[em])
        lo=pos.min(0);d=np.maximum(pos.max(0)-lo,1e-9)
        assert big or idx.max()<65535,(name,idx.max())
        if big:
            # Local angle-weighted wear and cavity factor; merge coincident seam points for normals.
            key=np.round((pos-lo)*61000/d).astype('u8')@np.array([1,65536,4294967296],dtype='u8')
            _,unique,rev=np.unique(key,return_index=True,return_inverse=True)
            pos=pos[unique];idx=rev.ravel()[idx].astype('i')
            a,b,c=(pos[idx[:,k]] for k in range(3))
            ns=np.cross(b-a,c-a)
            def accum(data):
                return np.column_stack([sum(np.bincount(idx[:,k],data[:,j],minlength=len(pos)) for k in range(3)) for j in range(3)])
            normal=accum(ns);normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1.e-10)
            cen=accum((a+b+c)/3)/np.maximum(np.bincount(idx.ravel(),minlength=len(pos)),1)[:,None]
            e=accum(np.tile(np.linalg.norm(b-a,axis=1)[:,None],(1,3)))[:,0]/np.maximum(np.bincount(idx.ravel(),minlength=len(pos)),1)
            depth=np.sum(normal*(cen-pos),axis=1)/np.maximum(1.e-7,e)
            shade=np.clip(.74-depth*1.15,.08,1.)
            for repeat in range(3):
                adj=accum(shade[idx].mean(axis=1)[:,None]*np.ones((1,3)))[:,0]/np.maximum(np.bincount(idx.ravel(),minlength=len(pos)),1)
                shade=.68*shade+.32*adj
            shade=np.clip(.24+1.14*(shade-.24)-.72*depth,.066,1.)
            print('detail',kind,len(pos),len(idx),np.quantile(shade,[.1,.9]),flush=True)

        buf.write(np.round((pos-lo)/d*65535).astype('<u2').tobytes())
        buf.write(idx.astype('<u4' if big else '<u2').tobytes());buf.write((np.round(shade*255) if big else m).astype('uint8').tobytes())
        meshes[name]=[len(pos),len(idx),lo.tolist(),d.tolist(),mats,big]
        if big:obE.to_mesh_clear()
(home/'models.json').write_text(json.dumps([meshes,objects],ensure_ascii=False))
print('objects',len(objects),'meshes',len(meshes),'tris',sum(meshes[n][1] for _,n,_ in objects))
bytes_expected=sum(v*6+t*(12 if big else 6)+(v if big else t) for v,t,lo,d,m,big in meshes.values())
with gzip.open(home/'models.gz','rb') as buf:
    assert len(buf.read())==bytes_expected
print('Validated model size:',bytes_expected,'bytes. Groups:',sorted(set(o[0] for o in objects)))
