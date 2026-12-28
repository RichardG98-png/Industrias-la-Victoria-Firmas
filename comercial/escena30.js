// Comercial Victory Premium, lanzamiento de 30 s (9:16 y 16:9). Todo se calcula en función de t: render(t) es determinista.
// Vista previa: servir esta carpeta y abrir escena.html?f=9x16 (o 16x9). Exportar: node render.mjs
const Q = new URLSearchParams(location.search);
const VERT = (Q.get('f') || '9x16') === '9x16';
const [W, H] = VERT ? [1080, 1920] : [1920, 1080];
export const DUR = 30;

const out = document.getElementById('out'); out.width = W; out.height = H;
const ctx = out.getContext('2d');
const glc = new OffscreenCanvas(W, H);
const gl = glc.getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true });
gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear');
const aniso = gl.getExtension('EXT_texture_filter_anisotropic');

// ---------- utilidades ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const mix = (a, b, k) => a + (b - a) * k;
const sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const outExpo = x => x >= 1 ? 1 : 1 - 2 ** (-10 * clamp(x));
const outCubic = x => 1 - (1 - clamp(x)) ** 3;
const inOut = x => { x = clamp(x); return x < .5 ? 8 * x ** 4 : 1 - (-2 * x + 2) ** 4 / 2; };
const V = (a, b, k) => a.map((v, i) => mix(v, b[i], k));
const rng = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const px = (x, y, z = .17) => [(x - 590) / 1000, (1885 - y) / 1000, z];   // píxel de la foto -> mundo

const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(...a); return a.map(v => v / l); };
function camera({ pos, tgt, fov, roll = 0, shift = [0, 0] }) {
  const f = norm(sub(tgt, pos)); let r = norm(cross(f, [Math.sin(roll), Math.cos(roll), 0])); const u = cross(r, f);
  const view = new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, -dot(r, pos), -dot(u, pos), dot(f, pos), 1]);
  const T = Math.tan(fov * Math.PI / 360), n = .05, F = 40, a = W / H;       // fov vertical
  const proj = new Float32Array([1 / (T * a), 0, 0, 0, 0, 1 / T, 0, 0, -shift[0], -shift[1], -(F + n) / (F - n), -1, 0, 0, -2 * F * n / (F - n), 0]);
  return { pos, f, r, u, T, a, shift, view, vp: mul(proj, view) };
}
const project = (c, p) => { const q = [0, 1, 2, 3].map(i => c.vp[i] * p[0] + c.vp[4 + i] * p[1] + c.vp[8 + i] * p[2] + c.vp[12 + i]); return [q[0] / q[3], q[1] / q[3], q[3]]; };

// ---------- GL ----------
const HEAD = `#version 300 es
precision highp float; precision highp int;
`;
const COMMON = `
uniform float uT;
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float box(float x,float c,float w,float s){return smoothstep(w+s,w-s,abs(x-c));}
// estudio virtual: dos ventanas de luz laterales, una cenital y un relleno frio
vec3 studio(vec3 d,float turn){
  float a=atan(d.x,d.z)+turn; float e=d.y;
  vec3 c=vec3(.010,.028,.075)*(1.+e);
  c+=vec3(1.0,1.03,1.1)*2.6*box(a,1.05,.13,.13)*box(e,.12,.55,.2);
  c+=vec3(.55,.80,1.2)*1.7*box(a,-1.25,.09,.12)*box(e,.05,.6,.2);
  c+=vec3(.9,1.0,1.15)*1.6*smoothstep(.72,.92,e);
  return c;}
`;
function prog(vs, fs) {
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const o = gl.createShader(t); gl.shaderSource(o, HEAD + COMMON + s); gl.compileShader(o);
    if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o) + s.slice(0, 200));
    gl.attachShader(p, o);
  }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const U = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
    const { name, type } = gl.getActiveUniform(p, i); U[name] = { l: gl.getUniformLocation(p, name), type };
  }
  return (vals = {}) => {
    gl.useProgram(p); let unit = 0;
    for (const k in vals) {
      const u = U[k]; if (!u) continue; const v = vals[k];
      if (u.type === gl.SAMPLER_2D) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, v.tex || v); gl.uniform1i(u.l, unit++); }
      else if (u.type === gl.FLOAT_MAT4) gl.uniformMatrix4fv(u.l, false, v);
      else gl[{ [gl.FLOAT]: 'uniform1f', [gl.FLOAT_VEC2]: 'uniform2fv', [gl.FLOAT_VEC3]: 'uniform3fv', [gl.FLOAT_VEC4]: 'uniform4fv' }[u.type]](u.l, v);
    }
  };
}
const FS_V = `out vec2 v;void main(){v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(v*2.-1.,0,1);}`;
const emptyVAO = gl.createVertexArray();
const full = () => { gl.bindVertexArray(emptyVAO); gl.drawArrays(gl.TRIANGLES, 0, 3); };
function fbo(w, h, depth) {
  const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, w, h);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  if (depth) { const r = depth === true ? gl.createRenderbuffer() : depth; gl.bindRenderbuffer(gl.RENDERBUFFER, r); if (depth === true) gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); tex.depth = r; gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, r); }
  return { tex, f, w, h };
}
const bind = (o, clear) => { gl.bindFramebuffer(gl.FRAMEBUFFER, o ? o.f : null); gl.viewport(0, 0, o ? o.w : W, o ? o.h : H); if (clear) { gl.clearColor(...clear); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); } };
const loadImg = async u => createImageBitmap(await (await fetch(u)).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
function texture(img, srgb) {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texImage2D(gl.TEXTURE_2D, 0, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE);
  if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 4);
  return t;
}

// ---------- programas ----------
const pBack = prog(FS_V, `
in vec2 v;out vec4 o;uniform sampler2D uRefl;uniform mat4 uVP;uniform vec3 uCam,uF,uR,uU;uniform vec2 uTA,uShift,uRes;uniform float uGlow,uHit;uniform vec3 uTint;
vec3 wall(vec3 d){
  // resplandor detras del envase con rayos, eco del destello de la etiqueta
  float k=(-1.7-uCam.z)/min(d.z,-.05);vec2 p=(uCam+d*k).xy-vec2(-.05,1.0);
  float r=length(p*vec2(1.,.8));float a=atan(p.y,p.x);
  float ray=ns(vec2(a*5.+uT*.10,uT*.13))*.6+ns(vec2(a*13.-uT*.16,3.))*.4;ray=pow(ray,2.2);
  vec3 c=vec3(.0012,.0060,.0273)*(.75+.25*uGlow);
  c+=vec3(.0137,.159,.631)*exp(-r*1.75)*.34*uGlow;
  c+=vec3(.0137,.159,.631)*exp(-r*r*2.6)*.50*uGlow;
  c+=vec3(.02,.17,.55)*ray*exp(-r*1.35)*1.25*uGlow;
  c+=uTint*exp(-length(p-vec2(-.9,-.7))*2.0)*uGlow;
  // bokeh
  for(int i=0;i<2;i++){float s=i==0?3.2:5.5;vec2 q=p*s+vec2(float(i)*7.,-uT*.14*s*.5);vec2 id=floor(q);vec2 f=fract(q)-.5;
    vec2 j=vec2(h21(id+3.),h21(id+9.))-.5;float R=.05+.13*h21(id+5.);float on=step(.62,h21(id));
    c+=on*vec3(.10,.38,.9)*.07*uGlow*smoothstep(R,R*.8,length(f-j*.55))*exp(-r*.8)*(.5+.5*sin(uT*1.3+h21(id)*40.));}
  return c;}
void main(){
  vec2 n=v*2.-1.-uShift;vec3 d=normalize(uF+uR*n.x*uTA.x*uTA.y+uU*n.y*uTA.x);
  vec3 c=wall(d);
  if(d.y<-.0005){
    float k=-uCam.y/d.y;vec3 p=uCam+d*k;
    if(p.z>-6.){
      vec2 q=p.xz-vec2(0.,.0);float rr=length(q*vec2(1.,1.25));
      float wv=0.;vec2 g=vec2(0);
      // ondas del impacto
      if(uHit>0.){float fr=uHit*1.35+.35;float e=exp(-pow((rr-fr)*2.2,2.))*exp(-uHit*.7);g+=normalize(q)*cos((rr-uHit*1.0)*34.)*e*.16;}
      vec2 w1=p.xz*7.+uT*.35;g+=(vec2(ns(w1+vec2(.1,0)),ns(w1+vec2(0,.1)))-ns(w1))*.55;
      vec3 N=normalize(vec3(-g.x,1.,-g.y));vec3 R=reflect(d,N);
      float F=.05+.95*pow(1.-max(dot(-d,N),0.),4.);
      vec4 cp=uVP*vec4(p,1.);vec2 uv=cp.xy/cp.w*.5+.5+vec2(g.x,g.y*1.4)*.16;
      vec4 rf=vec4(0);float bl=.0025+.004*smoothstep(0.,1.,abs(p.z));
      for(int i=0;i<9;i++){vec2 of=vec2(float(i%3)-1.,float(i/3)-1.);rf+=texture(uRefl,uv+of*bl);}rf/=9.;
      vec3 wl=wall(normalize(vec3(R.x,max(R.y,.02),min(R.z,-.06))));
      vec3 fl=vec3(.0015,.006,.022)*uGlow*exp(-rr*.7)+mix(wl*.55,rf.rgb*.62,rf.a)*(.35+.65*F);
      fl*=1.-.72*exp(-pow(length(q*vec2(1.,1.7)/vec2(.45,.45)),4.))*(1.-rf.a);
      c=mix(c,fl,smoothstep(-6.,-2.2,p.z));
    }}
  o=vec4(c,1);}`);

