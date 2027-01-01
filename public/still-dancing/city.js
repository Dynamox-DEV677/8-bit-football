// The city round the dancer. It was built and lit in Blender (tools/still-dancing/city.py).
// Every surface has two pictures: asleep and awake. A wave that starts at her feet changes one into the other.
import * as THREE from './three.module.min.js';
import {GLTFLoader} from './gltf.min.js';

const GROUND = -.5, STAGE = 7.1;
const PARTS = ['near', 'back', 'props', 'far', 'stage', 'plaza'];
const NOISE = `float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}`;
// how awake a place is, the bright edge of the wave, and the haze far away
const MOOD = `uniform float wave,show,glow,t;uniform vec3 eye;
float edge(vec3 p){return wave-length(p.xz)+2.6*(vn(p.xz*.45+p.y*.3)-.5);}
float awake(vec3 p){return smoothstep(0.,3.5,edge(p));}
vec3 crest(vec3 p){float e=edge(p);return mix(vec3(.16,.75,.42),vec3(.62,.22,.95),smoothstep(-4.,4.,p.x))*exp(-e*e*.5)*smoothstep(0.,1.5,wave)*smoothstep(60.,20.,wave);}
vec3 haze(vec3 c,vec3 p){float d=length(p-eye),k=smoothstep(8.,70.,wave),f=1.-exp(-max(d-13.,0.)*mix(.026,.0135,k));vec3 h=mix(vec3(.215,.22,.235),mix(vec3(.1,.17,.17),vec3(.2,.105,.28),smoothstep(-45.,30.,p.x*.4-p.z*.4)),k);h*=mix(1.,.72,smoothstep(0.,40.,p.y));return mix(vec3(.05),mix(c,h,f),show);}`;

