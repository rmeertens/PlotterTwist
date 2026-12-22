// Draws the 3D model as line drawings: flat colours, a dark outline around every part, a thin line on every crease.
import * as THREE from './vendor/three.module.min.js';

export const STYLE = {print: '#eceef1', metal: '#c3c9d2', magnet: '#e5484d', dark: '#9aa2ae', glass: '#dcebf2', paper: '#ffffff', wood: '#d9a066', bristle: '#5b4636',
  pen: '#3b6fd6', ink: '#1d4ed8', paint0: '#d6453b', paint1: '#f2a93b', paint2: '#f2d73b', paint3: '#3aa655', paint4: '#3b6fd6', paint5: '#8a4fc9'};
export const NEW = '#ffc933', INK = '#17181c';
let model, bin; const geo = {};
export async function load(base = '.') {
  [model, bin] = await Promise.all([fetch(base + '/model.json').then(r => r.json()), fetch(base + '/model.bin').then(r => r.arrayBuffer())]);
  return model;
}
function geometry(k) {
  if (geo[k]) return geo[k];
  const p = model.parts[k], g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(bin, p.v[0], p.v[1] * 3), 3));
  g.setIndex(new THREE.BufferAttribute(p.f[2] === 2 ? new Uint16Array(bin, p.f[0], p.f[1] * 3) : new Uint32Array(bin, p.f[0], p.f[1] * 3), 1));
  const f = g.toNonIndexed(); f.computeVertexNormals(); f.computeBoundingBox(); return geo[k] = f;
}
const partMat = () => new THREE.ShaderMaterial({glslVersion: THREE.GLSL3, side: THREE.DoubleSide,
  uniforms: {col: {value: new THREE.Color()}, id: {value: 0}, flat_: {value: 0}, clipP: {value: new THREE.Vector4()}, useClip: {value: 0}},
  vertexShader: `out vec3 n; out vec3 w; out float d; void main(){ vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; vec4 v=viewMatrix*p; d=-v.z;
    n=normalize(mat3(viewMatrix)*mat3(modelMatrix)*normal); gl_Position=projectionMatrix*v; }`,
  fragmentShader: `layout(location=0) out vec4 a; layout(location=1) out vec4 b; in vec3 n; in vec3 w; in float d;
    uniform vec3 col; uniform float id, flat_, useClip; uniform vec4 clipP;
    void main(){ if(useClip>.5 && dot(clipP.xyz,w)>clipP.w) discard;
      vec3 m=normalize(n); bool cut=useClip>.5 && m.z<0.;
      float l=dot(m,normalize(vec3(-.35,.75,.55))); vec3 c=col*(flat_>.5?1.:.80+.24*clamp(l,0.,1.)+.02*m.z);
      if(cut){ c=mix(col,vec3(1.),.35)*.92; float s=step(.5,fract((gl_FragCoord.x+gl_FragCoord.y)/14.)); c*=mix(.86,1.,s); m=vec3(0.,0.,1.);} 
      a=vec4(min(c,1.),d); b=vec4(m,id); }`});
const edgeMat = new THREE.ShaderMaterial({glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, transparent: true, blending: THREE.NoBlending,
  uniforms: {ta: {value: null}, tb: {value: null}, px: {value: new THREE.Vector2()}, w1: {value: 1}, w2: {value: 1}, mm: {value: 1}, ink: {value: new THREE.Color(INK)}},
  vertexShader: `out vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.);} `,
  fragmentShader: `out vec4 o; in vec2 u; uniform sampler2D ta,tb; uniform vec2 px; uniform float w1,w2,mm; uniform vec3 ink;
    void main(){ vec4 A=texture(ta,u),B=texture(tb,u); float e=0.;
      for(int i=0;i<8;i++){ float t=float(i)*.7853982; vec2 k=vec2(cos(t),sin(t));
        vec4 B1=texture(tb,u+k*w1*px); if(abs(B1.w-B.w)>.5) e=1.;
        vec2 q=k*w2; vec4 B2=texture(tb,u+q*px),A2=texture(ta,u+q*px);
        if(abs(B2.w-B.w)<.5 && B.w>1.5){ if(dot(B2.xyz,B.xyz)<.86) e=1.;
          if(B.z>.15 && B2.z>.15){ float ex=(B.x*q.x+B.y*q.y)/B.z*mm; float ex2=(B2.x*q.x+B2.y*q.y)/B2.z*mm; float dd=A2.w-A.w; if(min(abs(dd-ex),abs(dd-ex2))>.35+mm*.8) e=1.; } } }
      vec4 bg=B.w<.5?vec4(1.,1.,1.,0.):vec4(A.rgb,1.); o=e>.5?vec4(ink,1.):bg; }`});
