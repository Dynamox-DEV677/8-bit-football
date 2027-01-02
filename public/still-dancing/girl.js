// The ballerina and the male dancer. Their shapes come from Microsoft Rocketbox (MIT, see LICENSE-rocketbox.txt), remade in
// tools/still-dancing/ballerina.py and man.py. Both move with the same code; 'man' marks the few things that differ.
// She has her own bone lengths, so only the DIRECTIONS of the recorded dance are used, and her legs are solved so her feet stay planted.
import * as THREE from './three.module.min.js';
import {steady, picture} from './load.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), {sin, cos, min, max, abs, PI, hypot, atan2, acos, sqrt, exp} = Math;
const cl = (v, a = 0, b = 1) => max(a, min(b, v)), ss = (a, b, v) => { v = cl((v - a) / (b - a)); return v * v * (3 - 2 * v); }, damp = (a, b, r, dt) => a + (b - a) * (1 - exp(-r * dt));
const ANKLE = .065, NB = 24;                     // her ankle sits this much higher than the recorded one
// light shared by her and her skirt: white from the front, green from one side behind, purple from the other
export const LIT = `uniform float life,glow,warm,t;uniform vec3 eye;
float h31(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 lit(vec3 a,vec3 p,vec3 N,vec3 E,float skin,float shine,float on){vec3 W=normalize(E-p),K=normalize(vec3(.42,.72,.82));if(dot(N,W)<0.)N=-N;
float k=dot(N,K),d=max((k+.25)/1.25,0.);d*=d;float nv=max(dot(N,W),0.),f=pow(1.-nv,2.6),g=max(dot(N,normalize(vec3(-.85,.3,-.45)))+.25,0.),u=max(dot(N,normalize(vec3(.85,.3,-.45)))+.25,0.);
vec3 c=a*(mix(vec3(.075,.07,.085),vec3(.17,.165,.2),N.y*.5+.5)+d*mix(vec3(1.05,1.07,1.12),vec3(1.95,1.88,1.84)*(1.+.12*glow),on));
c+=a*skin*on*vec3(.5,.12,.06)*smoothstep(-.35,.1,k)*smoothstep(.6,.1,k)*.7;
vec3 G=mix(vec3(.3),vec3(.1,.95,.48),on),U=mix(vec3(.34,.34,.38),vec3(.62,.14,1.),on);c+=(G*g+U*u)*(f*(.55+.35*glow)*mix(.5,1.,on)+a*.42*mix(.35,1.,on));
c+=pow(max(dot(N,normalize(K+W)),0.),mix(18.,46.,shine))*mix(.03,.22,shine)*mix(.5,1.,on);return c;}
vec3 film(vec3 c){c=c/(1.+c*.22);return pow(max(c,0.),vec3(.4545));}
vec3 stone(float l,vec3 r){return vec3(.235,.24,.258)*(.62+.75*l)*(.74+.34*n3(r*46.)+.24*n3(r*13.));}
float spread(vec3 r){return smoothstep(0.,.26,warm*1.85-length(r-vec3(0.,1.3,0.))-.3*n3(r*9.)+.02);}
vec3 wake(float s,vec3 r){return mix(vec3(.2,1.,.5),vec3(.65,.2,1.),smoothstep(-.2,.2,r.x))*s*(1.-s)*2.2;}`;

// shortest turn with a second direction kept: bone frame from a direction and a side
const mx = new THREE.Matrix4(), e1 = V(), e2 = V(), e3 = V();
const frame = (q, d, n) => { e1.copy(d).normalize(); e2.copy(n).addScaledVector(e1, -n.dot(e1)).normalize(); e3.crossVectors(e1, e2); return q.setFromRotationMatrix(mx.makeBasis(e1, e2, e3)); };