const pBottle = prog(`
in vec2 aP;uniform sampler2D uNrm;uniform mat4 uVP,uM;uniform float uMir;out vec2 uv;out vec3 wp;
void main(){uv=aP;float z=textureLod(uNrm,aP,2.).b*.17;vec3 p=vec3((aP.x*1194.-590.)/1000.,(1885.-aP.y*2000.)/1000.,z);
 vec4 w=uM*vec4(p,1.);wp=w.xyz;w.y*=uMir;gl_Position=uVP*w;}`, `
in vec2 uv;in vec3 wp;out vec4 o;uniform sampler2D uCol,uNrm,uMsk,uLab,uLabM;uniform mat4 uM;uniform vec3 uCam,uRimL,uRimR;uniform float uAmb,uTurn,uSpec,uGlint,uSweep;uniform vec4 uSpot,uIc;
void main(){
  vec4 k=texture(uMsk,uv);float a=k.r;if(a<.02)discard;
  vec3 base=texture(uCol,uv).rgb;
  // etiqueta del arte original, a 4x la resolucion de la foto
  vec2 lu=(uv*vec2(1194.,2000.)-vec2(200.,576.))/vec2(544.,1096.);if(lu.x>0.&&lu.x<1.&&lu.y>0.&&lu.y<1.)base=mix(base,texture(uLab,lu,-.4).rgb,texture(uLabM,lu).r);vec3 nm=texture(uNrm,uv).rgb;vec2 xy=(nm.rg*255.-128.)/127.;
  float lab=k.g,cap=k.b;
  vec3 N=vec3(xy,sqrt(max(1.-dot(xy,xy),.02)));
  vec3 Nl=normalize(mix(N,vec3(xy*.45,1.),lab));
  // micrograno de polietileno soplado; se desvanece de lejos para no centellear
  vec2 gp=uv*vec2(1194.,2000.)*.85;float fade=(1.-smoothstep(.45,1.3,length(fwidth(gp))))*(1.-lab)*(1.-cap);
  float g0=ns(gp);vec2 gr=vec2(ns(gp+vec2(.5,0.))-g0,ns(gp+vec2(0.,.5))-g0);Nl=normalize(Nl+vec3(gr*.085*fade,0.));
  float bodyM=(1.-lab)*(1.-cap);
  Nl=normalize(mat3(uM)*Nl);N=normalize(mat3(uM)*N);
  vec3 Vv=normalize(uCam-wp);vec3 R=reflect(-Vv,Nl);
  float fr=pow(1.-clamp(dot(N,Vv),0.,1.),3.);
  vec2 sd=(wp.xy-uSpot.xy)/(uSpot.z*vec2(1.25,.36));sd*=sd;float spot=exp(-dot(sd,sd)*.8);
  float ic=0.;vec2 cs[4]=vec2[4](vec2(-.178,.681),vec2(-.172,.585),vec2(-.128,.483),vec2(-.062,.388));
  for(int i=0;i<4;i++){vec2 q=(vec2(uv.x*1194.-590.,1885.-uv.y*2000.)/1000.-cs[i])/vec2(.150,.052);q*=q;ic+=exp(-dot(q,q)*.7)*uIc[i];}
  float lit=mix(uAmb,1.,clamp(spot*uSpot.w+min(ic,1.35),0.,1.35));
  // luz que barre: revela el envase de abajo hacia arriba en la apertura
  vec3 c=base*lit*mix(1.,1.06,lab);
  vec3 env=studio(R,uTurn);
  float gloss=mix(mix(.10,.012,lab),.42,cap);
  // dos capas: piel satinada (brillo ancho) y barniz fino en angulo rasante
  vec3 Hs=normalize(normalize(vec3(sin(1.05-uTurn),.25,cos(1.05-uTurn)))+Vv);
  float sheen=pow(max(dot(Nl,Hs),0.),14.);
  c+=bodyM*uSpec*(vec3(.30,.55,.95)*sheen*.075);
  // translucidez: la pared delgada deja pasar algo de luz hacia el contorno
  c+=bodyM*base*vec3(.5,.9,1.25)*pow(1.-clamp(dot(N,Vv),0.,1.),2.)*.55*lit;
  vec3 tint=mix(vec3(1),vec3(1.,.70,.33),cap);
  c+=env*tint*(gloss+fr*.22*(1.-lab))*uSpec;
  c+=(uRimL*smoothstep(.45,1.,-N.x)*.6+uRimR*smoothstep(.3,1.,N.x))*fr*.9*(1.-lab)*mix(vec3(1),vec3(1.2,.85,.5),cap);
  // destello diagonal sobre etiqueta y tapa
  float gd=(wp.x+wp.y*.42)-uGlint;c+=vec3(.75,.9,1.)*(exp(-gd*gd*900.)*.34+exp(-gd*gd*60.)*.02)*(lab*.8+.35+cap*.6)*uSweep;
  o=vec4(c,a);}`);

// campo de agua (metaballs en espacio de pantalla)
const pField = prog(`
layout(location=0) in vec4 aA;layout(location=1) in vec4 aV;uniform mat4 uVP;uniform vec3 uR,uU;uniform vec2 uLayer;out vec2 q;out float w;
void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;q=c;w=aV.w;
 vec2 sv=vec2(dot(aV.xyz,uR),dot(aV.xyz,uU));float l=length(sv);vec2 d=l>1e-4?sv/l:vec2(1,0);float st=1.+min(l*.55,1.6);
 vec2 e=d*c.x*st+vec2(-d.y,d.x)*c.y/sqrt(st);
 vec3 p=aA.xyz+(uR*e.x+uU*e.y)*aA.w;gl_Position=uVP*vec4(p,1.);
 bool back=aA.z<0.03;if(back!=(uLayer.x<.5)||aA.w<=0.)gl_Position=vec4(9,9,9,1);}`, `
in vec2 q;in float w;out vec4 o;void main(){float r=dot(q,q);if(r>1.)discard;float g=(1.-r);g*=g;o=vec4(g*w,0,0,1);}`);
const pWater = prog(FS_V, `
in vec2 v;out vec4 o;uniform sampler2D uSc,uFd;uniform vec2 uRes;uniform vec3 uR,uU,uF;uniform float uTurn,uLum;
float hf(vec2 p){float f=texture(uFd,p).r;return 1.-exp(-max(f-.55,0.)*.42);}
void main(){
  vec3 bg=texture(uSc,v).rgb;float f=texture(uFd,v).r;float a=smoothstep(.50,.72,f);
  if(a<=0.){o=vec4(bg,1);return;}
  vec2 e=1.6/uRes;vec2 g=vec2(hf(v+vec2(e.x,0))-hf(v-vec2(e.x,0)),hf(v+vec2(0,e.y))-hf(v-vec2(0,e.y)));
  vec2 e2=e*3.5;vec2 g2=vec2(hf(v+vec2(e2.x,0))-hf(v-vec2(e2.x,0)),hf(v+vec2(0,e2.y))-hf(v-vec2(0,e2.y)))/3.5;
  g=mix(g,g2,.6)*uRes.y*.0165;
  vec3 n=normalize(vec3(-g*1.45,1.));vec3 N=n.x*uR+n.y*uU-n.z*uF;
  float th=hf(v);float F=.03+.97*pow(1.-n.z,3.6);
  vec2 of=-n.xy*.10*vec2(uRes.y/uRes.x,1.);
  vec3 rf=vec3(texture(uSc,v+of*.985).r,texture(uSc,v+of).g,texture(uSc,v+of*1.015).b);
  rf*=mix(vec3(1),vec3(.62,.88,1.),th*.7);
  vec3 R=reflect(uF,N);vec3 c=rf*(1.-F)+studio(R,uTurn*.4)*F*.85*uLum;
  vec3 L1=normalize(vec3(.55,.75,.5)),L2=normalize(vec3(-.8,.35,.35)),Hh=normalize(L1-uF);
  c+=uLum*(vec3(1.)*pow(max(dot(N,Hh),0.),90.)*4.2+vec3(.45,.75,1.)*pow(max(dot(N,normalize(L2-uF)),0.),60.)*1.1);
  c+=vec3(.12,.42,.80)*pow(1.-n.z,2.6)*.20*uLum;c*=mix(.62,1.15,smoothstep(-.6,.7,n.y+n.x*.5));
  o=vec4(mix(bg,c,a),1);}`);

// gotas sueltas con refraccion y desenfoque por profundidad
const pDrop = prog(`
layout(location=0) in vec4 aA;layout(location=1) in vec4 aV;uniform mat4 uVP;uniform vec3 uR,uU,uF,uCam;uniform float uFocus,uAp;out vec2 q;out float bl;out float br;
void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;float dz=dot(aA.xyz-uCam,uF);
 float coc=abs(1./max(dz,.05)-1./uFocus)*uAp*dz;float r=aA.w;float R=r+coc;bl=clamp(coc/R,0.02,.98);br=aV.w*mix(1.,r*r/(R*R)*1.6,smoothstep(.2,.8,bl));
 q=c;vec3 p=aA.xyz+(uR*c.x+uU*c.y*1.06)*R;gl_Position=uVP*vec4(p,1.);if(dz<.12||aA.w<=0.)gl_Position=vec4(9,9,9,1);}`, `
in vec2 q;in float bl;in float br;out vec4 o;uniform sampler2D uSc;uniform vec2 uRes;uniform vec3 uR,uU,uF;uniform float uTurn;
void main(){float r=length(q);if(r>1.)discard;float a=1.-smoothstep(1.-max(bl,.06),1.,r);
 vec2 m=q*.985;vec3 n=vec3(m,sqrt(1.-dot(m,m)));vec3 N=n.x*uR+n.y*uU-n.z*uF;vec2 s=gl_FragCoord.xy/uRes;
 float F=.03+.97*pow(1.-n.z,3.2);vec3 rf=texture(uSc,clamp(s-n.xy*r*vec2(uRes.y/uRes.x,1.)*.07,0.,1.)).rgb;
 vec3 c=rf*(1.-F*.8)*1.12+studio(reflect(uF,N),uTurn*.4)*F*.8;
 float sp=smoothstep(.17+bl*.2,.05,length(q-vec2(.36,.42)));c+=sp*2.6*vec3(1,1.02,1.08);
 c+=vec3(.25,.6,1.)*smoothstep(.45,.95,length(q-vec2(.25,.3)))*.22;
 vec3 soft=rf*.55+vec3(.16,.42,.85)*.5;c=mix(c,soft,smoothstep(.25,.7,bl));
 o=vec4(c,1.)*a*clamp(br,0.,1.);}`);
