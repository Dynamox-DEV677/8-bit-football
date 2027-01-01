// The city round the dancer. It was built and lit in Blender (tools/still-dancing/city.py).
// Every surface has two pictures: asleep and awake. A wave that starts at her feet changes one into the other.
// To keep it smooth, the city is cut like a cake and only the slices in front of the camera are drawn.
import * as THREE from './three.module.min.js';
import {GLTFLoader} from './gltf.min.js';
import {steady, picture} from './load.js';

const GROUND = -.5, STAGE = 7.1;
const PARTS = ['near', 'back', 'props', 'far', 'stage', 'plaza'], SLICES = 12, RIM = 7.4;
const NOISE = `float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}`;
// how awake a place is, the bright edge of the wave, and the haze far away
const MOOD = `uniform float wave,show,glow,t;uniform vec3 eye;
float edge(vec3 p){return wave-length(p.xz)+2.6*(vn(p.xz*.45+p.y*.3)-.5);}
float awake(float e){return smoothstep(0.,3.5,e);}
vec3 crest(vec3 p,float e){return mix(vec3(.16,.75,.42),vec3(.62,.22,.95),smoothstep(-4.,4.,p.x))*exp(-e*e*.5)*smoothstep(0.,1.5,wave)*smoothstep(60.,20.,wave);}
vec3 haze(vec3 c,vec3 p){float d=length(p-eye),k=smoothstep(8.,70.,wave),f=1.-exp(-max(d-13.,0.)*mix(.026,.0135,k));vec3 h=mix(vec3(.215,.22,.235),mix(vec3(.1,.17,.17),vec3(.2,.105,.28),smoothstep(-45.,30.,p.x*.4-p.z*.4)),k);h*=mix(1.,.72,smoothstep(0.,40.,p.y));return mix(vec3(.05),mix(c,h,f),show);}`;
const SKY = `uniform vec3 moon;
vec3 heaven(vec3 v){v.y=abs(v.y);float k=smoothstep(8.,70.,wave),y=v.y;
vec3 lo=mix(vec3(.2,.205,.22),mix(vec3(.1,.17,.17),vec3(.23,.11,.33),smoothstep(-.7,.5,v.x)),k),hi=mix(vec3(.075,.078,.088),vec3(.028,.018,.055),k),c=mix(lo,hi,smoothstep(0.,.55,y));
vec2 u=v.xz/(y+.22);float n=vn(u*1.3+t*.012)*.6+vn(u*3.1-t*.018)*.28+vn(u*7.)*.12;
float m=dot(v,moon),r=acos(clamp(m,-1.,1.))/.1;
if(r<1.){vec3 face=mix(vec3(.42,.43,.46),vec3(.62,.54,.78),k)*(.74+.34*smoothstep(.25,.75,vn(v.xy*44.)*.65+vn(v.xy*96.)*.35))*(1.-.22*r*r);c=mix(c,face,smoothstep(1.,.965,r)*.92);}
c+=mix(vec3(.1,.1,.11),vec3(.2,.11,.3),k)*exp(-r*.55)*.9;
c=mix(c,lo*1.15,smoothstep(.48,.86,n)*.55*smoothstep(.02,.2,y));return mix(vec3(.05),c,show);}`;

// how near a side of a triangle comes to the middle of the stage
const close = (ax, az, bx, bz) => { const x = bx - ax, z = bz - az, k = Math.max(0, Math.min(1, -(ax * x + az * z) / (x * x + z * z || 1))); return Math.hypot(ax + x * k, az + z * k); };
// Cut a ring of city into slices. Each one knows its box and how far it is from her.
function slices(g, upside) {
  const P = g.attributes.position, I = g.index.array, L = Array.from({length: SLICES}, () => ({ix: [], box: new THREE.Box3(), min: 1e9, max: 0})), v = new THREE.Vector3();
  for (let i = 0; i < I.length; i += 3) {
    const x = [0, 1, 2].map(k => P.getX(I[i + k])), z = [0, 1, 2].map(k => P.getZ(I[i + k])), far = Math.max(...x.map((a, k) => Math.hypot(a, z[k])));
    if (upside && far < RIM) continue;                                                      // under the stage: nobody can see it
    const S = L[Math.floor((Math.atan2(x[0] + x[1] + x[2], z[0] + z[1] + z[2]) / (2 * Math.PI) + 1) * SLICES) % SLICES];
    S.max = Math.max(S.max, far);
    for (let k = 0; k < 3; k++) {
      const n = I[i + k], m = (k + 1) % 3; S.ix.push(n); S.min = Math.min(S.min, close(x[k], z[k], x[m], z[m]));
      S.box.expandByPoint(v.set(x[k], upside ? 2 * GROUND - P.getY(n) : P.getY(n), z[k]));
    }
  }
  return L.filter(S => S.ix.length).map(S => {
    S.geo = new THREE.BufferGeometry(); for (const k in g.attributes) S.geo.setAttribute(k, g.attributes[k]);
    S.geo.setIndex(new THREE.BufferAttribute(new Uint16Array(S.ix), 1)); delete S.ix; return S;
  });
}