let R; const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), edgeMat), quadScene = new THREE.Scene().add(quad), quadCam = new THREE.Camera();
quad.frustumCulled = false;

export class View {
  // o: scene, az/el (deg; az 0 = from the front, + = from the right), only/hide (id prefixes), tint {prefix: colour}, explode, fit, pad, zoom, shift, clip, plain
  constructor(canvas, o) {
    Object.assign(this, {canvas, az: 25, el: 28, explode: 1, pad: 1.06, zoom: 1, shift: [0, 0], tint: {}, line: 1}, o);
    this.scene = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, -5000, 5000); this.cam.up.set(0, 0, 1); this.cam.isManual = true;
    const s = model.scenes[this.src]; this.items = []; let id = 2;
    const keep = i => (!this.only || this.only.some(p => i.startsWith(p))) && !(this.hide || []).some(p => i.startsWith(p));
    const put = (x, add) => { if (!keep(x[0])) return; const st = model.parts[x[1]].style, m = new THREE.Mesh(geometry(x[1]), partMat());
      m.matrixAutoUpdate = false; m.base = new THREE.Matrix4().fromArray(x[2]);
      let c = STYLE[st] || STYLE.print; if (add && st === 'print' && !this.plain) c = NEW; if (add && st === 'metal' && !this.plain) c = '#8f98a6';
      for (const [p, q] of Object.entries(this.tint)) if (x[0].startsWith(p)) c = q;
      m.material.uniforms.col.value.set(c).convertLinearToSRGB(); m.material.uniforms.flat_.value = st === 'ink' || st === 'paper' ? 1 : 0;
      if (st === 'ink') { m.material.polygonOffset = true; m.material.polygonOffsetFactor = -1; }
      m.uid = x[0]; m.material.uniforms.id.value = st === 'ink' ? 1 : id++; m.add_ = add; m.geometry.computeBoundingBox(); this.scene.add(m); this.items.push(m); };
    s.have.forEach(x => put(x, null)); s.adds.forEach(a => a.items.forEach(x => put(x, a)));
    const card = this.items.find(m => m.uid === 'card'); if (card) this.items.forEach(m => { if (m.uid.startsWith('ink')) m.material.uniforms.id.value = card.material.uniforms.id.value; });
    this.byId = Object.fromEntries(this.items.map(m => [m.uid, m]));
    if (this.clip) this.items.forEach(m => { if (!(this.noclip || []).some(p => m.uid.startsWith(p))) { m.material.uniforms.useClip.value = 1; m.material.uniforms.clipP.value.set(...this.clip); } });
    this.replaces = s.replaces; this.guides = new THREE.Group(); this.scene.add(this.guides); this.pose(this.explode); this.frame();
  }
  at(path, t) { // t 1 = at the start of the path, 0 = in place
    const P = path.map(p => new THREE.Vector3(...p)), len = P.slice(1).map((p, i) => p.distanceTo(P[i])), sum = len.reduce((a, b) => a + b, 0); let s = (1 - t) * sum;
    for (let i = 0; i < len.length; i++) { if (s <= len[i] || i === len.length - 1) return P[i].clone().lerp(P[i + 1], len[i] ? Math.min(1, s / len[i]) : 1); s -= len[i]; }
  }
  far(a) { const k = (this.far_ || {})[a.group]; return k ? a.path.map(p => p.map((v, i) => v * (Array.isArray(k) ? k[i] : k))) : a.path; }
  pose(t) {
    this.t = t; const order = [...new Set(this.items.filter(m => m.add_).map(m => m.add_))], n = order.length;
    for (const m of this.items) { let k = t; if (this.sequence && m.add_) k = Math.min(1, Math.max(0, t * n - (n - 1 - order.indexOf(m.add_))));
      m.k = k; const d = m.add_ ? this.at(this.far(m.add_), k) : new THREE.Vector3(); m.on = this.host(m.add_, k); d.add(m.on); m.matrix.copy(new THREE.Matrix4().makeTranslation(d.x, d.y, d.z).multiply(m.base)); m.matrixWorld.copy(m.matrix); }
    for (const [a, b] of Object.entries(this.replaces)) if (this.byId[b] && this.byId[a]) { this.byId[a].visible = this.byId[a].k < 1; this.byId[b].visible = !this.byId[a].visible; }
  }
  host(a, k) { const h = a && a.on && this.items.find(m => m.add_ && m.add_.group === a.on); return h ? this.at(this.far(h.add_), h.k ?? k) : new THREE.Vector3(); } // glued into a part that is itself still apart
  centre(m) { const b = m.geometry.boundingBox; return b.getCenter(new THREE.Vector3()).applyMatrix4(m.matrix); }
  dir() { const a = this.az * Math.PI / 180, e = this.el * Math.PI / 180; return new THREE.Vector3(Math.sin(a) * Math.cos(e), -Math.cos(a) * Math.cos(e), Math.sin(e)); }
  frame() { // fit what is shown (also exploded) in the canvas
    const d = this.dir(); this.cam.position.copy(d); this.cam.lookAt(0, 0, 0); this.cam.updateMatrixWorld(); const inv = this.cam.matrixWorldInverse; const B = new THREE.Box3(), v = new THREE.Vector3();
    for (const m of this.items) { if (!m.visible || (this.fit && !this.fit.some(p => m.uid.startsWith(p)))) continue; const b = m.geometry.boundingBox;
      const pa = m.geometry.attributes.position, st = Math.max(1, Math.floor(pa.count / 9000)); for (let i = 0; i < pa.count; i += st) B.expandByPoint(v.fromBufferAttribute(pa, i).applyMatrix4(m.matrix).applyMatrix4(inv)); }
    if (this.box) { B.makeEmpty(); const [p, r] = this.box; v.set(...p).applyMatrix4(inv); B.expandByPoint(v.clone().addScalar(r)).expandByPoint(v.clone().addScalar(-r)); }
    this.mid = B.getCenter(new THREE.Vector3()); this.half = B.getSize(new THREE.Vector3()).multiplyScalar(.5);
    this.target = this.mid.clone().applyMatrix4(this.cam.matrixWorld);
  }
  mmpp(w, h) { return Math.max(this.half.x * 2 / w, this.half.y * 2 / h) * this.pad / this.zoom; }
  camera(w, h) { const k = this.mmpp(w, h), c = this.cam; if (this.free) { c.zoom = this.freeZoom || 1; } else { c.position.copy(this.dir().multiplyScalar(1000).add(this.target)); c.lookAt(this.target); }
    const sx = this.shift[0] * (w < 800 ? .25 : 1) * w / 1480, sy = this.shift[1] * w / 1480; // written for a 1480 px wide picture
    c.left = (-w / 2 - sx) * k; c.right = (w / 2 - sx) * k; c.top = (h / 2 + sy) * k; c.bottom = (-h / 2 + sy) * k; c.updateProjectionMatrix(); c.updateMatrixWorld(); return k / c.zoom; }
  large(a) { return a.b_ ??= geometry(a.items[0][1]).boundingBox.getSize(new THREE.Vector3()).length() > 45; }
  mkGuides(k) { // dashed line from where a part is to where it goes, hidden behind parts like everything else
    this.guides.clear(); if (this.noguides) return; const g = new THREE.CylinderGeometry(1, 1, 1, 10), cone = new THREE.ConeGeometry(1, 1, 20);
    const mat = partMat(); mat.uniforms.col.value.set(this.guideColour || '#e0322f').convertLinearToSRGB(); mat.uniforms.id.value = 1; mat.uniforms.flat_.value = 1;
    const dashes = (pts, T, at = this.arrowAt || .55, fat = 1) => { for (const p of pts) for (let i = 0; i < T.length - 1; i++) { const A = T[i].clone().add(p), B = T[i + 1].clone().add(p), L = A.distanceTo(B); if (L < k * 12) continue;
      const u = B.clone().sub(A).normalize(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), u), f = this.line * fat, dash = 9 * k * f, gap = 6 * k * f, r = 1.15 * k * f, S = fat > 1 ? L * .8 : L;
      for (let s = 0; s < S; s += dash + gap) { const l = Math.min(dash, S - s), c = new THREE.Mesh(g, mat); c.scale.set(r, l, r); c.quaternion.copy(q); c.position.copy(A).addScaledVector(u, s + l / 2); this.guides.add(c); }
      if (this.arrows !== false || fat > 1) { const h = 17 * k * f, c = new THREE.Mesh(cone, mat); c.scale.set(h * .38, h, h * .38); c.quaternion.copy(q); if (this.reverse) c.rotateX(Math.PI); c.position.copy(A).addScaledVector(u, L * at); this.guides.add(c); } } };
    for (const m of this.items) { if (!m.add_ || m.k < .02 || (this.guideFor && !this.guideFor.some(p => m.uid.startsWith(p)))) continue; const a = m.add_;
      const bb = m.geometry.boundingBox, sz = bb.getSize(new THREE.Vector3()), lead = a.items[0][0] === m.uid; let pts;
      if (a.items.length > 1 && this.large(a) || sz.length() > 60 || a.items.length > 12) { if (!lead) continue; const c = bb.getCenter(new THREE.Vector3()); pts = (this.corner || {})[a.group] ? this.corner[a.group].map(p => new THREE.Vector3(...p)) :
          sz.x > 60 && sz.y > 40 ? [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(q => new THREE.Vector3(c.x + q[0] * sz.x * .5, c.y + q[1] * sz.y * .5, c.z)) : [c]; pts.forEach(p => p.applyMatrix4(m.base)); }
      else pts = [bb.getCenter(new THREE.Vector3()).applyMatrix4(m.base)];
      const path = this.far(a), T = path.map(p => new THREE.Vector3(...p).add(m.on)); dashes(pts, T); }
    for (const [a, b] of this.moved ? [] : this.lines || []) if (this.t > .98 || this.explode === 0) dashes([new THREE.Vector3()], [new THREE.Vector3(...a), new THREE.Vector3(...b)], .82, 1.7);
  }
  render(ss = 2) {
    const dpr = window.devicePixelRatio || 1, w = this.canvas.clientWidth, h = this.canvas.clientHeight; if (!w || !h) return; const W = Math.round(w * dpr * ss), H = Math.round(h * dpr * ss);
    if (!R) { R = new THREE.WebGLRenderer({alpha: true, premultipliedAlpha: false, preserveDrawingBuffer: true, antialias: false}); R.outputColorSpace = THREE.LinearSRGBColorSpace; R.setPixelRatio(1); }
    if (R.W !== W || R.H !== H) { R.setSize(W, H, false); R.W = W; R.H = H; }
    if (!R.rt || R.rt.width !== W || R.rt.height !== H) { R.rt?.dispose(); R.rt = new THREE.WebGLRenderTarget(W, H, {count: 2, type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter}); }
    this.k = this.camera(w, h); this.mkGuides(this.k); const mm = this.k / dpr / ss;
    R.setRenderTarget(R.rt); R.setClearColor(0, 0); R.clear(); R.render(this.scene, this.cam);
    const U = edgeMat.uniforms; U.ta.value = R.rt.textures[0]; U.tb.value = R.rt.textures[1]; U.px.value.set(1 / W, 1 / H); U.mm.value = mm; U.w1.value = 1.0 * dpr * ss * this.line; U.w2.value = .55 * dpr * ss * this.line;
    R.setRenderTarget(null); R.clear(); R.render(quadScene, quadCam);
    this.canvas.width = Math.round(w * dpr); this.canvas.height = Math.round(h * dpr); const c = this.canvas.getContext('2d'); c.imageSmoothingQuality = 'high'; c.drawImage(R.domElement, 0, 0, this.canvas.width, this.canvas.height);
    this.onrender?.();
  }
  project(p) { const v = (typeof p === 'string' ? this.centre(this.byId[p]) : new THREE.Vector3(...p)).clone().project(this.cam); return [(v.x + 1) / 2 * this.canvas.clientWidth, (1 - v.y) / 2 * this.canvas.clientHeight]; }
}
export {THREE};