// polvo de agua luminoso
const pMist = prog(`
layout(location=0) in vec4 aA;layout(location=1) in vec4 aV;uniform mat4 uVP;uniform vec3 uR,uU;out vec2 q;out float b;
void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;q=c;b=aV.w;gl_Position=uVP*vec4(aA.xyz+(uR*c.x+uU*c.y)*aA.w,1.);}`, `
in vec2 q;in float b;out vec4 o;void main(){float r=dot(q,q);o=vec4(vec3(.55,.82,1.)*exp(-r*5.)*(1.-r)*b*step(r,1.),0);}`);

const pDown = prog(FS_V, `in vec2 v;out vec4 o;uniform sampler2D uSc;uniform vec2 uPx;uniform float uTh;
void main(){vec3 c=vec3(0);for(int i=0;i<4;i++){vec2 d=vec2(i&1,i>>1)*2.-1.;vec3 s=min(texture(uSc,v+d*uPx).rgb,vec3(6.));float l=max(s.r,max(s.g,s.b));c+=s*(uTh>0.?smoothstep(uTh,uTh+.9,l):1.);}o=vec4(c/4.,1);}`);
const pBlur = prog(FS_V, `in vec2 v;out vec4 o;uniform sampler2D uSc;uniform vec2 uPx;
void main(){vec3 c=vec3(0);float w=0.;for(int i=-7;i<=7;i++){float g=exp(-float(i*i)/18.);c+=texture(uSc,v+uPx*float(i)).rgb*g;w+=g;}o=vec4(c/w,1);}`);
const pPost = prog(FS_V, `
in vec2 v;out vec4 o;uniform sampler2D uSc,uB0,uB1,uB2;uniform vec2 uRes;uniform float uExp,uFlash,uDark,uAb;uniform vec4 uS[4];uniform vec4 uGrad;uniform float uNote,uDof;uniform sampler2D uBl;
vec3 enc(vec3 c){return mix(c*12.92,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c));}
void main(){
  vec2 p=v-.5;vec2 ab=p*dot(p,p)*uAb;vec3 c=vec3(texture(uSc,v-ab).r,texture(uSc,v).g,texture(uSc,v+ab).b);
  if(uDof>0.)c=mix(c,texture(uBl,v).rgb,smoothstep(.15,.9,texture(uSc,v).a)*uDof);
  c*=mix(1.,uGrad.w,smoothstep(uGrad.x,uGrad.y,mix(v.y,1.-v.x,uGrad.z)));   // zona tranquila para el texto
  c=mix(c,vec3(.0010,.0045,.019),uNote*.93*(uRes.x>uRes.y?1.-smoothstep(.27,.60,v.x):1.-smoothstep(.29,.47,v.y)));
  c+=texture(uB0,v).rgb*.16+texture(uB1,v).rgb*.14+texture(uB2,v).rgb*.14;
  for(int i=0;i<4;i++){vec4 s=uS[i];if(s.w<=0.)continue;vec2 d=(v-s.xy)*uRes/uRes.y/s.z;float r=length(d);
    float st=exp(-abs(d.y)*90.)*exp(-abs(d.x)*7.)+exp(-abs(d.x)*90.)*exp(-abs(d.y)*9.);vec2 e=vec2(d.x+d.y,d.x-d.y)*.707;
    st+=.35*(exp(-abs(e.y)*130.)*exp(-abs(e.x)*18.)+exp(-abs(e.x)*130.)*exp(-abs(e.y)*18.));
    c+=(vec3(.85,.94,1.)*st+vec3(.2,.5,1.)*exp(-r*r*70.)*.5+vec3(1)*exp(-r*r*2500.)*1.5)*s.w;}
  c*=uExp;c*=1.-.55*smoothstep(.28,.95,length(p*vec2(.95,1.05)*1.25));
  c*=1.+uFlash*2.2;c+=vec3(.10,.32,.75)*uFlash*.5;
  vec3 x=max(c-.72,0.);c=min(c,.72)+x/(1.+x/.28);          // hombro suave: respeta el color de la etiqueta
  c=enc(c)*uDark;c+=(h21(gl_FragCoord.xy+floor(uT*30.)*17.)-.5)*.013;o=vec4(c,1);}`);

// neblina y onda de aire (escena 3)
const pFog = prog(FS_V, `
in vec2 v;out vec4 o;uniform sampler2D uSc;uniform vec3 uCam,uF,uR,uU,uFogC,uWavC;uniform vec2 uTA,uShift;uniform float uZ,uDen,uWave;
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*ns(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.1;a*=.5;}return s;}
void main(){vec2 n=v*2.-1.-uShift;vec3 d=normalize(uF+uR*n.x*uTA.x*uTA.y+uU*n.y*uTA.x);float k=(uZ-uCam.z)/d.z;vec2 q=(uCam+d*k).xy;
 float r=length((q-vec2(-.75,.05))*vec2(1.,.92))+.10*(ns(q*3.+uT*.6)-.5);
 float cr=exp(-pow((r-uWave)*(r>uWave?26.:11.),2.))*step(.001,uWave)*smoothstep(3.0,1.0,uWave);vec2 dir=normalize(q-vec2(-.75,.05)+1e-4);
 vec3 c=texture(uSc,v-dir*cr*.020*step(uZ,0.)).rgb;
 vec2 w=vec2(fbm(q*1.3+uT*.10+uZ),fbm(q*1.3-uT*.08+7.));float f=fbm(q*1.9+w*2.1+vec2(uT*.12,-uT*.05)+uZ*3.);
 float den=smoothstep(.34,.80,f)*exp(-pow(abs(q.x+.02)/.72,3.))*smoothstep(-.12,.2,q.y)*smoothstep(2.05,1.25,q.y);
 float keep=uWave>0.?smoothstep(uWave-.42,uWave+.02,r):1.;den*=uDen*keep;
 vec3 fc=uFogC*(.55+.9*fbm(q*2.6+w));c=mix(c,fc,clamp(den,0.,.85));
 c+=uWavC*(cr*(.05+.10*fbm(q*vec2(5.)+uT))+exp(-pow((r-uWave+.10)*4.,2.))*.012*step(.001,uWave)*smoothstep(3.,1.2,uWave));
 o=vec4(c,1);}`);

// telas que orbitan el envase y arco de luz (escena 4)
const CLOTH = `
uniform vec4 uB;uniform vec3 uK;uniform float uArc;
vec3 P(vec2 g){float L=uK.x,s=g.x,w=g.y-.5;float th=uB.x+(s-.5)*L;
 float W=uK.y*mix(.55,1.,smoothstep(0.,.22,s)*smoothstep(1.,.80,s))*(1.+.12*sin(s*13.+uT));
 float amp=(1.-uArc);float r=uB.z+amp*(.060*sin(s*L*7.5+uT*1.7+uB.x*2.+w*1.4)+.026*sin(s*L*15.-uT*2.3+w*4.)+w*.16*sin(s*5.+uT*.9+uB.w*3.));
 float y=uB.w-uB.y*sin(th)+w*W+amp*(.045*sin(s*8.+uT*1.4+uB.x)+.012*sin(s*L*13.+uT*2.));
 return vec3(r*cos(th),y,r*sin(th)*.80+.06);}`;
const pCloth = prog(CLOTH + `
layout(location=0) in vec2 aP;uniform mat4 uVP;uniform float uMir;out vec2 g;out vec3 N,wp;
void main(){g=aP;vec3 p=P(aP);vec3 a=P(aP+vec2(.004,0.))-P(aP-vec2(.004,0.)),b=P(aP+vec2(0.,.02))-P(aP-vec2(0.,.02));N=normalize(cross(a,b));wp=p;p.y*=uMir;gl_Position=uVP*vec4(p,1.);}`, `
in vec2 g;in vec3 N,wp;out vec4 o;uniform vec3 uCam,uCol;uniform float uArc,uSat,uGo;
void main(){
 if(uArc>.5){float t=g.x;float e=abs(g.y-.5)*2.;float a=(pow(t,2.2))*(exp(-e*e*90.)*2.6+exp(-e*e*7.)*.30*(1.-e));a*=smoothstep(1.,.985,t)*uGo;o=vec4(uCol*a+vec3(1.,.95,.8)*pow(t,6.)*exp(-e*e*160.)*2.*uGo,0.);return;}
 vec3 V=normalize(uCam-wp),n=normalize(N);if(dot(n,V)<0.)n=-n;
 vec2 q=g*vec2(620.,150.);float fd=1.-smoothstep(.3,.9,length(fwidth(q)));float wv=1.+.13*fd*(sin(q.x*3.1416)*sin(q.y*3.1416));
 float l1=max(dot(n,normalize(vec3(.75,.55,.6)))*.8+.2,0.),l2=max(dot(n,normalize(vec3(-.8,.3,-.4)))*.6+.4,0.);
 float lum=dot(uCol,vec3(.3,.6,.1));vec3 col=mix(mix(vec3(lum),uCol,.38)*.62,uCol,uSat);
 vec3 c=col*wv*(l1*l1*1.05+l2*.22*vec3(.5,.8,1.4)+.05);
 float sh=pow(1.-max(dot(n,V),0.),2.5);c+=mix(col,vec3(.6,.8,1.),.45)*sh*.30;c+=vec3(1.)*pow(max(dot(n,normalize(normalize(vec3(.75,.55,.6))+V)),0.),22.)*.10;
 float ed=min(g.y,1.-g.y);c*=mix(.72,1.,smoothstep(.0,.035,ed));o=vec4(c,1.);}`);