export async function makeGirl({scene, U, gate, got, man = false}) {
  const file = man ? ['man.json?2', 'man.bin?2', 'man.webp?2']                     /* a new number whenever his files change */ : ['girl.json', 'girl.bin', 'skin.webp'];
  const get = steady({base: new URL('dancer/', import.meta.url).href, gate, got});
  const [I, bin, bmp] = await Promise.all([get(file[0], async b => JSON.parse(await b.text())), get(file[1], b => b.arrayBuffer()), get(file[2], picture)]);
  const n = I.verts, H = I.head.map(h => V(...h)), b = Object.fromEntries(I.bones.map((k, i) => [k, i])); let o = 0;
  const take = (T, k) => { const a = new T(bin, o, k); o += a.byteLength; return a; };
  const g = new THREE.BufferGeometry(), at = (name, a, k, norm) => g.setAttribute(name, new THREE.BufferAttribute(a, k, norm));
  at('position', take(Int16Array, n * 4), 4); at('uv', take(Uint16Array, n * 2), 2, true); at('normal', take(Int8Array, n * 4), 4, true); at('bi', take(Uint8Array, n * 4), 4); at('bw', take(Uint8Array, n * 4), 4, true);
  const face = new THREE.InterleavedBuffer(take(Int8Array, n * 8), 8); g.setAttribute('blinkTo', new THREE.InterleavedBufferAttribute(face, 3, 0)); g.setAttribute('smileTo', new THREE.InterleavedBufferAttribute(face, 3, 3));
  g.setIndex(new THREE.BufferAttribute(take(Uint16Array, I.index), 1));
  const skin = new THREE.Texture(bmp); skin.flipY = false; skin.colorSpace = THREE.NoColorSpace; skin.anisotropy = 8; skin.needsUpdate = true;
  const B = Array.from({length: NB}, () => new THREE.Matrix4()), X = {skin: {value: skin}, B: {value: B}, warm: {value: 0}, blink: {value: 1}, smile: {value: 0}, eye: {value: V()}, life: U.life, glow: U.glow, t: U.t};
  const meshes = [1, -1].map(m => {
    const q = new THREE.Mesh(g, new THREE.ShaderMaterial({
      uniforms: {...X, mir: {value: m}}, side: man ? THREE.DoubleSide : m > 0 ? THREE.FrontSide : THREE.BackSide,
      vertexShader: `uniform mat4 B[${NB}];uniform float mir,blink,smile;attribute vec4 bi,bw;attribute vec3 blinkTo,smileTo;varying vec3 w,nn,r;varying vec2 q;
void main(){q=uv;r=position/${I.scale}.;vec3 p=r+(blinkTo*blink+smileTo*smile*1.7)/${I.face}.;${man ? 'p+=normal*min(1.,length(blinkTo)/16.)*blink*.0008;' : ''}mat4 M=B[int(bi.x)]*bw.x+B[int(bi.y)]*bw.y+B[int(bi.z)]*bw.z+B[int(bi.w)]*bw.w;w=(M*vec4(p,1.)).xyz;nn=mat3(M)*normal;gl_Position=projectionMatrix*viewMatrix*vec4(w.x,w.y*mir,w.z,1.);}`,
      fragmentShader: `uniform sampler2D skin;uniform float mir;varying vec3 w,nn,r;varying vec2 q;${LIT}
${man ? `float fold(vec3 p){float leg=smoothstep(.87,.77,p.y)*smoothstep(.12,.14,p.y)*step(abs(p.x),.33),top=smoothstep(1.36,1.1,p.y)*smoothstep(.87,.96,p.y)*step(abs(p.x),.26),s=n3(p*7.)*3.;
return leg*(.013*n3(vec3(p.x*17.+s,p.y*6.,p.z*17.-s))+.010*smoothstep(.34,.14,p.y)*n3(vec3(p.x*12.,p.y*44.+s,p.z*12.))+.006*smoothstep(.16,.0,abs(p.y-.52))*n3(vec3(p.x*9.,p.y*34.+s*2.,p.z*9.)))+top*(.024*n3(vec3(p.x*12.+s,p.y*6.-p.x*6.,p.z*12.))+.012*smoothstep(.16,.02,abs(p.y-1.05))*n3(vec3(p.x*8.,p.y*30.+p.x*14.,p.z*8.)));}` : ''}
void main(){vec3 x=texture2D(skin,q).rgb,a=pow(x,vec3(2.2));float sk=smoothstep(.07,.17,x.r-x.b),l=dot(x,vec3(.3,.6,.1)),s=spread(r);
${man ? `// loose cloth has folds; they belong to the cloth, so they move with him
float h=fold(r);vec3 px=dFdx(w),py=dFdy(w),N0=normalize(nn),c1=cross(py,N0),c2=cross(N0,px);float det=dot(px,c1);vec3 gr=sign(det)*(dFdx(h)*c1+dFdy(h)*c2);gr*=min(1.,.75*abs(det)/max(length(gr),1e-12));vec3 M=normalize(abs(det)*N0-gr+N0*1e-9);float satin=step(q.x,.5)*step(r.y,.12)*.45;vec3 V=normalize(vec3(eye.x,eye.y*mir,eye.z)-w);float b=dot(M,V);if(b<.02)M=normalize(M+V*(.02-b));` : `// satin ribbons crossed round each ankle
vec2 c=vec2(abs(r.x)-.117,r.z+.06);float an=atan(c.y,c.x),h=(r.y-.105)*62.,d1=abs(mod(an-h+3.1416,6.2832)-3.1416),d2=abs(mod(an+h+3.1416,6.2832)-3.1416),rb=(1.-smoothstep(.2,.3,min(d1,d2)))*step(.1,r.y)*step(r.y,.2);rb=max(rb,smoothstep(.006,.004,abs(r.y-.2)));if(q.x<.5)a=mix(a,vec3(.5,.44,.56),rb*step(sk,.5));
vec3 M=normalize(nn);float satin=step(q.x,.5)*step(r.y,.1)+rb*step(q.x,.5);`}
vec3 E=vec3(eye.x,eye.y*mir,eye.z),N=M,col=lit(mix(stone(${man ? 'l*2.-.35' : 'l'},r),a,s),w,N,E,sk*s,max(satin*.9,.12+.25*sk)*s,s)+wake(s,r);
if(mir<0.)col*=.5*exp(-w.y*.9);gl_FragColor=vec4(film(col),1.);}`}));
    q.frustumCulled = false; q.renderOrder = m > 0 ? 1 : -9; scene.add(q); return q;
  });

  // ---------------------------------------------------------------- her bones at rest
  const Q = () => new THREE.Quaternion(), sideX = V(1, 0, 0), UP = V(0, 1, 0), inv = (d, k) => frame(Q(), d, k).invert(), dir = (a, c) => V().subVectors(H[c], H[a]);
  const rest = {trunk: inv(UP, sideX), neck: inv(V(0, .99, .12), sideX), head: inv(V(0, .8, .6), sideX)};
  const side = s => {
    const k = s > 0 ? 'L ' : 'R ', i = m => b[k + m], u = dir(i('UpperArm'), i('Forearm')), f = dir(i('Forearm'), i('Hand')), hinge = V().crossVectors(u, f).normalize(), yaw = .245 * s, knee = V(cos(yaw * .5), 0, -sin(yaw * .5));
    return {s, clav: i('Clavicle'), armA: i('UpperArm'), armB: i('UpperArm+'), fore: i('Forearm'), hand: i('Hand'), thigh: i('Thigh'), calf: i('Calf'), foot: i('Foot'), toe: i('Toe0'),
      arm: s > 0 ? 14 : 18, leg: s > 0 ? 1 : 5, uDir: u.clone().normalize(), U: inv(u, hinge), F: inv(f, hinge), T: inv(dir(i('Thigh'), i('Calf')), knee), C: inv(dir(i('Calf'), i('Foot')), knee),
      // a flat recorded foot points about ten degrees down; that must become her flat foot
      S: inv(V(sin(yaw) * .985, -.174, cos(yaw) * .985), V(cos(yaw), 0, -sin(yaw))), a: dir(i('Thigh'), i('Calf')).length(), c: dir(i('Calf'), i('Foot')).length(),
      sole: [V(.118 * s, .004, H[i('Foot')].z - .0495), H[i('Toe0')].clone().setY(man ? .0104 : H[i('Toe0')].y), V(.16 * s, man ? .012 : .004, H[i('Toe0')].z + .0463)], n: V(s, 0, 0), bend: V(), lift: 0, q: {}, flat: 1};
  }, sides = [side(1), side(-1)];
  const R = Array.from({length: NB}, Q), at0 = Array.from({length: NB}, () => V()), t1 = V(), t2 = V(), t3 = V(), t4 = V(), q1 = Q(), q2 = Q(), q3 = Q();
  const put = (i, from) => { at0[i].copy(H[i]).sub(H[from]).applyQuaternion(R[from]).add(at0[from]); };   // where bone i starts, carried by bone "from"
  const pel = b.Pelvis, sp = [b.Spine, b.Spine1, b.Spine2], head = Q(); let gaze = 0, nextBlink = 2, shut = 1, warmGo = 0, sink = 0, first = true;

  // an arm can only swing so fast (measured from her chest), so changing steps never makes it snap
  const qi = Q(), ax = V(), loc = V();
  function steadyArm(S, key, d, most, chest) {
    loc.copy(d).applyQuaternion(qi.copy(chest).invert()); const was = S[key];
    if (!was) S[key] = loc.clone();
    else if (was.angleTo(loc) > most) { ax.crossVectors(was, loc); if (ax.lengthSq() < 1e-5) ax.set(0, 0, 1); was.applyAxisAngle(ax.normalize(), most).normalize(); }
    else was.copy(loc);
    d.copy(S[key]).applyQuaternion(chest);
  }
  function solve(P, dt, cam, clock, calm, smiling) {
    const k = first ? 1 : 1 - exp(-14 * dt);
    // hips and chest: which way they face comes from the left and right joints
    t3.subVectors(P[9], P[0]).normalize();
    for (const h of [1, 5]) {                        // the highest kicks come down a little, so her skirt stays over her leg
      t1.subVectors(P[h + 1], P[h]).normalize(); const a = Math.acos(cl(-t1.dot(t3), -1, 1)), over = a - 1.3;
      if (over > 0) { t2.crossVectors(t1, t3); if (t2.lengthSq() > .01) { q1.setFromAxisAngle(t2.normalize(), -over * .75); for (const j of [1, 2, 3]) P[h + j].sub(P[h]).applyQuaternion(q1).add(P[h]); } }
    }
    t1.subVectors(P[1], P[5]); t2.subVectors(P[9], P[0]); const hips = frame(Q(), t2, t1).multiply(rest.trunk);
    t1.subVectors(P[14], P[18]); t2.subVectors(P[11], P[9]); const chest = frame(Q(), t2, t1).multiply(rest.trunk);
    if (!calm || warmGo) chest.multiply(q1.setFromAxisAngle(sideX, -sin(clock * 1.7) * .012 * X.warm.value));             // breath
    R[pel].copy(hips); at0[pel].addVectors(P[1], P[5]).multiplyScalar(.5).add(t1.set(0, ANKLE - sink, 0));
    let from = pel; sp.forEach((i, j) => { R[i].copy(hips).slerp(chest, [.3, .68, 1][j]); put(i, from); from = i; });
    const top = sp[2], fwd = t4.set(0, 0, 1).applyQuaternion(chest).clone(), across = V(1, 0, 0).applyQuaternion(chest), upC = V(0, 1, 0).applyQuaternion(chest);
    // neck and head, looking a little towards you
    t1.subVectors(P[12], P[11]); frame(q1, t1, across).multiply(rest.neck); R[b.Neck].copy(chest).slerp(q1, .6); put(b.Neck, top);
    t1.subVectors(P[13], P[12]); frame(q1, t1, across).multiply(rest.head); q2.copy(chest).slerp(q1, .55);
    t2.subVectors(cam.position, at0[b.Neck]).normalize(); const see = atan2(t2.dot(across), t2.dot(fwd)), want = abs(see) < 1.9 ? cl(see, -1, 1) * .62 * ss(1.9, 1.2, abs(see)) * X.warm.value : 0; gaze = first ? want : damp(gaze, want, 5, dt);
    q2.premultiply(q1.setFromAxisAngle(upC, gaze)); head.copy(first ? q2 : head.slerp(q2, 1 - exp(-18 * dt))); R[b.Head].copy(head); put(b.Head, b.Neck);
    for (const S of sides) {
      const A = S.arm, L = S.leg, s = S.s;
      // ------------------------------------------------ arm
      const u = V().subVectors(P[A + 1], P[A]).normalize(), f = V().subVectors(P[A + 2], P[A + 1]).normalize(), h = V().subVectors(P[A + 3], P[A + 2]).normalize();
      const hang = ss(.55, .95, -u.dot(upC)); u.addScaledVector(across, s * .2 * hang).normalize(); f.addScaledVector(across, s * .1 * hang).normalize();     // hanging arms curve round the skirt
      f.lerp(u, .12).normalize(); h.lerp(f, .55).normalize();                                                            // ballet arms are long and round
      steadyArm(S, 'su', u, 9.5 * dt, chest); steadyArm(S, 'sf', f, 12 * dt, chest); steadyArm(S, 'sh', h, 13 * dt, chest);
      const raise = max(0, Math.asin(cl(u.dot(upC), -1, 1)) + .25) * .34; S.lift = first ? raise : S.lift + (raise - S.lift) * k;
      R[S.clav].copy(chest).multiply(q1.setFromAxisAngle(t1.set(0, 0, 1), S.lift * s)); put(S.clav, top); put(S.armA, S.clav);
      // the elbow's hinge: from the bend when there is one, otherwise from how an arm hangs
      t1.crossVectors(u, f); const bent = t1.length(); t2.crossVectors(u, fwd); if (t2.lengthSq() < .05) t2.copy(upC).multiplyScalar(-1); t2.normalize();
      t3.copy(t1).addScaledVector(t2, .22 * max(0, 1 - bent)).normalize(); S.n.lerp(t3, first ? 1 : 1 - exp(-12 * dt)); if (S.n.lengthSq() < .01) S.n.copy(t3); S.n.normalize();
      frame(q2, u, S.n).multiply(S.U);                                                                                   // the whole turn
      t1.copy(S.uDir).applyQuaternion(R[S.clav]); q3.setFromUnitVectors(t1.normalize(), u).multiply(R[S.clav]);          // without the twist
      R[S.armB].copy(q2); R[S.armA].copy(q3).slerp(q2, .5); at0[S.armB].copy(H[S.armB]).sub(H[S.armA]).applyQuaternion(R[S.armA]).add(at0[S.armA]);
      at0[S.fore].copy(H[S.fore]).sub(H[S.armA]).applyQuaternion(q2).add(at0[S.armA]); frame(R[S.fore], f, S.n).multiply(S.F); put(S.hand, S.fore);
      t1.copy(f); q1.setFromUnitVectors(t1, h); R[S.hand].copy(R[S.fore]).premultiply(q1);
      // ------------------------------------------------ leg
      put(S.thigh, pel); const toe = V().subVectors(P[L + 3], P[L + 2]).normalize(), clear = max(0, min(P[L + 2].y - .035, P[L + 3].y - .004)), hip = at0[S.thigh];
      const kneeAt = t1.subVectors(P[L + 1], P[L]).clone(), shin = V().subVectors(P[L + 2], P[L + 1]).normalize(); const air = ss(.05, .24, clear); toe.lerp(shin, .42 * air).normalize();   // stretched feet in the air
      t2.copy(kneeAt).normalize(); const kn = V().crossVectors(t2, shin).addScaledVector(t3.set(1, 0, 0).applyQuaternion(hips), .16).normalize();
      // foot
      t3.crossVectors(UP, toe); if (t3.dot(kn) < 0) t3.negate(); const level = ss(.9, .45, abs(toe.y)); const fn = kn.clone().lerp(t3.normalize(), level).normalize(); frame(q2, toe, fn).multiply(S.S);
      if (first) S.q.foot = q2.clone(); else S.q.foot.slerp(q2, 1 - exp(-22 * dt)); R[S.foot].copy(S.q.foot);
      // toes stay flat on the floor when she stands on the ball of her foot
      const tip = cl(-t1.set(0, 0, 1).applyQuaternion(R[S.foot]).y, 0, .78); R[S.toe].copy(R[S.foot]).multiply(q1.setFromAxisAngle(sideX, -Math.asin(tip) * .8 * (1 - air)));
      // put the sole exactly as high as the recorded foot
      let low = 1; S.sole.forEach((p, j) => { t1.copy(p).sub(H[S.foot]); if (j === 2) { t1.copy(p).sub(H[S.toe]).applyQuaternion(R[S.toe]).add(t2.copy(H[S.toe]).sub(H[S.foot]).applyQuaternion(R[S.foot])); } else t1.applyQuaternion(R[S.foot]); low = min(low, t1.y - (j === 1 ? .004 : 0)); });
      const ank = V(P[L + 2].x, clear - low + .002, P[L + 2].z); S.need = 0; t1.subVectors(ank, hip); let d = t1.length(); const reach = (S.a + S.c) * .9985; if (d > reach) { S.need = (d - reach) * (1 - ss(.01, .07, clear)); ank.copy(hip).addScaledVector(t1, reach / d); d = reach; }
      // knee: two bones, one triangle
      t1.subVectors(ank, hip).divideScalar(d); const x = (S.a * S.a - S.c * S.c + d * d) / (2 * d), y = sqrt(max(0, S.a * S.a - x * x)); t2.crossVectors(kn, t1).negate(); if (t2.lengthSq() < 1e-6) t2.copy(fwd); t2.normalize();
      const knee = V().copy(hip).addScaledVector(t1, x).addScaledVector(t2, y); t3.subVectors(knee, hip); frame(R[S.thigh], t3, kn).multiply(S.T); at0[S.calf].copy(knee); t3.subVectors(ank, knee); frame(R[S.calf], t3, kn).multiply(S.C);
      at0[S.foot].copy(ank); put(S.toe, S.foot);
      P[L].copy(hip); P[L + 1].copy(knee); P[L + 2].copy(ank); P[L + 3].copy(at0[S.toe]); P[A].copy(at0[S.armA]); P[A + 1].copy(at0[S.fore]); P[A + 2].copy(at0[S.hand]); P[A + 3].copy(at0[S.hand]).addScaledVector(h, .15);
    }
    sink = cl(damp(sink, sink + max(sides[0].need, sides[1].need) - .004, 16, dt || .016), 0, .09);                     // if a standing leg cannot reach, she lowers her hips
    P[0].copy(at0[pel]); P[9].copy(at0[sp[1]]);
    for (let i = 0; i < NB; i++) { t1.copy(H[i]).applyQuaternion(R[i]); B[i].makeRotationFromQuaternion(R[i]).setPosition(at0[i].x - t1.x, at0[i].y - t1.y, at0[i].z - t1.z); }
    first = false;
  }
  let mirrored = true;
  return {
    uniforms: X, meshes, sides, man,
    // where the skirt is sewn on, in the middle of her body
    waist(c, sd, up, fr) { const i = sp[0]; c.set(0, 1.075, -.012).sub(H[i]).applyQuaternion(R[i]).add(at0[i]); sd.set(1, 0, 0).applyQuaternion(R[i]); up.set(0, 1, 0).applyQuaternion(R[i]); fr.set(0, 0, 1).applyQuaternion(R[i]); },
    update(P, dt, cam, clock, {calm, awake, smiling}) {
      X.eye.value.copy(cam.position); solve(P, dt, cam, clock, calm, smiling);
      warmGo = awake ? 1 : 0; X.warm.value = cl(X.warm.value + (awake ? dt / (calm ? 1.2 : 2.4) : 0));
      // a statue keeps its eyes closed; awake, she blinks like anyone
      nextBlink -= dt; if (nextBlink < 0) nextBlink = 2.4 + Math.random() * 3.6; const wink = nextBlink < .2 ? sin(nextBlink / .2 * PI) : 0;
      shut = damp(shut, X.warm.value > .55 ? 0 : 1, 3, dt); X.blink.value = max(shut, wink, .17); X.smile.value = damp(X.smile.value, smiling * X.warm.value, 4, dt);
    },
    reflect(on) { mirrored = on; meshes[1].visible = on && meshes[0].visible; },
    show(on) { meshes[0].visible = on; meshes[1].visible = on && mirrored; first = true; },
  };
}
