# Draws the moving pieces of the homepage machine (rig/*.webp) and the assembled holders (parts/holder_*.png) from the manual's 3D model, and prints the line of numbers for index.html.
#   python3 site/make_rig_images.py     (run manual/build.py first; needs Pillow and Google Chrome; takes a few minutes)
# The frame, motors, rods and bed carrier are drawn by eye from photos of the printer. The printed parts are the real STLs.
import http.server,json,os,shutil,subprocess,tempfile,threading
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));D=tempfile.mkdtemp();OUT=os.path.join(HERE,'rig');META={}
shutil.copytree(os.path.join(HERE,'..','manual'),D,dirs_exist_ok=True)
# two-coloured pens, and light lines on black parts
PATCH=[("const partMat = () =>","export const partMat = () =>"),
("uniforms: {col: {value: new THREE.Color()},","uniforms: {col: {value: new THREE.Color()}, col2: {value: new THREE.Color()}, band: {value: new THREE.Vector2(1e6,-1e6)},"),
("`out vec3 n; out vec3 w; out float d; void main(){","`out vec3 n; out vec3 w; out float d; out float lz; void main(){ lz=position.z;"),
("in vec3 n; in vec3 w; in float d;","in vec3 n; in vec3 w; in float d; in float lz; uniform vec3 col2; uniform vec2 band;"),
("vec3 c=col*(","vec3 c=(lz>band.x && lz<band.y?col2:col)*("),
("vec4(ink,1.):bg;","vec4(B.w>.5 && max(A.r,max(A.g,A.b))<.36 ? vec3(.40,.44,.52) : ink,1.):bg;")]
s=open(D+'/draw.js').read()
for a,b in PATCH:
    assert s.count(a)==1,a
    s=s.replace(a,b)
open(D+'/draw.js','w').write(s);shutil.copy(os.path.join(HERE,'make_rig_images.html'),D+'/hero.html')

def run(jobs,dpr=1):
    """jobs: [name, layer, options]; saves name.png, returns {name: projection}"""
    done=threading.Event();META.clear()
    class Q(http.server.SimpleHTTPRequestHandler):
        def __init__(s,*a,**k):super().__init__(*a,directory=D,**k)
        def log_message(s,*a):pass
        def do_GET(s):
            if s.path=='/jobs':
                b=json.dumps(jobs).encode();s.send_response(200);s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
            else:super().do_GET()
        def do_POST(s):
            b=s.rfile.read(int(s.headers['Content-Length']));n=s.path[1:]
            if n=='done':done.set()
            elif n=='err':print('ERR',b.decode());done.set()
            elif n.startswith('meta_'):META[n[5:]]=json.loads(b)
            else:open(f'{D}/{n}.png','wb').write(b)
            s.send_response(200);s.send_header('Content-Length','0');s.end_headers()
    srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
    p=subprocess.Popen(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","--headless=new","--use-angle=metal","--no-first-run",f"--force-device-scale-factor={dpr}","--window-size=1500,1700","--user-data-dir="+tempfile.mkdtemp(dir=D),f"http://127.0.0.1:{srv.server_port}/hero.html#run"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if not done.wait(1500):print('timeout')
    p.terminate();srv.shutdown();return dict(META)

S=1.4;N=['back','bed','rods','rail','gantry','head','front'];C=['black','red','green','blue']
O=dict(az=26,el=48,w=1000,h=1200,mid=[117.5,145,-160],r=330)
p=run([(n,n,O) for n in N]+[('tool_'+c,'tool',{**O,'pen':c}) for c in C]+[('holder_'+k,k,dict(w=480,h=360,pad=1.75 if k=='spring' else 2.2)) for k in('spring','fixed','brush')],S)['back'];lay={};os.makedirs(OUT,exist_ok=True)
for n in N+['tool_'+c for c in C]:
    im=Image.open(f'{D}/{n}.png').convert('RGBA');b=im.getbbox();im.crop(b).save(f'{OUT}/{n}.webp',lossless=True,quality=100,method=6)
    lay[n]=[round(b[0]/S,1),round(b[1]/S,1),round((b[2]-b[0])/S,1),round((b[3]-b[1])/S,1)]
for k in('spring','fixed','brush'):
    im=Image.open(f'{D}/holder_{k}.png').convert('RGBA').resize((480,360),Image.LANCZOS);im.quantize(128,method=2).save(f'{HERE}/parts/holder_{k}.png',optimize=True)
r=lambda a:[round(v,4) for v in a]
print('const LAY='+json.dumps(lay,separators=(',',':'))+',O0='+json.dumps(r(p['o']))+',AX='+json.dumps([r(p[k]) for k in 'xyz'],separators=(',',':'))+';')
shutil.rmtree(D,ignore_errors=True)