// macro de tejido (escenas 5 y 6): ligamento tafetan recorrido por rayos
const pWeave = prog(FS_V, `
in vec2 v;out vec4 o;uniform vec3 uCam,uF,uR,uU,uFab,uWavC;uniform vec2 uTA,uShift;uniform float uWave,uStain,uFocus,uFl;uniform vec4 uImp;
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*ns(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.1;a*=.5;}return s;}
const float PI=3.14159265;
float H(vec2 p,out vec4 y){float i=floor(p.x),j=floor(p.y),fx=fract(p.x)-.5,fy=fract(p.y)-.5;float si=mod(i,2.)<.5?1.:-1.,sj=mod(j,2.)<.5?1.:-1.;
 float a=.17*cos(PI*(p.y-.5))*si+sqrt(max(.235-fx*fx,0.))*.95-(abs(fx)>.484?1.:0.);float b=-.17*cos(PI*(p.x-.5))*sj+sqrt(max(.235-fy*fy,0.))*.95-(abs(fy)>.484?1.:0.);
 y=a>b?vec4(fx,p.y,i,0.):vec4(fy,p.x,j+57.,1.);return max(a,b);}
float fib(vec4 y){float ph=asin(clamp(y.x/.49,-1.,1.));vec2 q=vec2(ph*7.+y.y*4.4+y.z*3.,y.y*.9+y.z*7.);return ns(q*vec2(1.6,1.))*.6+ns(q*vec2(4.3,1.7)+9.)*.4;}
float HD(vec2 p){vec4 y;float h=H(p,y);return h+fib(y)*.075;}
void main(){vec2 n=v*2.-1.-uShift;vec3 d=normalize(uF+uR*n.x*uTA.x*uTA.y+uU*n.y*uTA.x);
 float k=(.75-uCam.z)/d.z,k1=(-.35-uCam.z)/d.z;float st=(k1-k)/46.;vec4 y;vec3 p;float pk=k;
 for(int i=0;i<46;i++){p=uCam+d*k;if(p.z<H(p.xy,y))break;pk=k;k+=st;}
 for(int i=0;i<5;i++){float m=(pk+k)*.5;p=uCam+d*m;if(p.z<H(p.xy,y))k=m;else pk=m;}p=uCam+d*k;H(p.xy,y);
 float e=.022;vec3 N=normalize(vec3(HD(p.xy-vec2(e,0))-HD(p.xy+vec2(e,0)),HD(p.xy-vec2(0,e))-HD(p.xy+vec2(0,e)),2.*e));
 float f=fib(y);float ao=smoothstep(-.32,.52,p.z);vec3 L=normalize(vec3(.55,.35,.62));float df=max(dot(N,L),0.);
 float b=length((p.xy-vec2(.2,.6))*vec2(.80,1.))/3.0;float nn=fbm(p.xy*.55+4.)*.75+fbm(p.xy*1.7)*.35;float bl=1.-b*b*.9-(nn-.5)*.75;
 float sm=smoothstep(uStain,uStain+.16,bl)*step(uStain,1.2);float edge=smoothstep(uStain,uStain+.05,bl)*(1.-smoothstep(uStain+.05,uStain+.2,bl));
 vec3 alb=uFab*(.72+.5*f);alb=mix(alb,alb*vec3(.30,.115,.035)*1.25,sm*.93);alb*=1.-edge*.35*step(uStain,1.2);
 vec3 c=alb*(df*1.15*vec3(1.,.98,.95)+vec3(.05,.13,.30)*(.6+.4*N.z)+vec3(.10,.30,.62)*pow(max(dot(N,normalize(vec3(-.8,.5,.15))),0.),2.)*.8)*ao;
 c+=vec3(.6,.8,1.)*pow(max(dot(N,normalize(L-d)),0.),18.)*.10*ao;
 float r=length(p.xy-vec2(-5.,-4.5));if(uWave>0.){float w=r-uWave+.25*sin(p.x*1.3)*.5;c+=uWavC*(exp(-w*w*6.)*.62+exp(-abs(w)*1.2)*.13+step(w,0.)*exp(w*.35)*.10)*(.35+.65*ao);c*=1.+.18*step(w,0.);}
 if(uImp.w>0.){float q=length(p.xy-uImp.xy);c+=vec3(.45,.82,1.)*(exp(-q*q*1.3)*.55+exp(-pow((q-uImp.z)*2.2,2.))*.40)*uImp.w*(.3+.7*ao);}
 float dist=length(p-uCam);c*=mix(1.,.35,smoothstep(uFocus*1.0,uFocus*2.2,dist));c=mix(c,vec3(.0012,.006,.0273)*2.,smoothstep(uFocus*1.3,uFocus*2.8,dist));
 o=vec4(c,clamp(abs(dist-uFocus)/uFocus*2.1-.12,0.,1.));}`);
// microorganismos y fragmentos: capsulas con volumen
const pBact = prog(`
layout(location=0) in vec4 aA;layout(location=1) in vec4 aV;uniform mat4 uVP;uniform vec3 uR,uU,uCam;uniform float uFocus;out vec2 q;out float el,sd,bl;
void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;q=c*1.7;el=aV.y;sd=aV.z;bl=clamp(abs(distance(aA.xyz,uCam)-uFocus)/uFocus*2.1-.12,0.,1.);float a=aV.x;vec2 e=vec2(c.x*cos(a)-c.y*sin(a),c.x*sin(a)+c.y*cos(a))*aA.w*1.7;gl_Position=uVP*vec4(aA.xyz+uR*e.x+uU*e.y,1.);if(aA.w<=0.)gl_Position=vec4(9,9,9,1);}`, `
in vec2 q;in float el,sd,bl;out vec4 o;uniform vec3 uC1,uC2;uniform float uRough;
void main(){vec2 p=q;p.x-=clamp(p.x,-el,el);float an=atan(p.y,p.x);float rr=.62+uRough*(.05*sin(an*9.+sd*30.)+.10*(ns(q*4.+sd*40.)-.5));float r=length(p)/rr;float s=mix(.05,.5,bl);if(r>1.+s)discard;
 float a=1.-smoothstep(1.-s,1.+s*.5,r);r=min(r,1.);vec3 n=vec3(p/rr,sqrt(max(1.-r*r,0.)));n.xy+=(vec2(ns(q*6.+sd*9.),ns(q*6.+sd*19.))-.5)*.5*uRough;n=normalize(n);
 vec3 L=normalize(vec3(.5,.55,.62));vec3 b=mix(uC1,uC2,fract(sd*7.3));vec3 c=b*(max(dot(n,L),0.)*.95+.10)+b*pow(1.-n.z,2.)*.9+vec3(1.)*pow(max(dot(n,normalize(L+vec3(0,0,1))),0.),40.)*.35;o=vec4(c,1.)*a*mix(1.,.75,bl);}`);
// haces de luz (escena 6)
const pBeam = prog(FS_V, `
in vec2 v;out vec4 o;uniform vec2 uRes,uA,uE;uniform vec3 uCol;uniform float uI,uHead;
void main(){vec2 as=vec2(uRes.x/uRes.y,1.);vec2 p=v*as,a=uA*as,b=mix(uA,uE,uHead)*as;vec2 d=b-a;float L=length(d);d/=max(L,1e-4);float t=dot(p-a,d);float s=abs(dot(p-a,vec2(-d.y,d.x)));
 float in_=smoothstep(-.02,.02,t)*(1.-smoothstep(L-.004,L+.012,t));float w=mix(.030,.012,clamp(t/L,0.,1.));float n=.75+.5*ns(vec2(t*14.-uT*9.,s*60.));
 float g=(exp(-pow(s/w*2.2,2.))*1.7+exp(-s/w*1.1)*.42*n)*in_;float h=length(p-b);g+=exp(-h*h*1400.)*1.0+exp(-h*18.)*.16;o=vec4((uCol*g+vec3(1.)*exp(-pow(s/w*5.,2.))*in_*.9)*uI,0.);}`);

// transiciones: 1 burbuja, 2 onda, 3 tela, 4 agua, 5 inmersion en el icono. uA = sale, uB = entra
const pPaso = prog(FS_V, `
in vec2 v;out vec4 o;uniform sampler2D uA,uB;uniform float uK,uModo,uAsp;uniform vec3 uCol;uniform vec2 uC;
vec3 A(vec2 p){return texture(uA,p).rgb;}vec3 B(vec2 p){return texture(uB,p).rgb;}
void main(){vec2 as=vec2(uAsp,1.);float an=uAsp>1.?1.25:1.;vec2 p=(v-uC)*as;vec3 c;
 if(uModo<1.5){float d=1e3;vec2 n=vec2(0.);for(int i=0;i<7;i++){float f=float(i);vec2 q=i==0?vec2(0.):vec2(cos(f*2.4),sin(f*2.4))*(.20+.05*f);float r=i==0?uK*uK*1.5:max(0.,uK*1.3-.12*f)*(.16+.05*sin(f*5.));float e=length(p-q)-r;if(r>0.&&e<d){d=e;n=normalize(p-q+1e-5);}}
  float rim=exp(-pow(d*38.,2.));float in_=smoothstep(.002,-.002,d);float lens=exp(-max(-d,0.)*16.);c=mix(A(v-n*rim*.02),B(v-n*lens*.07),in_);
  c+=in_*lens*vec3(.05,.13,.28)+rim*vec3(.35,.55,.85)*(.35+.65*pow(max(dot(n,normalize(vec2(-.5,.8))),0.),3.));}
 else if(uModo<2.5){float r=length(p)+.03*sin(atan(p.y,p.x)*7.+uT*3.);float d=r-uK*2.25*an;float g=exp(-pow(d*7.,2.));vec2 n=normalize(p+1e-5);
  c=mix(A(v-n*g*.045),B(v+n*g*.045),smoothstep(.05,-.05,d));c+=uCol*(g*.30+exp(-pow(d*30.,2.))*.35);}
 else if(uModo<3.5){float s=dot(v,normalize(vec2(1.,.42)));float w=.035*sin(v.y*7.+uT*5.)+.02*sin(v.y*15.-uT*4.);float x=s+w,h=mix(-.25,2.75,uK);float a=h-x,L=1.30;
  c=a<0.?A(v)*(1.-.55*exp(a*14.)):B(v)*(1.-.55*exp(-(a-L)*14.)*step(L,a));
  if(a>0.&&a<L){float f=a*(uAsp>1.?34.:25.)+1.1*sin(v.y*3.+uT*3.)+.7*sin(v.y*7.+a*5.);f+=.75*sin(f);float dx=cos(f)*.95+.40*cos(f*2.7+v.y*5.)+.22*cos(f*6.1-v.y*13.);vec3 n=normalize(vec3(-dx,.25*sin(v.y*9.+a*5.),1.15));vec3 l=normalize(vec3(.6,.5,.7));
   float hue=smoothstep(.0,L,a+.08*sin(v.y*5.));vec3 k=mix(uCol,vec3(.80,.05,.30),smoothstep(.2,.55,hue));k=mix(k,vec3(.30,.10,.68),smoothstep(.62,.95,hue));
   vec2 t=v*vec2(1080.,1920.)/5.;float tr=.97+.03*sin(t.x*3.14)*sin(t.y*3.14);c=k*tr*(.16+.95*max(dot(n,l),0.))+vec3(1.,.95,.95)*pow(max(dot(n,normalize(l+vec3(0,0,1))),0.),26.)*.16;c*=mix(.6,1.,smoothstep(0.,.03,min(a,L-a)));}}
 else if(uModo<4.5){float h=mix(-.15,1.25,uK);float w=.045*sin(v.x*6.+uT*7.)+.025*sin(v.x*14.-uT*9.)+.05*(ns(vec2(v.x*9.,uT*3.))-.5)+.10*pow(ns(vec2(v.x*22.,uT*2.)),3.);float d=h+w-v.y;
  float dp=exp(-max(d,0.)*5.);vec2 rf=vec2(ns(vec2(v.x*12.,v.y*9.-uT*6.))-.5,ns(vec2(v.x*10.+7.,v.y*12.-uT*7.))-.5)*dp*.10;
  c=mix(A(v),B(v+rf)+vec3(.02,.10,.24)*dp,smoothstep(-.002,.003,d));float e=exp(-pow(d*60.,2.));c+=vec3(.55,.75,1.)*e*.55+vec3(.5,.75,1.)*dp*step(0.,d)*pow(ns(vec2(v.x*30.,v.y*22.-uT*14.)),6.)*.9;}
 else{vec2 q=v-uC;vec3 a=vec3(0.),b=vec3(0.);float j=h21(v*917.);for(int i=0;i<9;i++){float f=(float(i)+j)/9.;a+=A(uC+q*(1.-.30*uK*f));b+=B(uC+q*(1.+.22*(1.-uK)*(f-1.)));}
  float m=smoothstep(.25,.75,uK+.25*(.5-length(q*as)));c=mix(a,b,m)/9.;c+=uCol*exp(-length(q*as)*4.)*4.*uK*(1.-uK)*.22;}
 o=vec4(c,1.);}`);

