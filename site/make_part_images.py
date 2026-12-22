# Draws the part pictures for the website from the STL files in prints/: python3 make_part_images.py (needs numpy, Pillow)
import numpy as np, sys, os
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));P=os.path.join(HERE,'..','prints','')
parts={'22cl':'22c_tool_station_4_ports_left_ports_1_2','22cr':'22c_tool_station_4_ports_right_ports_3_4','01':'01_base_plate','02':'02_card_module','03':'03_hold_down_frame','04b':'04b_palette_module','04c':'04c_palette_frame','05':'05_bed_clip_print_4x','06b':'06b_brush_dock_no_ledge','07':'07_tool_cartridge','08':'08_plunger_7mm_tool','16':'16_pen_cartridge_9.5mm_direct','16b':'16b_pen_cartridge_5mm_direct','19f':'19f_spring_pen_swap_frame_long_pins_one_piece','18g':'18g_spring_pen_carriage_long_side_screws','20d':'20d_tool_station_1_port','22d':'22d_tool_station_4_ports_v6_whole','25d':'25d_acrylic_a4_plate_holder_embedded_print_2x','04':'04_paint_module_5_jars',
 '01sa':'01s_base_plate_split_front_left','01sb':'01s_base_plate_split_front_right','01sc':'01s_base_plate_split_back_left','01sd':'01s_base_plate_split_back_right',
 '02sa':'02s_card_module_split_left','02sb':'02s_card_module_split_right','03sa':'03s_hold_down_frame_split_left','03sb':'03s_hold_down_frame_split_right'}
if len(sys.argv)>1: parts={k:v for k,v in parts.items() if k in sys.argv[1:]}   # only these
W,H=1200,900
for k,n in parts.items():
    b=open(P+n+'.stl','rb').read();t=np.frombuffer(b[84:],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))['v'].reshape(-1,3,3).astype(float)
    if k in('08','03'): t=t*np.array([1,-1,-1])      # shown the way they are printed
    az=np.radians(-35 if k not in('16','16b','07') else 215-180);el=np.radians(35)
    ca,sa,ce,se=np.cos(az),np.sin(az),np.cos(el),np.sin(el)
    r=np.array([ca,-sa,0]);f=np.array([sa*ce,ca*ce,-se]);u=np.cross(r,f)
    nrm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);l=np.linalg.norm(nrm,axis=1);ok=l>1e-9;t=t[ok];nrm=nrm[ok]/l[ok][:,None]
    x=t@r;y=t@u;z=t@f
    s=min((W-80)/np.ptp(x),(H-80)/np.ptp(y));X=(x-(x.min()+x.max())/2)*s+W/2;Y=H/2-(y-(y.min()+y.max())/2)*s;Z=z*s
    zb=np.full((H,W),1e9);idx=np.full((H,W),-1)
    for i in range(len(t)):
        a,c=X[i],Y[i];x0,x1=int(max(0,a.min())),int(min(W-1,a.max()+1));y0,y1=int(max(0,c.min())),int(min(H-1,c.max()+1))
        d=(a[1]-a[0])*(c[2]-c[0])-(a[2]-a[0])*(c[1]-c[0])
        if abs(d)<1e-9 or x1<x0 or y1<y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        w1=((gx-a[0])*(c[2]-c[0])-(a[2]-a[0])*(gy-c[0]))/d;w2=((a[1]-a[0])*(gy-c[0])-(gx-a[0])*(c[1]-c[0]))/d
        zz=Z[i,0]+w1*(Z[i,1]-Z[i,0])+w2*(Z[i,2]-Z[i,0]);m=(w1>=-1e-6)&(w2>=-1e-6)&(w1+w2<=1+1e-6)&(zz<zb[y0:y1+1,x0:x1+1])
        zb[y0:y1+1,x0:x1+1][m]=zz[m];idx[y0:y1+1,x0:x1+1][m]=i
    hit=idx>=0;N=np.zeros((H,W,3));N[hit]=nrm[idx[hit]]
    N[hit]*=np.where((N[hit]@f)>0,-1,1)[:,None]
    top=np.clip(N[...,2],0,1);side=np.clip(N@np.array([-.5,-.8,0.]),0,1)
    sh=.62+.38*top+.16*side;base=np.array([255,208,64.]);dark=np.array([206,150,20.])
    q=np.clip((sh-.55)/.45,0,1)[...,None];img=dark+(base-dark)*q
    e=np.zeros((H,W),bool)
    for ax in(0,1):
        nd=(N*np.roll(N,1,ax)).sum(-1)<.86;zd=np.abs(zb-np.roll(zb,1,ax))>6
        # depth steps only where the surfaces really are apart
        slope=np.abs(np.roll(zb,-1,ax)-zb);zd&=~(np.abs(np.abs(zb-np.roll(zb,1,ax))-slope)<2)
        h2=hit|np.roll(hit,1,ax);e|=(nd|zd)&h2
    e|=np.roll(e,1,0)|np.roll(e,1,1)|np.roll(np.roll(e,1,0),1,1)
    img[e]=[23,24,28];al=np.where(hit|e,255,0)
    im=Image.fromarray(np.dstack([img,al]).astype('uint8'),'RGBA').resize((480,360),Image.LANCZOS)
    im.quantize(64,method=2).save(os.path.join(HERE,'parts',k+'.png'),optimize=True)
