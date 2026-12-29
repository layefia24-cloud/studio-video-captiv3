"""Caméra et images. rendu fixe : image.py <W> <nom> fixe <dossier> <échelle> [indices de séquences]"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,plans
from math import *
from mathutils import Vector
def ouvrir(W,n):
    bpy.ops.wm.open_mainfile(filepath=f'{W}/{n}/maison.blend'); sc=bpy.context.scene; c=sc.cycles; sc.render.engine='CYCLES'; c.samples=4; c.use_adaptive_sampling=False; c.max_bounces=6; c.diffuse_bounces=0; c.glossy_bounces=2; c.transparent_max_bounces=8; c.transmission_bounces=2; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='ACCURATE'; c.denoising_quality='FAST'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    sc.render.use_persistent_data=True; sc.render.threads_mode='AUTO'; sc.render.resolution_x=720; sc.render.resolution_y=1280; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
    sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.22 
    try: sc.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; T=w.node_tree; T.nodes.clear(); N=T.nodes.new; L=T.links.new; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); r=N('ShaderNodeValToRGB'); b=N('ShaderNodeBackground'); o=N('ShaderNodeOutputWorld'); L(tc.outputs['Generated'],sp.inputs[0]); L(sp.outputs[2],r.inputs[0]); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.86,.90,.93,1); e[1].position=.55; e[1].color=(.20,.42,.80,1); q=e.new(.12); q.color=(.62,.79,.95,1); no=N('ShaderNodeTexNoise'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.3,1.3,4.5); no.inputs['Scale'].default_value=2.3; no.inputs['Detail'].default_value=7; no.inputs['Roughness'].default_value=.58; L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],no.inputs[0]); k=N('ShaderNodeMapRange'); k.interpolation_type='SMOOTHSTEP'; k.inputs[1].default_value=.5; k.inputs[2].default_value=.72; k.inputs[4].default_value=.85; L(no.outputs[0],k.inputs[0]); mc=N('ShaderNodeMix'); mc.data_type='RGBA'; L(k.outputs[0],mc.inputs[0]); L(r.outputs[0],mc.inputs[6]); mc.inputs[7].default_value=(.97,.98,1,1); L(mc.outputs[2],b.inputs[0]); L(b.outputs[0],o.inputs[0]); b.inputs[1].default_value=1.15
    cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.sensor_fit='VERTICAL'; cd.clip_start=.03; cd.clip_end=300
    return sc,cam
def viser(cam,p,c,fov): cam.location=p; cam.rotation_euler=(Vector(c)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.data.angle=radians(fov)
def pos(p,q): return ((q[0]-p['c'][0])/p['s'],-(q[1]-p['c'][1])/p['s'],q[2])
def chemin(L,t):
    P=np.array(L,float); 
    if len(P)==1: return P[0]
    d=np.r_[0,np.cumsum(np.maximum(np.linalg.norm(np.diff(P,axis=0),axis=1),1e-3))]; u=t*d[-1]; T=np.zeros_like(P); T[1:-1]=(P[2:]-P[:-2])/(d[2:]-d[:-2])[:,None]; T[0]=(P[1]-P[0])/(d[1]-d[0]); T[-1]=(P[-1]-P[-2])/(d[-1]-d[-2])
    i=min(np.searchsorted(d,u,'right')-1,len(P)-2); h=d[i+1]-d[i]; s=(u-d[i])/h; return (2*s**3-3*s**2+1)*P[i]+(s**3-2*s**2+s)*h*T[i]+(-2*s**3+3*s**2)*P[i+1]+(s**3-s**2)*h*T[i+1]
if __name__=='__main__':
    W,n,_,out,ech=sys.argv[1:6]; sc,cam=ouvrir(W,n); p=plans.PLANS[n]; sc.render.resolution_percentage=int(float(ech)*100); os.makedirs(out,exist_ok=True)
    V=p['visite']; I=[int(i) for i in sys.argv[6].split(',')] if len(sys.argv)>6 else range(-2,len(V)); t=time.time()
    for i in I:
        if i==-1: f=p['facade']; viser(cam,pos(p,f[0]),pos(p,f[2]),62)
        elif i==-2:
            for o in sc.objects: o.hide_render=o.name.startswith(('plafond','toit')) 
            viser(cam,(5,-15,17),(0,-.6,0),50)
        else: v=V[i]; u=1 if i==0 else .6; viser(cam,pos(p,chemin(v[2],u)),pos(p,chemin(v[3],u)),74)
        sc.render.filepath=f'{out}/{n}_{i+2:02d}.jpg'; bpy.ops.render.render(write_still=True)
        if i==-2:
            for o in sc.objects: o.hide_render=False
    print('images',round((time.time()-t)/len(list(I)),1),'s/image')