// ---------- geometria ----------
const GX = 150, GY = 250; let nIdx;
const bottleVAO = gl.createVertexArray(); gl.bindVertexArray(bottleVAO); {
  const p = [], ix = []; for (let j = 0; j <= GY; j++) for (let i = 0; i <= GX; i++) p.push(i / GX, j / GY);
  for (let j = 0; j < GY; j++) for (let i = 0; i < GX; i++) { const a = j * (GX + 1) + i, b = a + GX + 1; ix.push(a, b, a + 1, a + 1, b, b + 1); }
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(p), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(ix), gl.STATIC_DRAW); nIdx = ix.length;
}
function cloud(max) {
  const data = new Float32Array(max * 8), vao = gl.createVertexArray(), buf = gl.createBuffer(); gl.bindVertexArray(vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, data.byteLength, gl.DYNAMIC_DRAW);
  for (const i of [0, 1]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, i * 16); gl.vertexAttribDivisor(i, 1); }
  let n = 0; return {
    reset() { n = 0; }, add(x, y, z, r, vx, vy, vz, w) { if (n < max) data.set([x, y, z, r, vx, vy, vz, w], 8 * n++); },
    upload() { gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, data, 0, n * 8); },
    draw() { if (!n) return; gl.bindVertexArray(vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); }
  };
}
const bact = cloud(400), splash = cloud(26000), drops = cloud(900), mist = cloud(1200);

// ---------- agua: corona del impacto (balistica cerrada + dedos de ruido) ----------
const n1 = (() => { const r = rng(5), t = Array.from({ length: 256 }, r); return x => { const i = Math.floor(x), f = x - i, k = f * f * (3 - 2 * f); return mix(t[i & 255], t[i + 1 & 255], k); }; })();
const SP = (() => {
  const r = rng(42), L = [];
  for (let i = 0; i < 19000; i++) {
    const th = r() * Math.PI * 2, s = Math.sqrt(r());
    const side = Math.abs(Math.cos(th)), front = Math.sin(th);                       // front>0: hacia camara
    const A = th / (Math.PI * 2);
    const fing = Math.pow(n1(A * 34 + 2), 1.6), env = n1(A * 7 + 40);
    let hgt = (.55 + 1.9 * fing + 1.0 * env) * (.62 + .75 * Math.pow(side, 1.5));
    if (front > 0) hgt *= mix(1, .42, Math.pow(front, .8)); else hgt *= mix(1, 1.12, -front);
    const lean = .40 + .42 * n1(A * 11 + 80);
    L.push({ th, s, hgt, lean, j: [(r() - .5), (r() - .5), (r() - .5)], sz: .55 + r() * .9, drop: r() < .10 ? r() : 0, k: r() });
  }
  return L;
})();
function buildSplash(tau) {
  splash.reset(); if (tau <= 0) return; const g = 4.6;
  for (const p of SP) {
    let s = p.s, sz = p.sz, wt = .30;
    if (p.drop) { s = 1 + p.drop * .42; sz *= .75; wt = 1.1; } else if (s > .8) sz *= mix(1, .7, (s - .8) / .2);
    const vy = p.hgt * s * 1.25, vr = p.lean * (.35 + .75 * s);
    const c = Math.cos(p.th), sn = Math.sin(p.th);
    const wob = tau * .13; const R = vr * tau;
    const curl = Math.sin(p.th * 9 + s * 5) * .05 * tau;
    const x = -.01 + c * (.44 + R) + p.j[0] * wob * .4 + curl, z = .06 + sn * (.27 + R * .8) + p.j[2] * wob * .4, y = vy * tau - .5 * g * tau * tau * (.55 + .45 * s) + p.j[1] * wob * .8;
    if (y < -.03) continue;
    const thin = 1 - .45 * clamp(tau / .8);
    splash.add(x, y, z, (.050 * sz * thin * (p.drop ? .5 : 1)), c * vr, vy - g * tau, sn * vr, wt * (p.drop ? 1 : mix(1.25, .9, s)));
  }
  splash.upload();
}
const DR = (() => { const r = rng(9); return Array.from({ length: 150 }, () => ({ x: r(), y: r(), z: r(), s: .0035 + .013 * r() ** 3, v: r(), p: r() * 6.28, b: r() })); })();
const BU = (() => { const r = rng(77); return Array.from({ length: 260 }, () => ({ a: r() * 6.28, e: r(), v: .4 + r(), s: .004 + .013 * r() ** 2.5, z: r() })); })();
const MI = (() => { const r = rng(21); return Array.from({ length: 420 }, () => [r(), r(), r(), r(), r()]); })();

// ---------- guion (segundos medidos en assets/locucion-30s.mp3) ----------
// V: inicio de cada escena. D: inicio del desarrollo (la frase que sigue al nombre del beneficio).
export const VOZ = { v: [0, 3.01, 5.14, 10.90, 16.31, 20.63, 25.86], d: [0, 0, 6.35, 12.28, 17.89, 22.38, 26.96], fin: 28.42 };
const BEN = [
  { n: 2, c: [395, 1204], a: 'Control de', b: 'Olores*', col: '#ff3f9e', rgb: [1.3, .10, .52], nota: '*Fragancia con tecnología que neutraliza el olor a ropa húmeda y sudor.' },
  { n: 3, c: [400, 1300], a: 'Protección', b: 'Color**', col: '#ffb02e', rgb: [1.3, .55, .05], nota: '**Contiene polímero que inhibe transferencia de color de las prendas en el proceso de lavado.' },
  { n: 4, c: [440, 1402], a: 'Poder', b: 'Antibacterial***', col: '#35e0c4', rgb: [.06, 1.05, .74], nota: '***Consulte en la etiqueta los microorganismos evaluados, la dosis y el modo de uso.' },
  { n: 5, c: [510, 1497], a: 'Poder enzimático', b: 'Triple acción', col: '#7fd0ff', rgb: [.25, .75, 1.5], nota: '' }];
const GOLPES = [22.62, 23.16, 24.10];              // "frentes" · "acción" · "manchas"
const hitTau = u => u <= 0 ? 0 : u < .40 ? .40 * Math.pow(u / .40, .85) : .40 + (u - .40) * .045;
const cam = (p, dist, fov, sy, o = {}) => ({ pos: [p[0] + (o.dx || 0), p[1] + (o.dy || 0), .15 + dist], tgt: [p[0], p[1], .15], fov, roll: o.roll || 0, shift: VERT ? [0, 1 - 2 * sy / H] : [o.sx || 0, o.sy || 0] });
const mezCam = (a, b, k) => ({ pos: V(a.pos, b.pos, k), tgt: V(a.tgt, b.tgt, k), fov: mix(a.fov, b.fov, k), roll: mix(a.roll, b.roll, k), shift: V(a.shift, b.shift, k) });
const campana = (t, c, w) => Math.exp(-(((t - c) / w) ** 2));