export async function makeCity({scene, F, px, small, calm, onProgress, gate}) {
  const base = new URL('city/', import.meta.url).href, tag = small ? '_s' : '';
  const files = ['city.glb', 'halos.json', ...PARTS.flatMap(p => [`${p}_a${tag}.webp`, `${p}_b${tag}.webp`])];
  let done = 0;
  const wait = ms => new Promise(r => setTimeout(r, ms));
  // Bad connection? Keep trying: wait a little longer each time, and wait for the internet to come back.
  const get = async (f, use = b => b) => {
    for (let n = 0; ; n++) {
      await gate();                              // the face tracker goes first
      try {
        const stop = new AbortController(), timer = setTimeout(() => stop.abort(), 90000);
        try {
          // after two failures a large picture is swapped for its small version
          const r = await fetch(base + (n > 1 && f.endsWith('.webp') && !small ? f.replace('.webp', '_s.webp') : f), {signal: stop.signal, cache: n ? 'reload' : 'default'});
          if (!r.ok || (r.headers.get('content-type') || '').includes('text/html')) throw Error(f + ' ' + r.status);
          const v = await use(await r.blob());
          onProgress(++done / files.length);
          return v;
        } finally { clearTimeout(timer); }
      } catch (e) {
        if (n > 5) throw e;
        if (navigator.onLine === false) await new Promise(r => { addEventListener('online', r, {once: true}); setTimeout(r, 15000); });
        else await wait(600 * 2 ** n);
      }
    }
  };
  const gltf = await get(files[0], async b => new GLTFLoader().parseAsync(await b.arrayBuffer(), ''));
  const halos = await get(files[1], async b => JSON.parse(await b.text()));
  const tex = {}, list = files.slice(2);
  const grab = async () => {
    for (let f; (f = list.shift());) {
      const bmp = await get(f, b => createImageBitmap(b, {premultiplyAlpha: 'none', colorSpaceConversion: 'none'}));
      const x = new THREE.Texture(bmp);
      x.flipY = false; x.colorSpace = THREE.NoColorSpace; x.anisotropy = 8; x.needsUpdate = true;
      if (!small) x.onUpdate = () => { bmp.close?.(); x.onUpdate = null; };   // phones keep it: they may need to draw it again after a pause
      tex[f.replace(tag + '.webp', '')] = x;
    }
  };
  await Promise.all([grab(), grab(), grab()]);

  const U = {wave: {value: 0}, show: {value: 0}, mirror: {value: 1}, eye: {value: new THREE.Vector3()}, glow: F.glow, t: F.t, pos: F.pos, life: F.life, px};
  const group = new THREE.Group(), mirrored = new THREE.Group();
  const add = (o, order, to = group) => { o.frustumCulled = false; o.renderOrder = order; to.add(o); return o; };

  const wall = (p, mir) => new THREE.ShaderMaterial({
    uniforms: {...U, A: {value: tex[p + '_a']}, B: {value: tex[p + '_b']}, mir: {value: mir}}, transparent: true, side: THREE.DoubleSide,
    vertexShader: `uniform float mir;varying vec3 w;varying vec2 q;void main(){q=uv;w=position;vec3 p=position;if(mir<0.)p.y=${(2 * GROUND).toFixed(1)}-p.y;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader: `uniform sampler2D A,B;uniform float mir;varying vec3 w;varying vec2 q;${NOISE}${MOOD}
void main(){if(mir<0.&&length(w.xz)<7.4)discard;vec3 a=texture2D(A,q).rgb,b=texture2D(B,q).rgb;b+=b*b*glow*.16;vec3 c=mix(a,b,awake(w))+crest(w)*(.12+.5*a);gl_FragColor=vec4(haze(c,w),1.);}`,
  });
  // Stone: wet places let the upside-down city underneath show through.
  const floor = p => new THREE.ShaderMaterial({
    uniforms: {...U, A: {value: tex[p + '_a']}, B: {value: tex[p + '_b']}}, transparent: true,
    vertexShader: 'varying vec3 w;varying vec2 q;void main(){q=uv;w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D A,B;uniform vec2 pos;uniform float life,mirror;varying vec3 w;varying vec2 q;${NOISE}${MOOD}
void main(){vec4 a=texture2D(A,q),b=texture2D(B,q);float k=awake(w),d=length(w.xz-pos),e=length(eye-w),fine=clamp(1.3-length(fwidth(w.xz))*45.,0.,1.);vec3 v=(eye-w)/e;float gr=.94+(.16*vn(w.xz*38.)-.08)*fine;
vec3 c=mix(a.rgb*.85,b.rgb*.62,k)*gr*mix(.42,1.,smoothstep(1.5,5.,e));c+=crest(w)*(.1+.9*a.rgb);
c+=c*mix(vec3(.5),mix(vec3(.25,1.1,.6),vec3(1.05,.45,1.5),smoothstep(-1.6,1.6,w.x-pos.x)),life)*exp(-d*d*.3)*(.5+.9*glow);
c*=1.-.5*exp(-d*d*5.);
float wet=1.-a.a,fr=pow(1.-max(v.y,0.),3.),see=clamp(wet*(.34+.6*fr)+.2*fr,0.,.9)*mirror;
gl_FragColor=vec4(haze(c*(1.-.35*wet),w),mix(1.,1.-see,show));}`,
  });
  gltf.scene.updateMatrixWorld(true);
  const geo = {};
  gltf.scene.traverse(o => { if (o.isMesh) { o.geometry.applyMatrix4(o.matrixWorld); geo[o.name] = o.geometry; } });
  for (const p of PARTS.slice(0, 4)) {
    add(new THREE.Mesh(geo[p], wall(p, 1)), -2);
    add(new THREE.Mesh(geo[p], wall(p, -1)), -20, mirrored);
  }
  add(new THREE.Mesh(geo.stage, floor('stage')), -4);
  add(new THREE.Mesh(geo.plaza, floor('plaza')), -3);
  // streets carry on into the haze
  add(new THREE.Mesh(new THREE.RingGeometry(39.5, 400, 64, 6).rotateX(-Math.PI / 2).translate(0, GROUND - .01, 0), new THREE.ShaderMaterial({
    uniforms: U, transparent: true, vertexShader: 'varying vec3 w;void main(){w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 w;${NOISE}${MOOD}void main(){gl_FragColor=vec4(haze(vec3(.06,.055,.07),w),1.);}`})), -5);

  // sky: haze over the roofs, slow cloud, a big soft moon. Below the horizon it is its own reflection.
  const moon = new THREE.Vector3(.045, .15, -1).normalize();
  const sky = add(new THREE.Mesh(new THREE.SphereGeometry(450, 32, 24), new THREE.ShaderMaterial({
    uniforms: {...U, moon: {value: moon}}, side: THREE.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);}',
    fragmentShader: `uniform vec3 moon;varying vec3 d;${NOISE}${MOOD}void main(){vec3 v=normalize(d);v.y=abs(v.y);float k=smoothstep(8.,70.,wave),y=v.y;
vec3 lo=mix(vec3(.2,.205,.22),mix(vec3(.1,.17,.17),vec3(.23,.11,.33),smoothstep(-.7,.5,v.x)),k),hi=mix(vec3(.075,.078,.088),vec3(.028,.018,.055),k),c=mix(lo,hi,smoothstep(0.,.55,y));
vec2 u=v.xz/(y+.22);float n=vn(u*1.3+t*.012)*.6+vn(u*3.1-t*.018)*.28+vn(u*7.)*.12;
float m=dot(v,moon),r=acos(clamp(m,-1.,1.))/.1;vec3 face=mix(vec3(.42,.43,.46),vec3(.62,.54,.78),k)*(.74+.34*smoothstep(.25,.75,vn(v.xy*44.)*.65+vn(v.xy*96.)*.35))*(1.-.22*r*r);
c=mix(c,face,smoothstep(1.,.965,r)*.92);c+=mix(vec3(.1,.1,.11),vec3(.2,.11,.3),k)*exp(-r*.55)*.9;
c=mix(c,lo*1.15,smoothstep(.48,.86,n)*.55*smoothstep(.02,.2,y));gl_FragColor=vec4(mix(vec3(.05),c,show),1.);}`})), -50);

  // soft glow round every sign and lamp (this is the "bloom"), and a few slow lights in the sky
  const fly = 7, H = halos.length + fly, hp = new Float32Array(H * 3), hc = new Float32Array(H * 3), hs = new Float32Array(H);
  halos.forEach((h, i) => { hp.set(h.p, i * 3); hc.set(h.c.map(v => v * h.k), i * 3); hs[i] = h.s; });
  for (let i = 0; i < fly; i++) { hs[halos.length + i] = 1.5; hc.set(i % 2 ? [.35, .2, .5] : [.12, .42, .26], (halos.length + i) * 3); }
  const hg = new THREE.BufferGeometry();
  hg.setAttribute('position', new THREE.BufferAttribute(hp, 3).setUsage(THREE.DynamicDrawUsage));
  hg.setAttribute('c', new THREE.BufferAttribute(hc, 3)); hg.setAttribute('s', new THREE.BufferAttribute(hs, 1));
  const shine = mir => new THREE.Points(hg, new THREE.ShaderMaterial({
    uniforms: {...U, mir: {value: mir}}, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `uniform float mir,px;attribute vec3 c;attribute float s;varying vec3 k;${NOISE}${MOOD}void main(){vec3 p=position;k=c*awake(p*vec3(1.,.3,1.))*show*(.5+.14*glow);if(mir<0.)p.y=${(2 * GROUND).toFixed(1)}-p.y;vec4 e=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*e;gl_PointSize=min(px*s/-e.z,1000.);}`,
    fragmentShader: 'varying vec3 k;void main(){float d=length(gl_PointCoord-.5)*2.;if(d>1.)discard;float a=1.-d;gl_FragColor=vec4(k*a*a*(.35+.65*a),1.);}'}));
  const halosUp = add(shine(1), 0), halosDown = add(shine(-1), -12, mirrored);

  scene.add(mirrored, group);
  let goal = 0;
  return {
    group,
    wake(moves) { goal = Math.max(goal, [0, 9.5, 17, 30, 130][Math.min(moves, 4)]); },
    get wave() { return U.wave.value; },
    update(dt, cam, clock) {
      U.show.value = Math.min(1, U.show.value + dt / (calm ? .6 : 2.2));
      const w = U.wave.value;
      U.wave.value = w + Math.min((goal - w) * (1 - Math.exp(-.8 * dt)), (calm ? 9 : 16) * dt * (1 + w / 30));
      U.eye.value.copy(cam.position);
      for (let i = 0; i < fly; i++) {
        const k = (halos.length + i) * 3, a = clock * (i % 2 ? .012 : -.016) * (1 + i * .1) + i * 1.7, r = 62 + i * 5;
        hp[k] = Math.sin(a) * r; hp[k + 1] = 20 + i * 2.6 + Math.sin(clock * .11 + i) * 1.2; hp[k + 2] = -Math.cos(a) * r;
      }
      hg.attributes.position.needsUpdate = true;
    },
    // slow device: first lose the reflections, then the glow
    lighter(step) { if (step > 0) { mirrored.visible = false; U.mirror.value = 0; } if (step > 1) halosUp.visible = false; },
    sky, halosDown,
  };
}
