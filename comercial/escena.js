// Comercial Victory Premium, 10 s. Todo se calcula en función de t: render(t) es determinista.
// Vista previa: servir esta carpeta y abrir escena.html?f=9x16 (o 16x9). Exportar: node render.mjs
const Q = new URLSearchParams(location.search);
const VERT = (Q.get('f') || '9x16') === '9x16';
const [W, H] = VERT ? [1080, 1920] : [1920, 1080];
// ?v=lanzamiento: version con locucion. Tiempos medidos en el MP3 (s); el cierre es la voz (13.14) + 1 s.
const LANZ = Q.get('v') === 'lanzamiento';
const VOZ = [0, 2.92, 5.04, 6.37, 7.64, 8.88, 10.43, 14.14], BASE = [0, 1.5, 3, 4, 5, 6, 7, 10], T_LEMA = 11.51;
const aBase = t => { let i = 0; while (i < 6 && t >= VOZ[i + 1]) i++; return BASE[i] + (t - VOZ[i]) / (VOZ[i + 1] - VOZ[i]) * (BASE[i + 1] - BASE[i]); };
export const DUR = LANZ ? 14.14 : 10;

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
  vec3 c=vec3(.0016,.0042,.016);
  c+=vec3(.003,.034,.17)*exp(-r*1.5)*uGlow;
  c+=vec3(.03,.25,.66)*exp(-r*r*2.6)*.42*uGlow;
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
in vec2 uv;in vec3 wp;out vec4 o;uniform sampler2D uCol,uNrm,uMsk,uLab,uLabM;uniform mat4 uM;uniform vec3 uCam,uRimL,uRimR;uniform float uAmb,uTurn,uSpec,uGlint,uSweep;uniform vec4 uSpot;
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
  float lit=mix(uAmb,1.,spot*uSpot.w);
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
in vec2 v;out vec4 o;uniform sampler2D uSc,uB0,uB1,uB2;uniform vec2 uRes;uniform float uExp,uFlash,uDark,uAb;uniform vec4 uS[4];uniform vec4 uGrad;uniform float uNote;
vec3 enc(vec3 c){return mix(c*12.92,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c));}
void main(){
  vec2 p=v-.5;vec2 ab=p*dot(p,p)*uAb;vec3 c=vec3(texture(uSc,v-ab).r,texture(uSc,v).g,texture(uSc,v+ab).b);
  c*=mix(1.,uGrad.w,smoothstep(uGrad.x,uGrad.y,mix(v.y,1.-v.x,uGrad.z)));   // zona tranquila para el texto
  c*=1.-uNote*.86*smoothstep(.29,.235,v.y);
  c+=texture(uB0,v).rgb*.16+texture(uB1,v).rgb*.14+texture(uB2,v).rgb*.14;
  for(int i=0;i<4;i++){vec4 s=uS[i];if(s.w<=0.)continue;vec2 d=(v-s.xy)*uRes/uRes.y/s.z;float r=length(d);
    float st=exp(-abs(d.y)*90.)*exp(-abs(d.x)*7.)+exp(-abs(d.x)*90.)*exp(-abs(d.y)*9.);vec2 e=vec2(d.x+d.y,d.x-d.y)*.707;
    st+=.35*(exp(-abs(e.y)*130.)*exp(-abs(e.x)*18.)+exp(-abs(e.x)*130.)*exp(-abs(e.y)*18.));
    c+=(vec3(.85,.94,1.)*st+vec3(.2,.5,1.)*exp(-r*r*70.)*.5+vec3(1)*exp(-r*r*2500.)*1.5)*s.w;}
  c*=uExp;c*=1.-.55*smoothstep(.28,.95,length(p*vec2(.95,1.05)*1.25));
  c*=1.+uFlash*2.2;c+=vec3(.10,.32,.75)*uFlash*.5;
  vec3 x=max(c-.72,0.);c=min(c,.72)+x/(1.+x/.28);          // hombro suave: respeta el color de la etiqueta
  c=enc(c)*uDark;c+=(h21(gl_FragCoord.xy+floor(uT*30.)*17.)-.5)*.013;o=vec4(c,1);}`);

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
const splash = cloud(26000), drops = cloud(900), mist = cloud(1200);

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

// ---------- guion ----------
// 0.0 apertura · 1.5 logo · 3.0/4.0/5.0/6.0 beneficios · 7.0 impacto y cierre
const BEN = [
  { t: 3, c: [385, 1204], a: 'Control de', b: 'Olores*', col: '#ff4f9a' },
  { t: 4, c: [392, 1300], a: 'Protección', b: 'Color**', col: '#ffb02e' },
  { t: 5, c: [440, 1402], a: 'Poder', b: 'Antibacterial***', col: '#3fe0c0' },
  { t: 6, c: [510, 1497], a: 'Poder enzimático', b: 'Triple acción', col: '#7fd0ff' }];
const hitTau = u => u <= 0 ? 0 : u < .36 ? .40 * Math.pow(u / .36, .85) : .40 + (u - .36) * .062;

function script(t) {
  const S = { yaw: 0, amb: 1, turn: 0, spec: 1, glint: -9, sweep: 1, spot: [0, 1, .3, 0], rimL: [0, 0, 0], rimR: [0, 0, 0], glow: 1, tint: [0, 0, 0], tau: 0, hit: 0, flash: 0, dark: 1, exp: 1, focus: 3, ap: .01, grad: [0, 1, 0, 1], stars: [], drops: 1 };
  if (t < 1.5) {                                   // silueta en penumbra, la luz recorre tapa y hombro
    const k = t / 1.5, e = outCubic(k) * .75 + k * .25;
    const y = mix(1.36, 1.50, e);
    S.cam = { pos: [mix(.62, -.30, e), y + .10, VERT ? 2.55 : 2.0], tgt: [-.05, y, .08], fov: VERT ? 25 : 22, roll: mix(.10, -.02, e) };
    S.yaw = mix(.17, -.10, e); S.amb = mix(.015, .62, sm(.25, 1.25, t)); S.turn = mix(1.5, -.7, e); S.spec = 1.6;
    S.rimR = [.25, .75, 1.7].map(v => v * sm(0, .4, t)); S.rimL = [1.5, .22, .75].map(v => v * .8 * sm(.35, .9, t));
    S.glow = mix(.05, .5, sm(.2, 1.4, t)); S.glint = mix(-.4, 1.35, sm(.55, 1.45, t)); S.dark = sm(0, .22, t); S.ap = .035; S.focus = 2.2;
    S.stars = [[px(585, 195), .30, .9 * Math.sin(Math.PI * clamp((t - .95) / .5)) ** 2]];
    if (LANZ) {
      const q = inOut(k * .55 + .0) * .5 + k * .5; const yy = mix(1.74, 1.40, q), zz = mix(1.55, 2.75, outCubic(k));
      S.cam = { pos: [mix(.50, -.22, q), yy + mix(.02, .10, q), zz], tgt: [-.03, yy - .02, .08], fov: 25, roll: mix(.12, -.015, e) }; S.focus = zz - .2;
    }
  } else if (t < 3) {                              // logo: empuje de camara con destello
    const u = t - 1.5, k = u / 1.5, e = outExpo(k * 1.1) * .8 + k * .2;
    const c = px(465, 1010);
    S.cam = { pos: [c[0] + mix(-.55, .10, e), c[1] + mix(.22, .0, e), mix(1.35, 2.02, e) + (VERT ? .55 : 0)], tgt: [c[0] + (VERT ? .02 : .0), c[1] + .0, .15], fov: VERT ? 22 : 21, roll: mix(-.07, .0, e) };
    S.yaw = mix(-.16, .05, e); S.amb = 1; S.turn = mix(-.9, .35, e); S.spec = 1.1; S.glint = mix(-.25, .75, sm(.35, 1.2, u));
    S.glow = .9; S.rimR = [.1, .3, .7]; S.rimL = [.5, .07, .25]; S.flash = .35 * Math.exp(-u * 14); S.ap = .05; S.focus = 1.95 + (VERT ? .5 : 0); S.burst = u;
    S.stars = [[px(566, 984), .34, .85 * Math.sin(Math.PI * clamp((u - .62) / .6)) ** 2]];
  } else if (t < 7) {                              // beneficios: travelling por la etiqueta
    const i = Math.min(3, Math.floor(t - 3)), u = t - 3 - i;
    const m = inOut(clamp(u / .46)), prev = i ? BEN[i - 1].c : [420, 1080], c = V(prev, BEN[i].c, i ? m : outExpo(u * 1.3));
    const p = px(...c), dr = (t - 3) / 4, z = VERT ? 1.92 : 1.72;
    S.cam = { pos: [p[0] + mix(-.26, .24, dr), p[1] + .10, z + .10 * Math.sin(Math.PI * clamp(u / .5))], tgt: [p[0], p[1], .16], fov: VERT ? 19.5 : 16.5, roll: mix(.03, -.03, dr), shift: VERT ? [-.02, -.34] : [.50, -.02] };
    S.yaw = mix(-.11, .11, dr); S.amb = .075; S.spot = [p[0] + .02, p[1], .17, 1]; S.spec = .55; S.turn = mix(-.4, .6, dr); S.glow = .55;
    const acc = [[1.3, .12, .55], [1.3, .62, .08], [.10, 1.1, .75], [.25, .75, 1.5]][i]; S.rimL = acc.map(v => v * .22); S.rimR = [.08, .25, .6]; S.tint = acc.map(v => v * .10);
    S.glint = mix(-.35, .8, sm(.30, .95, u)); S.sweep = .22; S.ap = .06; S.focus = z - .15;
    S.grad = VERT ? [.42, .60, 0, .10] : [.40, .62, 1, .30]; 
  } else {                                         // impacto y plano de cierre
    const u = t - 7, e = outExpo(u / 1.5), dr = u / 3;
    const T = VERT ? { z: 6.75, y: .93, fov: 26 } : { z: 5.4, y: .90, fov: 23 };
    const sh = Math.exp(-u * 7) * .018;
    S.cam = { pos: [mix(.75, -.16, e) + mix(.10, -.14, dr) + sh * Math.sin(u * 71), mix(.34, .74, e) + sh * Math.cos(u * 63), mix(T.z * .62, T.z, e) - dr * .30], tgt: [0, mix(.75, T.y, e), 0], fov: T.fov, roll: mix(-.06, 0, e), shift: VERT ? [-.01, mix(0, -.125, e)] : [mix(.1, .42, e), 0] };
    S.yaw = mix(.20, -.03, e) - .05 * dr; S.turn = mix(1.1, -.15, outCubic(u / 2.4)) - .1 * dr; S.spec = 1.05; S.amb = mix(.7, 1.12, sm(0, .5, u));
    S.glow = mix(.7, 1.45, sm(0, .7, u)); S.rimL = [.9, .16, .45]; S.rimR = [.2, .6, 1.3]; S.tint = [.10, .012, .045];
    S.tau = hitTau(u); S.hit = Math.min(u, .3) + Math.max(0, u - .3) * .42; S.flash = .5 * Math.exp(-u * 20); S.glint = mix(-.7, 1.6, sm(1.35, 2.35, u)); S.ap = .05; S.focus = T.z - .2;
    S.stars = [[px(590, 200), .30, .8 * Math.sin(Math.PI * clamp((u - .95) / .7)) ** 2], [px(566, 984), .20, .8 * Math.sin(Math.PI * clamp((u - 1.75) / .6)) ** 2]];
    
  }
  return S;
}

// En la version con locucion no hay cortes: cada cambio de escena es un barrido de camara de medio segundo.
const CORTES = [1, 2, 6], ANTES = .20, DESP = .34;
function mezcla(a, b, k) {
  if (Array.isArray(a) && Array.isArray(b) && typeof a[0] === 'number') return a.map((v, i) => mix(v, b[i], k));
  return typeof a === 'number' && typeof b === 'number' ? mix(a, b, k) : k < .5 ? a : b;
}
function guion(real) {
  if (!LANZ) return script(real);
  const S = script(aBase(real)); S.nota = sm(5.0, 5.25, real) * (1 - sm(8.75, 8.95, real));
  for (const c of CORTES) {
    const x = VOZ[c]; if (real < x - ANTES || real > x + DESP) continue;
    const A = real < x ? S : script(BASE[c] - 1e-3), B = real < x ? script(BASE[c] + 1e-3) : S, k = inOut((real - x + ANTES) / (ANTES + DESP)), M = { ...S };
    for (const q of ['yaw', 'amb', 'turn', 'spec', 'rimL', 'rimR', 'glow', 'tint', 'focus', 'ap']) M[q] = mezcla(A[q], B[q], k);
    M.cam = {}; const sa = A.cam.shift || [0, 0], sb = B.cam.shift || [0, 0];
    for (const q of ['pos', 'tgt', 'fov', 'roll']) M.cam[q] = mezcla(A.cam[q], B.cam[q], k);
    M.cam.shift = mezcla(sa, sb, k); M.cam.pos[2] += (c === 6 ? 0 : -.22) * Math.sin(Math.PI * k);
    const ga = A.grad[3], gb = B.grad[3], g = ga < gb ? A.grad : B.grad; M.grad = [g[0], g[1], g[2], mix(ga, gb, k)];
    const sp = A.spot[3] ? A.spot : B.spot; M.spot = [sp[0], sp[1], sp[2], mix(A.spot[3], B.spot[3], k)];
    M.stars = [...S.stars, [sp[3] || c === 1 ? [M.cam.tgt[0], M.cam.tgt[1] + .06, .17] : [0, 1, .17], .55, .55 * Math.exp(-(((real - x) / .10) ** 2))]];
    M.flash = (c === 6 ? .42 : .22) * Math.exp(-(((real - x - .02) / (real < x ? .05 : .11)) ** 2));
    return M;
  }
  return S;
}

// ---------- rotulos ----------
let logo, premium;
const F = (w, s) => `${w} ${s}px M`;
function line(txt, x, y, size, weight, color, k, { align = 'left', track = 0, alpha = 1 } = {}) {
  if (k <= 0 || alpha <= 0) return; ctx.save(); ctx.font = F(weight, size); ctx.letterSpacing = track * size + 'px'; ctx.textAlign = align;
  ctx.beginPath(); ctx.rect(0, y - size * 1.0, W, size * 1.32); ctx.clip();
  ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.shadowColor = 'rgba(0,8,30,.55)'; ctx.shadowBlur = size * .25;
  ctx.fillText(txt, x + (align === 'center' ? track * size / 2 : 0), y + (1 - k) * size * 1.35); ctx.restore();
}
function drawLogo(x, y, w, k, sheen) {           // x,y = centro
  if (k <= 0) return; const h = w * logo.height / logo.width; const s = mix(1.22, 1, k);
  ctx.save(); ctx.globalAlpha = clamp(k * 2.2); ctx.translate(x, y); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(0,10,40,.6)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 12; ctx.drawImage(sheenLogo(sheen), -w / 2, -h / 2, w, h); ctx.restore();
}
const lc = new OffscreenCanvas(1, 1);
function sheenLogo(p) {
  lc.width = logo.width; lc.height = logo.height; const c = lc.getContext('2d'); c.drawImage(logo, 0, 0);
  c.globalCompositeOperation = 'source-atop'; const x = mix(-500, logo.width + 500, p), g = c.createLinearGradient(x - 170, 0, x + 170, 110);
  g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, logo.width, logo.height); return lc;
}
function titles(t, real) {
  if (t >= 3 && t < 7) {
    const i = Math.min(3, Math.floor(t - 3)), B = BEN[i], u = t - 3 - i, kIn = d => outExpo((u - d) / .5), al = 1 - sm(.90, .99, u);
    const x = VERT ? 96 : 130, y = VERT ? 520 : 520;
    let size = VERT ? 150 : 130; ctx.font = F(800, size); const max = VERT ? W - 192 : 610; ctx.letterSpacing = -.025 * size + 'px';
    const w = ctx.measureText(B.b).width; ctx.letterSpacing = '0px'; if (w > max) size *= max / w;
    line(B.a, x, y - size * 1.02, VERT ? 66 : 58, 300, '#fff', kIn(.08), { alpha: al });
    line(B.b, x - size * .04, y, size, 800, '#fff', kIn(.14), { track: -.025, alpha: al });
    nota(NOTAS[i], x, VERT ? 1660 : 990, VERT ? W - 192 : 600, VERT ? 26 : 20, Math.min(al, sm(.05, .2, u)));
    ctx.save(); ctx.globalAlpha = al; ctx.fillStyle = B.col; ctx.fillRect(x, y + 46, (VERT ? 190 : 170) * outExpo((u - .2) / .6), 8); ctx.restore();
  }
  if (t >= 7) {
    const u = t - 7, k = d => outExpo((u - d) / .8), she = clamp((u - 1.5) / .9);
    if (VERT) {
      drawLogo(W / 2, 262, 500, outExpo((u - (LANZ ? .16 : .45)) / .6), she);
      word(W / 2, 478, 430, k(LANZ ? .34 : .62), true);
      if (LANZ) {
        line('Detergente líquido 3000 ml', W / 2, 1728, 46, 500, '#fff', k(.55), { align: 'center' });
        line('Tu estilo, en otro nivel', W / 2, 1822, 74, 800, '#fff', outExpo((real - T_LEMA) / .8), { align: 'center', track: -.02 });
      } else {
        line('Detergente líquido', W / 2, 1716, 46, 300, '#fff', k(.95), { align: 'center' });
        line('3000 ml', W / 2, 1812, 96, 800, '#fff', k(1.08), { align: 'center', track: -.02 });
      }
    } else {
      const x = 150; drawLogo(x + 330, 350, 660, outExpo((u - .45) / .6), she);
      word(x, 640, 660, k(.62));
      line('Detergente líquido', x + 8, 730, 50, 300, '#fff', k(.95));
      line('3000 ml', x + 4, 850, 104, 800, '#fff', k(1.08), { track: -.02 });
    }
  }
}
function word(x, y, w, k, center) {               // PREMIUM del arte original; y = linea base
  if (k <= 0) return; const h = w * premium.height / premium.width; ctx.save(); ctx.beginPath(); ctx.rect(0, y - h * 1.1, W, h * 1.3); ctx.clip();
  ctx.shadowColor = 'rgba(0,8,30,.5)'; ctx.shadowBlur = 18; ctx.drawImage(premium, x - (center ? w / 2 : 0), y - h + (1 - k) * h * 1.3, w, h); ctx.restore();
}
// notas legales, literales de la contraetiqueta aprobada
const NOTAS = [
  '*Fragancia con tecnología que neutraliza el olor a ropa húmeda y sudor.',
  '**Contiene polímero que inhibe transferencia de color de las prendas en el proceso de lavado.',
  '***Testeado sobre los siguientes microorganismos, reduce riesgo de contaminación, eliminando el 99,9 % de las bacterias (Staphylococcus aureus, Escherichia coli, Pseudomona aeruginosa, Salmonella choleraesuis). Para efecto antibacterial, disuelva 20 mL de detergente líquido por litro de agua, sumerja la ropa, agítela y déjela en remojo durante 45 minutos, enjuague, escurra y deje secar.', ''];
function nota(txt, x, yb, max, size, alpha) {
  if (!txt || alpha <= 0) return; ctx.save(); ctx.font = F(500, size); ctx.globalAlpha = alpha; ctx.fillStyle = '#e8eef8'; ctx.shadowColor = 'rgba(0,4,16,.95)'; ctx.shadowBlur = 8;
  const L = ['']; for (const w of txt.split(' ')) { const t = L.at(-1) ? L.at(-1) + ' ' + w : w; if (ctx.measureText(t).width > max) L.push(w); else L[L.length - 1] = t; }
  L.forEach((l, i) => ctx.fillText(l, x, yb - (L.length - 1 - i) * size * 1.32)); ctx.restore();
}

// ---------- fotograma ----------
let T = {}, R0, R1, Rm, Fd, Fe, B = [];
function render(t, alfa = 1, rot = true) {
  t = clamp(t, 0, DUR - 1e-4); const real = t, S = guion(real); if (LANZ) t = aBase(t); const C = camera(S.cam), base = { uT: t, uVP: C.vp, uCam: C.pos, uF: C.f, uR: C.r, uU: C.u, uTurn: S.turn, uRes: [W, H] };
  const cy = Math.cos(S.yaw), sy = Math.sin(S.yaw), M = new Float32Array([cy, 0, -sy, 0, 0, 1, 0, 0, sy, 0, cy, 0, 0, 0, 0, 1]);
  const bottle = mir => {
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    pBottle({ ...base, uM: M, uMir: mir, uCol: T.col, uNrm: T.nrm, uMsk: T.msk, uLab: T.lab, uLabM: T.labm, uRimL: S.rimL, uRimR: S.rimR, uAmb: S.amb, uSpec: S.spec, uGlint: S.glint, uSweep: S.sweep, uSpot: S.spot });
    gl.bindVertexArray(bottleVAO); gl.drawElements(gl.TRIANGLES, nIdx, gl.UNSIGNED_INT, 0); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND);
  };
  buildSplash(S.tau);
  // gotas y bruma
  drops.reset(); mist.reset(); const add = (p, r, w = 1) => drops.add(...p, r, 0, 0, 0, w);
  const at = (nx, ny, z) => { const d = z; return [0, 1, 2].map(i => C.pos[i] + C.f[i] * d + C.r[i] * (nx - C.shift[0]) * d * C.T * C.a + C.u[i] * (ny - C.shift[1]) * d * C.T); };
  const dist = Math.hypot(...sub(S.cam.tgt, S.cam.pos)), hero = t >= 7, wrap = x => x - Math.floor(x);
  const ND = hero ? 70 : 60;
  for (let i = 0; i < ND; i++) {
    const p = DR[i]; const front = p.z > .62; const d = front ? dist * mix(.35, .78, p.b) : dist * mix(1.12, 1.6, p.b);
    let nx = p.x * 2.4 - 1.2, ny = wrap(p.y + t * (.03 + .05 * p.v) - (LANZ ? S.cam.tgt[1] / (d * C.T * 2.4) : 0)) * 2.4 - 1.2; nx += .04 * Math.sin(t * .8 + p.p);
    if (front && Math.abs(nx) < .55) nx = Math.sign(nx || 1) * (.55 + Math.abs(nx) * .8);        // nunca tapan la etiqueta
    if (front && t >= 3 && !VERT && nx < .2) continue;
    if (front && t >= 3 && VERT && ny > .1 && !hero) continue;
    add(at(nx, ny, d), p.s * (front ? .75 : 1.25) * dist / 2.4 * (hero ? .8 : 1), sm(0, .5, t) * .9);
  }
  if (S.burst !== undefined) for (const b of BU) {                                    // rafaga lenta que rodea el logo
    const q = .20 + 1.05 * outCubic(S.burst / .9) + S.burst * .12, rr = q * (.55 + b.v * .55); const nx = Math.cos(b.a) * rr * (VERT ? 1.1 : 1), ny = Math.sin(b.a) * rr - .10 * S.burst ** 2;
    if (Math.abs(nx) < (VERT ? .80 : .42) && Math.abs(ny) < (VERT ? .3 : .62)) continue; add(at(nx, ny, dist * mix(.55, .97, b.z)), b.s * .8, sm(0, .06, S.burst) * (1 - sm(1.3, 1.5, S.burst) * .3));
  }
  if (hero) { const tau = S.tau; for (const b of BU) { const c = Math.cos(b.a), s = Math.sin(b.a) * (b.e < .3 ? 1 : -1); const v = b.v * 1.25, y = (1.1 + 2.7 * b.e) * tau * 1.25 - 2.3 * tau * tau, x = c * (.45 + v * tau * 1.1), z = -Math.abs(s) * (.3 + v * tau) + (Math.abs(x) > .75 ? .6 * b.z : 0); if (y > 0) add([x, y, z], b.s * 1.25); } }
  for (const m of MI) { if (m[0] * 7 % 1 > .42) continue; const z = dist * mix(.7, 1.7, m[2]); const nx = m[0] * 2.4 - 1.2, ny = wrap(m[1] + t * .02 * (1 + m[3]) - (LANZ ? S.cam.tgt[1] / (z * C.T * 2.4) : 0)) * 2.4 - 1.2; const p = at(nx, ny, z); mist.add(...p, (.0016 + .004 * m[3] ** 3) * z / 1.6, 0, 0, 0, 0.42 * S.glow * (.35 + .65 * Math.sin(t * (1 + 2 * m[4]) + m[4] * 50) ** 2)); }
  drops.upload(); mist.upload();

  bind(Rm, [0, 0, 0, 0]); if (C.pos[1] < 1.2 || hero) bottle(-1);
  bind(R0, [0, 0, 0, 1]); pBack({ ...base, uRefl: Rm, uTA: [C.T, C.a], uShift: C.shift, uGlow: S.glow, uHit: S.hit, uTint: S.tint }); full();
  let A = R0, Z = R1; const swap = () => [A, Z] = [Z, A];
  const copy = () => { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, A.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, Z.f); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST); };
  const water = layer => {
    if (S.tau <= 0) return; bind(Fd, [0, 0, 0, 0]); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); pField({ ...base, uLayer: [layer, 0] }); splash.draw(); gl.disable(gl.BLEND);
    bind(Fe); pBlur({ uT: t, uSc: Fd, uPx: [.45 / Fd.w, 0] }); full(); bind(Fd); pBlur({ uT: t, uSc: Fe, uPx: [0, .45 / Fd.h] }); full();
    bind(Z); pWater({ ...base, uSc: A, uFd: Fd, uLum: 1 }); full(); swap();
  };
  water(0);
  gl.bindFramebuffer(gl.FRAMEBUFFER, A.f); gl.viewport(0, 0, W, H); gl.clear(gl.DEPTH_BUFFER_BIT); bottle(1);
  water(1);
  copy(); bind(A); gl.enable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(false); gl.blendFunc(gl.ONE, gl.ONE); pMist(base); mist.draw();
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); pDrop({ ...base, uSc: Z, uFocus: S.focus, uAp: S.ap }); drops.draw(); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.depthMask(true);
  // bloom
  let src = A; B.forEach((b, i) => { bind(b[0]); pDown({ uT: t, uSc: src, uPx: [.5 / b[0].w, .5 / b[0].h], uTh: i ? 0 : .75 }); full(); bind(b[1]); pBlur({ uT: t, uSc: b[0], uPx: [1 / b[0].w, 0] }); full(); bind(b[0]); pBlur({ uT: t, uSc: b[1], uPx: [0, 1 / b[0].h] }); full(); src = b[0]; });
  const st = new Float32Array(16); S.stars.forEach(([p, s, k], i) => { const w = [p[0] * cy + p[2] * sy, p[1], -p[0] * sy + p[2] * cy], q = project(C, w); st.set([q[0] * .5 + .5, q[1] * .5 + .5, s, k], i * 4); });
  bind(null); pPost({ uT: t, uSc: A, uB0: B[0][0], uB1: B[1][0], uB2: B[2][0], uRes: [W, H], uExp: S.exp, uFlash: S.flash, uDark: S.dark, uAb: .004, 'uS[0]': st, uGrad: S.grad, uNote: VERT ? (LANZ ? S.nota : t >= 3 && t < 6 ? 1 : 0) : 0 }); full();
  ctx.globalAlpha = alfa; ctx.drawImage(glc, 0, 0); ctx.globalAlpha = 1; if (rot) titles(t, real);
}
// obturador de 180 grados: promedia varios instantes cuando la camara va rapida
const RAPIDO = [[2.70, 3.30], [4.82, 5.40], [6.36, 7.0], [7.63, 8.25], [8.87, 9.5], [10.22, 10.95]];
function cuadro(t) {
  if (!LANZ || !RAPIDO.some(([a, b]) => t > a && t < b)) return render(t);
  const n = CORTES.some(c => Math.abs(t - VOZ[c] - .06) < .2) ? 18 : 7; for (let i = 0; i < n; i++) render(t + ((i + .5) / n - .5) / 60, 1 / (i + 1), i === n - 1);
}

(async () => {
  const [c, n, m, l, e, em, pr] = await Promise.all(['color.jpg', 'normales.png', 'mascaras.png', 'logo.png', 'etiqueta.jpg', 'etiqueta-mascara.png', 'premium.png'].map(f => loadImg('assets/' + f)));
  logo = l; premium = pr; T = { lab: texture(e, true), labm: texture(em), col: texture(c, true), nrm: texture(n), msk: texture(m) };
  R0 = fbo(W, H, true); R1 = fbo(W, H, R0.tex.depth); Rm = fbo(W >> 1, H >> 1, true); Fd = fbo(W >> 1, H >> 1); Fe = fbo(W >> 1, H >> 1); B = [4, 8, 16].map(k => [fbo(W / k | 0, H / k | 0), fbo(W / k | 0, H / k | 0)]);
  await Promise.all([300, 500, 800].map(w => document.fonts.load(`${w} 40px M`, 'áQ®')));
  window.frame = async (t, type = 'image/jpeg', q = .97) => { cuadro(t); const b = await new Promise(r => out.toBlob(r, type, q)); const u = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); };
  window.ready = true;
  if (!Q.has('export')) { const t0 = performance.now(); const loop = () => { render((performance.now() - t0) / 1000 % DUR); requestAnimationFrame(loop); }; loop(); }
})().catch(e => { window.err = String(e.stack || e); throw e; });