function script(t, ts = t) {
  const S = { tela: false, yaw: 0, amb: 1, turn: 0, spec: 1, glint: -9, sweep: 1, spot: [0, 1, .17, 0], ic: [0, 0, 0, 0], rimL: [.10, .28, .75], rimR: [.18, .55, 1.25], glow: 1, tint: [0, 0, 0], tau: 0, hit: 0, flash: 0, dark: 1, exp: 1, focus: 3, ap: .04, nota: 0, stars: [], fog: 0, wave: 0, lum: 0, telas: 0, sat: 0, arco: 0 };
  const { v, d } = VOZ; let n = 0; while (n < 6 && ts >= v[n + 1]) n++; S.n = n; const u = Math.max(0, t - v[n]), us = ts - v[n], L = (n < 6 ? v[n + 1] : DUR) - v[n], k = u / L;
  if (n === 0) {
    const e = inOut(k) * .55 + k * .45, z = mix(1.75, 2.75, outCubic(k));
    S.cam = { pos: [mix(.46, -.20, e), mix(1.78, 1.50, e), z], tgt: [-.03, mix(1.70, 1.42, e), .08], fov: 25, roll: mix(.10, -.01, e), shift: [0, 0] };
    S.yaw = mix(.17, -.08, e); S.amb = mix(.004, .75, sm(.7, 2.4, t)); S.turn = mix(1.75, -.55, inOut(clamp(t / 2.5))); S.spec = 1.6 * sm(.05, .6, t);
    S.rimR = S.rimR.map(q => q * sm(.1, .9, t)); S.rimL = S.rimL.map(q => q * sm(.6, 1.3, t)); S.glow = mix(.02, .7, sm(.5, 2.6, t)); S.dark = sm(0, .35, t);
    S.glint = mix(-.45, 1.4, sm(1.5, 2.8, t)); S.focus = z - .15; S.ap = .07; S.stars = [[px(585, 195), .34, campana(t, 2.05, .26)]];
  } else if (n === 1) {
    const e = outCubic(u / 1.6), p = px(462, 1140); S.cam = cam(p, mix(2.5, 3.15, e), 22, mix(700, 930, e), { dx: mix(-.35, .12, e), dy: .10, roll: mix(-.04, 0, e) });
    { const m = sm(-.05, .78, u); if (m < 1) S.cam = mezCam({ pos: [-.20, 1.50, 2.75], tgt: [-.03, 1.42, .08], fov: 25, roll: -.01, shift: [0, 0] }, S.cam, m); S.glow = mix(.7, 1, m); S.spec = mix(1.6, 1, m); }
    S.yaw = mix(-.08, .06, inOut(u / 1.2)); S.amb = mix(.75, .30, sm(0, .5, u)); S.turn = mix(-.6, .3, k); S.glint = mix(-.4, .9, sm(.1, 1.5, u)); S.focus = 2.95; S.ap = .05; S.sweep = .5;
    S.ic = [0, 1, 2, 3].map(i => { const q = u - .50 - i * .30; return q < 0 ? 0 : 1 * outCubic(q / .22) + .55 * Math.exp(-q * 6); }); S.stars = BEN.map((b, i) => [px(b.c[0] - (i === 3 ? 85 : i === 2 ? 87 : 78), b.c[1], .17), .13, .8 * campana(u, .58 + i * .30, .10)]);
  } else if (n < 6) {
    const B = BEN[n - 2], dv = d[n] - v[n], p = px(...B.c), i = n - 2; S.nota = sm(0, .35, u) * (1 - sm(L - .30, L - .05, u));
    const macro = cam(p, 2.02 + .05 * Math.sin(u), 19.5, 800, { dx: mix(-.16, .10, clamp(u / dv)), dy: .06, sx: .30 }), full = cam([.02, .92, .15], VERT ? (n === 2 ? 6.15 : 6.35) : 4.75, 26, 705, { sx: n === 3 ? .45 : .36, sy: -.02, dx: mix(-.45, .35, clamp((u - dv) / (L - dv))), dy: .22 });
    S.rimL = B.rgb.map(q => q * .16); S.tint = B.rgb.map(q => q * .035); S.spot = [p[0] + .02, p[1], .17, 1]; S.ic = [0, 0, 0, 0]; S.glint = mix(-.35, .8, sm(.3, 1.1, u)); S.sweep = .25;
    if (n <= 3) {
      const m = inOut((u - dv + .15) / .95), w = u - dv; S.cam = mezCam(macro, full, m); S.focus = mix(1.9, 6.0, m); S.ap = mix(.06, .045, m); S.amb = mix(.13, .86, m); S.spec = mix(.6, 1, m); S.glow = mix(.55, 1.0, m); S.yaw = mix(-.05, .05, k); S.turn = mix(-.3, .5, k); S.spot[3] = 1 - m; S.ic[i] = m * .30; S.sweep = mix(.25, .8, m);
      if (n === 2) { S.fog = .95 * sm(-.35, .7, w); S.wave = w < 1.05 ? 0 : .12 + 3.1 * (1 - Math.pow(1 - clamp((w - 1.05) / 2.2), 2)); S.lum = sm(1.4, 2.4, w); S.amb *= 1 - .22 * S.fog * (1 - sm(1.2, 2.4, w)); S.glow *= 1 - .3 * (1 - sm(1.0, 2.2, w)) * sm(0, .5, w); }
      else { S.telas = sm(-.45, .55, w); S.sat = sm(1.0, 2.2, w); S.arco = sm(.75, 1.05, w) * (1 - sm(L - dv - .5, L - dv, w)); }
    } else if (us < dv - .12) { S.cam = macro; S.focus = 1.9; S.ap = .06; S.amb = .13; S.spec = .6; S.glow = .55; const z = clamp((u - dv + .62) / .5, 0, 1.15); if (z > 0) S.cam.pos[2] -= .75 * z ** 3; }
    else {
      const w = Math.max(0, u - dv + .12), Lw = L - dv + .12; S.tela = n; const q = outCubic(w / 1.6) * .7 + .3 * w / Lw;
      if (n === 4) { S.cam = { pos: [mix(-1.4, .9, q), mix(-5.2, -7.0, q), mix(4.4, 7.4, q)], tgt: [0, .2, 0], fov: 31, roll: mix(.12, -.02, q), shift: VERT ? [0, .22] : [.30, .04] }; S.ola = w < .55 ? 0 : 1.2 + 10.5 * sm(.55, 2.35, w); }
      else { S.cam = { pos: [mix(1.2, -.8, q), mix(-9.5, -11, q), mix(12.5, 14.5, q)], tgt: [.2, .4, 0], fov: 31, roll: mix(-.08, .02, q), shift: VERT ? [0, .22] : [.30, .04] }; S.golpes = GOLPES.map(g => t - g); }
      S.focus = Math.hypot(...sub(S.cam.tgt, S.cam.pos)) - .4; S.glow = .6;
    }
  } else {
    const e = outExpo(u / 1.5), dr = k, sh = Math.exp(-u * 7) * .014;
    S.cam = { pos: [mix(.7, -.14, e) + mix(.10, -.12, dr) + sh * Math.sin(u * 71), mix(.45, .80, e) + sh * Math.cos(u * 63), mix(5.2, VERT ? 8.6 : 6.15, e) - dr * .35], tgt: [0, .90, 0], fov: 26, roll: mix(-.05, 0, e), shift: VERT ? [0, mix(.10, -.012, e)] : [mix(.2, .42, e), mix(.06, -.04, e)] };
    S.yaw = mix(.18, -.03, e) - .05 * dr; S.turn = mix(1.1, -.15, outCubic(u / 2.4)) - .1 * dr; S.spec = 1.1; S.amb = mix(.7, 1.12, sm(0, .5, u)); S.glow = mix(.7, 1.35, sm(0, .7, u)); S.tint = [.03, .012, .05];
    S.tau = hitTau(u); S.hit = Math.min(u, .3) + Math.max(0, u - .3) * .42; S.flash = .45 * Math.exp(-u * 20); S.glint = mix(-.7, 1.6, sm(1.35, 2.5, u)); S.ap = .05; S.focus = VERT ? 8.1 : 5.7;
    S.stars = [[px(590, 200), .26, .9 * campana(u, 1.15, .22)], [px(566, 984), .16, .8 * campana(u, 2.05, .2)]];
  }
  return S;
}

// ---------- rotulos ----------
let logo, premium;
const F = (w, s) => `${w} ${s}px M`, X = 65, CUADRO = 1 / 30;
function line(txt, x, y, size, weight, color, k, { align = 'left', track = 0, alpha = 1 } = {}) {
  if (k <= 0 || alpha <= 0) return; ctx.save(); ctx.font = F(weight, size); ctx.letterSpacing = track * size + 'px'; ctx.textAlign = align;
  ctx.beginPath(); ctx.rect(0, y - size * 1.0, W, size * 1.32); ctx.clip(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.shadowColor = 'rgba(0,8,30,.55)'; ctx.shadowBlur = size * .25;
  ctx.fillText(txt, x + (align === 'center' ? track * size / 2 : 0), y + (1 - k) * size * 1.35); ctx.restore();
}
const lc = new OffscreenCanvas(1, 1);
function sheenLogo(p) {
  lc.width = logo.width; lc.height = logo.height; const c = lc.getContext('2d'); c.drawImage(logo, 0, 0);
  c.globalCompositeOperation = 'source-atop'; const x = mix(-500, logo.width + 500, p), g = c.createLinearGradient(x - 170, 0, x + 170, 110);
  g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, logo.width, logo.height); return lc;
}
function drawLogo(x, y, w, k, sheen) {
  if (k <= 0) return; const h = w * logo.height / logo.width, s = mix(1.18, 1, k); ctx.save(); ctx.globalAlpha = clamp(k * 2.2); ctx.translate(x, y); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(0,10,40,.6)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 12; ctx.drawImage(sheenLogo(sheen), -w / 2, -h / 2, w, h); ctx.restore();
}
function word(x, y, w, k) {
  if (k <= 0) return; const h = w * premium.height / premium.width; ctx.save(); ctx.beginPath(); ctx.rect(0, y - h * 1.1, W, h * 1.3); ctx.clip();
  ctx.shadowColor = 'rgba(0,8,30,.5)'; ctx.shadowBlur = 18; ctx.drawImage(premium, x - w / 2, y - h + (1 - k) * h * 1.3, w, h); ctx.restore();
}
function nota(txt, x, y, max, size, alpha) {
  if (!txt || alpha <= 0) return; ctx.save(); ctx.font = F(500, size); ctx.globalAlpha = alpha; ctx.fillStyle = '#eaf0fa'; ctx.shadowColor = 'rgba(0,4,16,.95)'; ctx.shadowBlur = 6;
  const L = ['']; for (const w of txt.split(' ')) { const t = L.at(-1) ? L.at(-1) + ' ' + w : w; if (ctx.measureText(t).width > max) L.push(w); else L[L.length - 1] = t; }
  L.forEach((l, i) => ctx.fillText(l, x, y + i * size * 1.3)); ctx.restore();
}
function titles(t) {
  const { v } = VOZ, G = VERT ? { x: X, a: [1338, 48], b: [1424, 80], l: 1452, n: 1512, w: W - 2 * X } : { x: 120, a: [474, 54], b: [572, 92], l: 606, n: 672, w: 570 };
  for (const B of BEN) {
    const u = t - v[B.n], L = v[B.n + 1] - v[B.n]; if (u < 0 || u >= L) continue;
    const k = q => outCubic((u - q * CUADRO) / (12 * CUADRO)), al = 1 - sm(L - 9 * CUADRO, L - CUADRO, u);           // entra en 12 cuadros, sale en 8
    line(B.a, G.x, ...G.a, 300, '#fff', k(1), { alpha: al }); line(B.b, G.x - 3, ...G.b, 800, '#fff', k(4), { track: -.02, alpha: al });
    ctx.save(); ctx.globalAlpha = al; ctx.fillStyle = B.col; ctx.fillRect(G.x, G.l, 190 * inOut((u - 8 * CUADRO) / (16 * CUADRO)), 6); ctx.restore();
    nota(B.nota, G.x, G.n, G.w, 30, Math.min(al, sm(.4, .75, u)));
  }
  const u = t - v[6]; if (u >= 0) {
    const k = (at, n = 12) => outCubic((t - at) / (n * CUADRO)), hx = VERT ? W / 2 : 560, E = VERT ? [347, 366, 500, 312, 1492, 1482, 48, 1568, 80] : [335, 500, 545, 426, 725, 716, 54, 806, 78]; drawLogo(hx, E[0], E[1], outExpo((u - .16) / .6), clamp((u - 1.5) / 1));
    word(hx, E[2], E[3], k(26.32));
    const q = k(26.5, 18); if (q > 0) { ctx.save(); ctx.translate(hx, E[4]); ctx.scale(1, .165); const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 560); g.addColorStop(0, `rgba(2,10,30,${.80 * q})`); g.addColorStop(.5, `rgba(2,10,30,${.62 * q})`); g.addColorStop(1, 'rgba(2,10,30,0)'); ctx.fillStyle = g; ctx.fillRect(-560, -560, 1120, 1120); ctx.restore(); } line('Detergente líquido 3000 ml', hx, E[5], E[6], 300, '#fff', k(26.62), { align: 'center' }); line('Tu estilo, en otro nivel', hx, E[7], E[8], 800, '#fff', k(26.96, 14), { align: 'center', track: -.025 });
  }
}