export async function makeCity({scene, cam, R, F, px, small, calm, got, gate}) {
  const base = new URL('city/', import.meta.url).href, tag = small ? '_s' : '';
  const files = ['city.glb', 'halos.json', ...PARTS.flatMap(p => [`${p}_a${tag}.webp`, `${p}_b${tag}.webp`])];
  // after two failures a large picture is swapped for its small version
  const get = steady({base, gate, got, swap: (f, n) => n > 1 && !small ? f.replace('.webp', '_s.webp') : f});
  const gltf = await get(files[0], async b => new GLTFLoader().parseAsync(await b.arrayBuffer(), ''));
  const halos = await get(files[1], async b => JSON.parse(await b.text()));
  const tex = {}, list = files.slice(2);
  const grab = async () => {
    for (let f; (f = list.shift());) {
      const bmp = await get(f, picture);
      const x = new THREE.Texture(bmp);
      x.flipY = false; x.colorSpace = THREE.NoColorSpace; x.anisotropy = 8; x.needsUpdate = true;
      if (!small) x.onUpdate = () => { bmp.close?.(); x.onUpdate = null; };   // phones keep it: they may need to draw it again after a pause
      tex[f.replace(tag + '.webp', '')] = x;
      await new Promise(r => setTimeout(r, 60)); R.initTexture(x);                           // one picture at a time, so she never freezes
    }
  };
  // after a graphics reset the chip has forgotten the pictures: fetch them again
  if (!small) R.domElement.addEventListener('webglcontextrestored', () => { for (const k in tex) get(k + '.webp', picture).then(b => { const x = tex[k]; x.dispose(); x.image = b; x.onUpdate = () => { b.close?.(); x.onUpdate = null; }; x.needsUpdate = true; }).catch(() => {}); });
  await Promise.all([grab(), grab(), grab()]);

  const U = {wave: {value: 0}, show: {value: 0}, mirror: {value: 1}, eye: {value: new THREE.Vector3()}, glow: F.glow, t: F.t, pos: F.pos, life: F.life, px};
  const group = new THREE.Group(), under = new THREE.Scene(), cut = [], wake = [];
  // Everything upside-down is drawn on its own small picture first. Wet stone then shows that picture.
  const pool = new THREE.WebGLRenderTarget(8, 8, {samples: 4}), full = new THREE.Vector2(), size = {value: new THREE.Vector2(8, 8)}, pxDown = {value: 1};
  const add = (o, order, to = group) => { o.frustumCulled = false; o.renderOrder = order; to.add(o); return o; };

  // st: 0 this slice still sleeps, 1 the wave is crossing it, 2 all awake. Only the middle one needs both pictures.
  const wall = (p, mir, S) => {
    const st = {value: 1}, rim = mir < 0 && S.min < RIM; wake.push({st, S});
    return new THREE.ShaderMaterial({
      uniforms: {...U, st, A: {value: tex[p + '_a']}, B: {value: tex[p + '_b']}, mir: {value: mir}}, side: THREE.DoubleSide,
      vertexShader: `uniform float mir;varying vec3 w;varying vec2 q;void main(){q=uv;w=position;vec3 p=position;if(mir<0.)p.y=${(2 * GROUND).toFixed(1)}-p.y;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader: `uniform sampler2D A,B;uniform float st;varying vec3 w;varying vec2 q;${NOISE}${MOOD}
void main(){${rim ? `if(length(w.xz)<${RIM})discard;` : ''}vec3 c;if(st<.5)c=texture2D(A,q).rgb;else{vec3 b=texture2D(B,q).rgb;c=b+b*b*glow*.16;if(st<1.5){vec3 a=texture2D(A,q).rgb;float e=edge(w);c=mix(a,c,awake(e))+crest(w,e)*(.12+.5*a);}}gl_FragColor=vec4(haze(c,w),1.);}`,
    });
  };
  // Stone: wet places show the upside-down picture.
  const floor = (p, S) => { const st = {value: 1}; wake.push({st, S}); return new THREE.ShaderMaterial({
    uniforms: {...U, st, pool: {value: pool.texture}, size, A: {value: tex[p + '_a']}, B: {value: tex[p + '_b']}},
    vertexShader: 'varying vec3 w;varying vec2 q;void main(){q=uv;w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D A,B,pool;uniform vec2 pos,size;uniform float life,mirror,st;varying vec3 w;varying vec2 q;${NOISE}${MOOD}
void main(){vec4 a,b;float k=1.,E=9.;if(st<1.5)a=texture2D(A,q);if(st>.5)b=texture2D(B,q);if(st<.5){b=a;k=0.;}else if(st>1.5)a=b;else{E=edge(w);k=awake(E);}float d=length(w.xz-pos),e=length(eye-w),fine=clamp(1.3-length(fwidth(w.xz))*45.,0.,1.);vec3 v=(eye-w)/e;float gr=.94+(.16*vn(w.xz*38.)-.08)*fine;
vec3 c=mix(a.rgb*.85,b.rgb*.62,k)*gr*mix(.42,1.,smoothstep(1.5,5.,e));if(E<9.)c+=crest(w,E)*(.1+.9*a.rgb);
c+=c*mix(vec3(.5),mix(vec3(.25,1.1,.6),vec3(1.05,.45,1.5),smoothstep(-1.6,1.6,w.x-pos.x)),life)*exp(-d*d*.3)*(.5+.9*glow);
c*=1.-.5*exp(-d*d*5.);
float wet=1.-a.a,fr=pow(1.-max(v.y,0.),3.),see=clamp(wet*(.34+.6*fr)+.2*fr,0.,.9)*mirror${p === 'stage' ? '*(1.-.92*smoothstep(5.2,6.7,length(w.xz)))' : ''};
gl_FragColor=vec4(mix(haze(c*(1.-.35*wet),w),texture2D(pool,gl_FragCoord.xy/size).rgb,see*show),1.);}`,
  }); };
  gltf.scene.updateMatrixWorld(true);
  const geo = {};
  gltf.scene.traverse(o => { if (o.isMesh) { o.geometry.applyMatrix4(o.matrixWorld); geo[o.name] = o.geometry; } });
  // nearest first: what is hidden behind something then costs nothing
  for (const [p, order] of [['props', 10], ['near', 11], ['back', 12], ['far', 13]]) for (const mir of [1, -1]) {
    await new Promise(r => setTimeout(r));                                                  // let her keep moving between two cuts
    for (const S of slices(geo[p], mir < 0)) {
      const m = add(new THREE.Mesh(S.geo, wall(p, mir, S)), order, mir < 0 ? under : group); m.matrixAutoUpdate = false; cut.push({m, box: S.box});
    }
  }
  add(new THREE.Mesh(geo.stage, floor('stage', {min: 0, max: STAGE})), 5);
  add(new THREE.Mesh(geo.plaza, floor('plaza', {min: STAGE - .1, max: 40})), 12);
  // streets carry on into the haze
  add(new THREE.Mesh(new THREE.RingGeometry(39.5, 400, 64, 6).rotateX(-Math.PI / 2).translate(0, GROUND - .01, 0), new THREE.ShaderMaterial({
    uniforms: U, vertexShader: 'varying vec3 w;void main(){w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 w;${NOISE}${MOOD}void main(){gl_FragColor=vec4(haze(vec3(.06,.055,.07),w),1.);}`})), 14);

  // sky: haze over the roofs, slow cloud, a big soft moon. Drawn last, only where nothing stands in front of it.
  const sky = new THREE.ShaderMaterial({
    uniforms: {...U, moon: {value: new THREE.Vector3(.045, .15, -1).normalize()}}, side: THREE.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);}',
    fragmentShader: `varying vec3 d;${NOISE}${MOOD}${SKY}void main(){gl_FragColor=vec4(heaven(normalize(d)),1.);}`});
  add(new THREE.Mesh(new THREE.SphereGeometry(450, 32, 24), sky), 20);
  add(new THREE.Mesh(new THREE.SphereGeometry(450, 32, 12, 0, 2 * Math.PI, Math.PI / 2, Math.PI / 2), sky), 20, under);

  // soft glow round every sign and lamp (this is the "bloom"), and a few slow lights in the sky
  const fly = 7, H = halos.length + fly, hp = new Float32Array(H * 3), hc = new Float32Array(H * 3), hs = new Float32Array(H), hf = new Float32Array(H).fill(-1);
  halos.forEach((h, i) => { hp.set(h.p, i * 3); hc.set(h.c.map(v => v * h.k), i * 3); hs[i] = h.s; });
  for (let i = 0; i < fly; i++) { hs[halos.length + i] = 1.5; hf[halos.length + i] = i; hc.set(i % 2 ? [.35, .2, .5] : [.12, .42, .26], (halos.length + i) * 3); }
  const hg = new THREE.BufferGeometry();
  hg.setAttribute('position', new THREE.BufferAttribute(hp, 3)); hg.setAttribute('f', new THREE.BufferAttribute(hf, 1));
  hg.setAttribute('c', new THREE.BufferAttribute(hc, 3)); hg.setAttribute('s', new THREE.BufferAttribute(hs, 1));
  const shine = mir => new THREE.Points(hg, new THREE.ShaderMaterial({
    uniforms: {...U, mir: {value: mir}, px: mir < 0 ? pxDown : px}, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `uniform float mir,px;attribute vec3 c;attribute float s,f;varying vec3 k;${NOISE}${MOOD}void main(){vec3 p=position;if(f>=0.){float a=t*(mod(f,2.)>.5?.012:-.016)*(1.+f*.1)+f*1.7,r=62.+f*5.;p=vec3(sin(a)*r,20.+f*2.6+sin(t*.11+f)*1.2,-cos(a)*r);}k=c*awake(edge(p*vec3(1.,.3,1.)))*show*(.5+.14*glow);if(mir<0.)p.y=${(2 * GROUND).toFixed(1)}-p.y;vec4 e=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*e;gl_PointSize=min(px*s/-e.z,1000.);}`,
    fragmentShader: 'varying vec3 k;void main(){float d=length(gl_PointCoord-.5)*2.;if(d>1.)discard;float a=1.-d;gl_FragColor=vec4(k*a*a*(.35+.65*a),1.);}'}));
  const halosUp = add(shine(1), 0); add(shine(-1), -12, under);

  // get everything ready for the graphics chip before it is shown, so nothing freezes when it appears
  await Promise.race([Promise.all([R.compileAsync(group, cam, scene), R.compileAsync(under, cam)]), new Promise(r => setTimeout(r, 6000))]).catch(() => {});
  scene.add(group);
  const view = new THREE.Frustum(), m4 = new THREE.Matrix4();
  let goal = 0, deep = true, seen = 0;
  return {
    group,
    wake(moves) { goal = Math.max(goal, [0, 9.5, 17, 30, 130][Math.min(moves, 4)]); },
    get wave() { return U.wave.value; },
    update(dt, cam) {
      U.show.value = Math.min(1, U.show.value + dt / (calm ? .6 : 2.2));
      const w = U.wave.value;
      U.wave.value = w + Math.min((goal - w) * (1 - Math.exp(-.8 * dt)), (calm ? 3 : 16) * dt * (1 + w / 30));
      for (const {st, S} of wake) st.value = U.wave.value < S.min - 5 ? 0 : U.wave.value > S.max + 5 ? 2 : 1;
      U.eye.value.copy(cam.position);
    },
    // just before each picture: leave out what the camera cannot see, then draw everything upside-down, small
    look(R, cam) {
      cam.updateMatrixWorld(); view.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
      for (const {m, box} of cut) m.visible = view.intersectsBox(box);
      if (!deep) return;
      if (scene.children.length !== seen) {                                                 // her own upside-down parts belong there too
        for (const o of [...scene.children]) if (o.material?.uniforms?.mir?.value < 0) { o.material.uniforms.px = pxDown; under.add(o); }
        seen = scene.children.length;
      }
      R.getDrawingBufferSize(full); const w = Math.ceil(full.x / 2), h = Math.ceil(full.y / 2);
      if (pool.width !== w || pool.height !== h) pool.setSize(w, h);
      size.value.copy(full); pxDown.value = px.value / 2;
      R.setRenderTarget(pool); R.render(under, cam); R.setRenderTarget(null);
    },
    // slow device: first lose the reflections, then the glow
    lighter(step) { if (step > 0) { deep = false; U.mirror.value = 0; } if (step > 1) halosUp.visible = false; },
    get shown() { return cut.filter(c => c.m.visible).length + ' of ' + cut.length; },
  };
}