// ---------- fotograma ----------
let T = {}, R0, R1, Rm, Fd, Fe, B = [];
const TELAS = [ // fase, inclinacion, radio, altura · largo, ancho, velocidad · color
  { b: [0.4, .84, .86, .80], k: [2.5, .22], v: .62, c: [.78, .012, .17] }, { b: [2.6, .84, .98, .78], k: [2.2, .21], v: .62, c: [.95, .36, .012] },
  { b: [4.6, .86, .92, .80], k: [2.3, .22], v: .62, c: [.012, .42, .40] }, { b: [1.5, .86, 1.10, .84], k: [2.0, .21], v: -.50, c: [.24, .05, .62] }];
const BC = (() => { const r = rng(31), L = []; for (let i = 0; i < 130; i++) L.push({ x: r() * 9 - 4.5, y: r() * 13 - 5.5, a: r() * 6.28, s: .10 + .11 * r(), h: r(), e: r(), p: r() * 6.28 }); return L; })();
const FR = (() => { const r = rng(57); return Array.from({ length: 170 }, (_, i) => ({ g: i % 3, a: r() * 6.28, v: .6 + 2.6 * r(), z: 1.2 + 3.2 * r(), s: .035 + .10 * r() ** 2, h: r(), q: r() * 6.28 })); })();
const IMP = [[-1.1, 1.7], [1.5, .9], [.1, -.7]];
function pinta(t, ts) {
  const S = script(t, ts), C = camera(S.cam), base = { uT: t, uVP: C.vp, uCam: C.pos, uF: C.f, uR: C.r, uU: C.u, uTurn: S.turn, uRes: [W, H], uTA: [C.T, C.a], uShift: C.shift };
  const cy = Math.cos(S.yaw), sy = Math.sin(S.yaw), M = new Float32Array([cy, 0, -sy, 0, 0, 1, 0, 0, sy, 0, cy, 0, 0, 0, 0, 1]), hero = S.n === 6;
  let A = R0, Z = R1; const swap = () => [A, Z] = [Z, A], copy = () => { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, A.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, Z.f); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST); };
  drops.reset(); mist.reset(); bact.reset(); const add = (p, r, w = 1) => drops.add(...p, r, 0, 0, 0, w), wrap = x => x - Math.floor(x);
  const at = (nx, ny, z) => [0, 1, 2].map(i => C.pos[i] + C.f[i] * z + C.r[i] * (nx - C.shift[0]) * z * C.T * C.a + C.u[i] * (ny - C.shift[1]) * z * C.T), dist = Math.hypot(...sub(S.cam.tgt, S.cam.pos));
  if (S.tela) {
    const stain = S.tela === 5, g = S.golpes || [], up = stain ? [.02, .34, .60, 2][g.filter(x => x > 0).length] : 9, prev = [.02, .02, .34, .60][g.filter(x => x > 0).length], ult = Math.max(0, g.filter(x => x > 0).at(-1) ?? 0), nG = g.filter(x => x > 0).length;
    const st = stain ? mix(prev, Math.min(up, 1.21), outCubic(ult / .5)) : 9;
    bind(R0, [0, 0, 0, 1]); pWeave({ ...base, uFab: stain ? [.62, .68, .76] : [.10, .27, .50], uWavC: BEN[2].rgb, uWave: S.ola || 0, uStain: st, uFocus: S.focus, uImp: nG ? [...IMP[nG - 1], .3 + 5.5 * ult, Math.exp(-ult * 4.2) * 1.5] : [0, 0, 0, 0] }); full();
    if (!stain) for (const b of BC) {
      const r = Math.hypot(b.x + 5, b.y + 4.5), pas = S.ola ? (S.ola - r) : -1, vive = b.h > .74, enc = pas > 0 && !vive ? 1 - outCubic(pas / 1.6) : 1;
      bact.add(b.x + .05 * Math.sin(t * 1.3 + b.p), b.y + .05 * Math.cos(t * 1.1 + b.p), .62 + b.s, b.s * enc * (pas > 0 && vive ? .88 : 1), b.a + .15 * Math.sin(t + b.p), .15 + .55 * b.e, b.h, 0);
      if (pas > 0 && !vive && pas < 4) for (let j = 0; j < 5; j++) { const q = b.p + j * 1.7; mist.add(b.x + Math.cos(q) * (.15 + pas * .22), b.y + Math.sin(q) * (.15 + pas * .22), .9 + pas * (.25 + .12 * j), .035 + .02 * b.e, 0, 0, 0, 1.6 * Math.exp(-pas * .9)); }
    } else for (const f of FR) { const x = g[f.g]; if (!(x > 0)) continue; const o = IMP[f.g], e = 1 - Math.exp(-x * 2.6); bact.add(o[0] + Math.cos(f.a) * f.v * e, o[1] + Math.sin(f.a) * f.v * e, .7 + f.z * e, f.s * Math.max(0, 1 - x / (.7 + .9 * f.h)), f.q + x * 3, .1, f.h, 0); }
    bact.upload(); mist.upload(); gl.enable(gl.BLEND); gl.colorMask(true, true, true, false); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    pBact({ ...base, uFocus: S.focus, uC1: stain ? [.16, .055, .015] : [.10, .20, .07], uC2: stain ? [.30, .12, .03] : [.30, .10, .24], uRough: 1 }); bact.draw(); gl.blendFunc(gl.ONE, gl.ONE); pMist(base); mist.draw();
    if (stain) g.forEach((x, i) => { if (x < -.16 || x > .75) return; const q = project(C, [...IMP[i], .3]), o = [[-.15, 1.08], [1.12, 1.02], [.42, 1.12]][i]; pBeam({ ...base, uA: o, uE: [q[0] * .5 + .5, q[1] * .5 + .5], uCol: [[.10, .55, 1.3], [.10, .95, 1.1], [.38, .52, 1.4]][i], uHead: clamp((x + .16) / .16), uI: x < .25 ? 1 : Math.exp(-(x - .25) * 7) }); full(); });
    gl.colorMask(true, true, true, true); gl.disable(gl.BLEND);
  } else {
    const bottle = mir => { gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      pBottle({ ...base, uM: M, uMir: mir, uCol: T.col, uNrm: T.nrm, uMsk: T.msk, uLab: T.lab, uLabM: T.labm, uRimL: S.rimL, uRimR: S.rimR, uAmb: S.amb, uSpec: S.spec, uGlint: S.glint, uSweep: S.sweep, uSpot: S.spot, uIc: S.ic });
      gl.bindVertexArray(bottleVAO); gl.drawElements(gl.TRIANGLES, nIdx, gl.UNSIGNED_INT, 0); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); };
    const telas = mir => { if (S.telas <= 0) return; gl.enable(gl.DEPTH_TEST); gl.bindVertexArray(bottleVAO); for (const q of TELAS) { const ph = q.b[0] + t * q.v * 1.5; pCloth({ ...base, uMir: mir, uB: [ph, q.b[1], mix(2.6, q.b[2] * (VERT ? 1 : .88), S.telas), q.b[3]], uK: [q.k[0], q.k[1], 0], uArc: 0, uCol: q.c, uSat: S.sat }); gl.drawElements(gl.TRIANGLES, nIdx, gl.UNSIGNED_INT, 0); } gl.disable(gl.DEPTH_TEST); };
    buildSplash(S.tau);
    for (let i = 0; i < 90; i++) { const p = DR[i], capa = i % 3, d = dist * [mix(.32, .55, p.b), mix(.70, .92, p.b), mix(1.15, 1.7, p.b)][capa]; let nx = p.x * 2.4 - 1.2; const ny = wrap(p.y + t * (.035 + .05 * p.v) - S.cam.tgt[1] / (d * C.T * 2.4)) * 2.4 - 1.2; nx += .04 * Math.sin(t * .8 + p.p);
      const ex = nx - C.shift[0], lib = VERT ? .6 : .34; if (capa < 2 && Math.abs(ex) < lib) nx = C.shift[0] + Math.sign(ex || 1) * (lib + Math.abs(ex) * .7); if (capa === 0 && S.n > 1 && (VERT ? ny < -.25 : nx < .1)) continue; if (S.telas && capa < 2) continue; add(at(nx, ny, d), p.s * [.62, .75, 1.2][capa] * dist / 2.4 * (hero ? .7 : 1), sm(.2, .9, t) * .9); }
    if (hero) for (const b of BU) { const tau = S.tau, c = Math.cos(b.a), s = Math.sin(b.a) * (b.e < .3 ? 1 : -1), q = b.v * 1.25, y = (1.1 + 2.7 * b.e) * tau * 1.25 - 2.3 * tau * tau, x = c * (.45 + q * tau * 1.1), z = -Math.abs(s) * (.3 + q * tau) + (Math.abs(x) > .75 ? .6 * b.z : 0); if (y > 0) add([x, y, z], b.s * 1.25); }
    for (const m of MI) { if (m[0] * 7 % 1 > .42) continue; const z = dist * mix(.7, 1.7, m[2]), ny = wrap(m[1] + t * .02 * (1 + m[3]) - S.cam.tgt[1] / (z * C.T * 2.4)) * 2.4 - 1.2; mist.add(...at(m[0] * 2.4 - 1.2, ny, z), (.0016 + .004 * m[3] ** 3) * z / 1.6, 0, 0, 0, .42 * S.glow * (.35 + .65 * Math.sin(t * (1 + 2 * m[4]) + m[4] * 50) ** 2)); }
    if (S.lum > 0) MI.forEach((m, i) => { const a = m[0] * 6.28 + t * (.35 + .5 * m[4]), r = .55 + .75 * m[1], y = .05 + 1.95 * wrap(m[2] + t * .07 * (1 + m[3])), born = clamp(S.lum * 3 - y * 1.0); mist.add(Math.cos(a) * r, y, Math.sin(a) * r * .8, .006 + .020 * m[3] ** 3, 0, 0, 0, born * 1.9 * (.4 + .6 * Math.sin(t * 2.2 + i) ** 2)); });
    drops.upload(); mist.upload();
    bind(Rm, [0, 0, 0, 0]); if (S.n !== 1 && S.n !== 0) { bottle(-1); telas(-1); }
    bind(R0, [0, 0, 0, 1]); pBack({ ...base, uRefl: Rm, uGlow: S.glow, uHit: S.hit, uTint: S.tint }); full();
    const fog = (z, den) => { if (S.fog <= 0) return; bind(Z); pFog({ ...base, uSc: A, uZ: z, uDen: den * S.fog, uWave: S.wave, uFogC: [.13, .15, .21], uWavC: BEN[0].rgb }); full(); swap(); };
    const water = layer => { if (S.tau <= 0) return; bind(Fd, [0, 0, 0, 0]); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); pField({ ...base, uLayer: [layer, 0] }); splash.draw(); gl.disable(gl.BLEND);
      bind(Fe); pBlur({ uT: t, uSc: Fd, uPx: [.45 / Fd.w, 0] }); full(); bind(Fd); pBlur({ uT: t, uSc: Fe, uPx: [0, .45 / Fd.h] }); full(); bind(Z); pWater({ ...base, uSc: A, uFd: Fd, uLum: 1 }); full(); swap(); };
    fog(-.55, 1.0); water(0); gl.bindFramebuffer(gl.FRAMEBUFFER, A.f); gl.viewport(0, 0, W, H); gl.clear(gl.DEPTH_BUFFER_BIT); bottle(1); telas(1);
    if (S.arco > 0) { gl.enable(gl.DEPTH_TEST); gl.depthMask(false); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.bindVertexArray(bottleVAO); for (const [f, r, y, inc] of (VERT ? [[0, 1.22, 1.0, .50], [2.4, 1.30, .72, -.42]] : [[0, 1.04, 1.0, .50], [2.4, 1.10, .72, -.42]])) { pCloth({ ...base, uMir: 1, uB: [f + t * 2.3, inc, r, y], uK: [4.2, .20, 0], uArc: 1, uCol: BEN[1].rgb, uGo: S.arco }); gl.drawElements(gl.TRIANGLES, nIdx, gl.UNSIGNED_INT, 0); } gl.disable(gl.BLEND); gl.depthMask(true); gl.disable(gl.DEPTH_TEST); }
    water(1); fog(.50, .62);
    copy(); bind(A); gl.enable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(false); gl.blendFunc(gl.ONE, gl.ONE); pMist(base); mist.draw(); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); pDrop({ ...base, uSc: Z, uFocus: S.focus, uAp: S.ap }); drops.draw(); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.depthMask(true);
  }
  if (S.tela) { bind(Fd); pDown({ uT: t, uSc: A, uPx: [.5 / Fd.w, .5 / Fd.h], uTh: 0 }); full(); for (let i = 0; i < 2; i++) { bind(Fe); pBlur({ uT: t, uSc: Fd, uPx: [1.3 / Fd.w, 0] }); full(); bind(Fd); pBlur({ uT: t, uSc: Fe, uPx: [0, 1.3 / Fd.h] }); full(); } }
  let src = A; B.forEach((b, i) => { bind(b[0]); pDown({ uT: t, uSc: src, uPx: [.5 / b[0].w, .5 / b[0].h], uTh: i ? 0 : .75 }); full(); bind(b[1]); pBlur({ uT: t, uSc: b[0], uPx: [1 / b[0].w, 0] }); full(); bind(b[0]); pBlur({ uT: t, uSc: b[1], uPx: [0, 1 / b[0].h] }); full(); src = b[0]; });
  const st = new Float32Array(16); S.stars.slice(0, 4).forEach(([p, s, k], i) => { const w = [p[0] * cy + p[2] * sy, p[1], -p[0] * sy + p[2] * cy], q = project(C, w); st.set([q[0] * .5 + .5, q[1] * .5 + .5, s, k > .01 ? k : 0], i * 4); });
  bind(null); pPost({ uT: t, uSc: A, uB0: B[0][0], uB1: B[1][0], uB2: B[2][0], uBl: Fd, uDof: S.tela ? 1 : 0, uRes: [W, H], uExp: S.exp, uFlash: S.flash, uDark: S.dark, uAb: .004, 'uS[0]': st, uGrad: [0, 1, 0, 1], uNote: S.nota }); full();
}
// c: corte, modo, inicio y fin respecto del corte, centro (0..1, y hacia arriba), color
const PASOS = [
  { c: VOZ.v[2], m: 1, a: -.12, b: .34, p: [.29, .50], h: [.64, .5], k: [1, 1, 1] },
  { c: VOZ.v[3], m: 2, a: -.14, b: .30, p: [-.15, .1], k: [1, .25, .62] },
  { c: VOZ.v[4], m: 3, a: -.22, b: .42, p: [0, 0], k: [.95, .50, .06] },
  { c: VOZ.d[4] - .12, m: 5, a: -.14, b: .20, p: [.33, .58], h: [.65, .5], k: [.2, .88, .77] },
  { c: VOZ.v[5], m: 2, a: -.14, b: .30, p: [-.15, .1], k: [.2, .88, .77] },
  { c: VOZ.d[5] - .12, m: 5, a: -.14, b: .18, p: [.33, .58], h: [.65, .5], k: [.5, .82, 1] },
  { c: VOZ.v[6], m: 4, a: -.20, b: .26, p: [0, 0], k: [1, 1, 1] }];
const tomas = []; function toma(i) {
  if (!tomas[i]) { tomas[i] = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tomas[i]); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); }
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tomas[i]); gl.copyTexImage2D(gl.TEXTURE_2D, 0, gl.RGB, 0, 0, W, H, 0); return tomas[i];
}
function render(t, alfa = 1) {
  t = clamp(t, 0, DUR - 1e-4); const P = PASOS.find(q => t > q.c + q.a && t < q.c + q.b);
  if (P) { const k = (t - P.c - P.a) / (P.b - P.a); pinta(t, P.c - 1e-3); const A = toma(0); pinta(t, P.c + 1e-3); const B = toma(1); bind(null); pPaso({ uT: t, uA: A, uB: B, uK: k * k * (3 - 2 * k), uModo: P.m, uCol: P.k, uC: VERT ? P.p : P.h || P.p, uAsp: W / H }); full(); }
  else pinta(t, t);
  ctx.globalAlpha = alfa; ctx.drawImage(glc, 0, 0); ctx.globalAlpha = 1;
}
// obturador de 180 grados en los tramos rapidos; los rotulos quedan siempre nitidos
const RAPIDO = [[.05, .7], [3.1, 3.8], [6.35, 7.1], [12.3, 13.0], [16.05, 16.75], [17.45, 18.0], [21.95, 22.5], [25.66, 26.5]];
function cuadro(t) { const n = RAPIDO.some(([a, b]) => t > a && t < b) && !PASOS.some(q => t > q.c + q.a && t < q.c + q.b) ? (t > 3.1 && t < 3.8 ? 11 : 5) : 1; for (let i = 0; i < n; i++) render(n > 1 ? t + ((i + .5) / n - .5) / 60 : t, 1 / (i + 1)); titles(t); }

(async () => {
  const [c, n, m, l, e, em, pr] = await Promise.all(['color.jpg', 'normales.png', 'mascaras.png', 'logo.png', 'etiqueta.jpg', 'etiqueta-mascara.png', 'premium.png'].map(f => loadImg('assets/' + f)));
  logo = l; premium = pr; T = { lab: texture(e, true), labm: texture(em), col: texture(c, true), nrm: texture(n), msk: texture(m) };
  R0 = fbo(W, H, true); R1 = fbo(W, H, R0.tex.depth); Rm = fbo(W >> 1, H >> 1, true); Fd = fbo(W >> 1, H >> 1); Fe = fbo(W >> 1, H >> 1); B = [4, 8, 16].map(k => [fbo(W / k | 0, H / k | 0), fbo(W / k | 0, H / k | 0)]);
  await Promise.all([300, 500, 800].map(w => document.fonts.load(`${w} 40px M`, 'áQ®')));
  window.frame = async (t, type = 'image/jpeg', q = .97) => { cuadro(t); const b = await new Promise(r => out.toBlob(r, type, q)); const u = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); };
  window.ready = true; if (!Q.has('export')) { const t0 = performance.now(); const loop = () => { cuadro((performance.now() - t0) / 1000 % DUR); requestAnimationFrame(loop); }; loop(); }
})().catch(e => { window.err = String(e.stack || e); throw e; });
