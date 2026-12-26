/* Paper: a sheet of thermal paper that comes off a roll.
   The flat part of the sheet is the page itself, live text. A WebGL2 canvas carries only what is not flat: the rise, the roll,
   the free end. Everything is in sheet coordinates (CSS px from the sheet's top left corner, z towards the reader), so the canvas
   scrolls with the page and the print can never slip against the type it continues.
   No dependencies, no requests. If any part of it fails the page is left as plain, readable HTML. */
(function (global) {
'use strict';

/* ------------------------------------------------------------------ clock. Paper.manual(true) hands time to a capture script */
var manual = !!global.__PAPER_MANUAL__, vnow = 0, live = [], raf = 0;
function now() { return manual ? vnow : performance.now(); }
function pump(t) {
  raf = 0; var again = false, i, T = manual ? vnow : t, t0;
  var now_ = live.slice(); for (i = 0; i < now_.length; i++) { t0 = performance.now(); if (now_[i]._frame(T)) again = true; now_[i].cost = performance.now() - t0; }
  if (again && !manual) wake();
}
function wake() { if (!manual && !raf && !document.hidden) raf = requestAnimationFrame(pump); }
document.addEventListener('visibilitychange', function () { if (document.hidden) { if (raf) cancelAnimationFrame(raf); raf = 0; } else { live.forEach(function (l) { l._skip = true; }); wake(); } });

/* setting up is cut into short tasks, so nothing holds the page for long */
function chain(fns, fail) { if (manual) { try { fns.forEach(function (f) { f(); }); } catch (e) { fail(e); } return; } (function next() { if (!fns.length) return; var f = fns.shift(); setTimeout(function () { var r; try { r = f(); } catch (e) { fail(e); return; } if (r === 'paint' && !document.hidden) requestAnimationFrame(function () { next(); }); else next(); }, 0); })(); }

/* ------------------------------------------------------------------ small maths */
var PI = Math.PI;
function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
function mix(a, b, k) { return a + (b - a) * k; }
function ss(a, b, x) { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
function ss5(x) { x = clamp(x, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10); }
function norm(v) { var l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; }

/* ------------------------------------------------------------------ the look */
var LOOK = {
  L: norm([-.46, -.22, .86]),        // the key: a large soft window, up and to the left
  S: norm([-.22, -.56, .80]),        // where that window is seen in the coating
  C: norm([-.34, -.42, .84]),        // and the way its shadow falls
  ka: .50, kd: .50,
  ink: [21, 23, 27]
};

/* ------------------------------------------------------------------ shaders */
var HEAD = '#version 300 es\nprecision highp float;\n';
var CAM = 'uniform vec4 uCam;uniform vec4 uBox;\n' +            // uCam: eye x, eye y (canvas px), distance, margin.  uBox: canvas w, h, css->?, depth scale
  'vec4 project(vec3 p){float w=(uCam.z-p.z)/uCam.z;vec2 q=uCam.xy*w+(p.xy-uCam.xy);return vec4((q.x/uBox.x*2.-w),(w-q.y/uBox.y*2.),-p.z/uBox.w*w,w);}\n';
var LIGHT = 'uniform vec3 uL,uS;uniform vec2 uK;\n' +
  'float soft(float x){x=(x+.28)/1.28;x=max(x,0.);return x*mix(1.,x,.25);}\n' +
  'float irr(vec3 N,float ao,float vis){float up=.5+.5*N.z;float amb=mix(.40,1.,up*up*(3.-2.*up))*ao;float k=soft(dot(N,uL))*vis;return (uK.x*amb+uK.y*k)/(uK.x+uK.y*soft(uL.z));}\n' +
  'vec3 toLin(vec3 c){return pow(c,vec3(2.2));}\nvec3 toS(vec3 c){return pow(max(c,0.),vec3(1./2.2));}\n' +
  'float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}\n' +
  'float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}\n' +
  'float fibre(vec2 p){return vn(p*vec2(1.7,.5))*.4+vn(p*vec2(.45,1.5)+7.)*.35+vn(p*2.7)*.25;}\n';

var SHEET_V = HEAD + CAM + 'in vec3 aP;in vec4 aQ;in vec3 aR;out vec3 vP;out vec4 vQ;out vec3 vR;void main(){vP=aP;vQ=aQ;vR=aR;gl_Position=project(aP);}';
/* vQ: theta, paperY (relative), x, n.x    vR: ao, cavity */
var SHEET_F = HEAD + LIGHT +
  'in vec3 vP;in vec4 vQ;in vec3 vR;out vec4 o;uniform sampler2D uTex,uDev,uKey,uDome;uniform vec4 uBox;uniform vec4 uCam;uniform vec4 uT;uniform vec4 uD;uniform vec4 uE;uniform vec3 uInk;\n' +
  // uT: tex width px, ring px, tex scale, sheet w   uD: front paperY(rel), row pitch, dev rows, dpr   uE: fade start, fade len, end paperY(rel), flags
  'void main(){\n' +
  ' vec3 N=normalize(vec3(vQ.w,-sin(vQ.x),cos(vQ.x)));vec3 V=normalize(vec3(uCam.xy,uCam.z)-vP);\n' +
  ' bool front=dot(N,V)>0.;float tilt=abs(vQ.x);float bend=smoothstep(.03,.5,tilt);\n' +
  ' float py=vQ.y,x=vQ.z;vec3 alb;float inkv=0.;\n' +
  ' vec2 suv=vec2(x*uT.z/uT.x,py*uT.z/uT.y);\n' +
  ' float fw=length(vec2(dFdx(py),dFdy(py)))*uD.w;\n' +   // paper px per device px
  ' vec3 tx;\n' +
  ' if(fw<1.15){if(uT.z<uD.w*1.5)tx=texture(uTex,suv).rgb;else{vec2 q=.25/uD.w*uT.z/uT.xy;tx=(texture(uTex,suv+q).rgb+texture(uTex,suv-q).rgb+texture(uTex,suv+vec2(q.x,-q.y)).rgb+texture(uTex,suv+vec2(-q.x,q.y)).rgb)*.25;}}else{tx=vec3(0.);float st=min(fw,9.)/uD.w*uT.z/uT.y;for(int i=0;i<6;i++){tx+=texture(uTex,suv+vec2(0.,(float(i)-2.5)/6.*st)).rgb;}tx/=6.;}\n' +
  // ink arriving: a dot row starts thin and closes up
  ' float k=(uD.x-py)/uD.y;float dv=k<0.?0.:k>=uD.z-.5?1.:texture(uDev,vec2((floor(k)+.5)/uD.z,.5)).r;\n' +
  ' float band=abs(fract(py/uD.y)-.5)*2.;float ew=clamp(fw/uD.w/uD.y*1.6,.12,1.);float cov=smoothstep(band-ew,band+ew,dv*1.55);cov=mix(cov,1.,smoothstep(.72,1.,dv));\n' +
  ' float dens=cov*mix(.42,1.,smoothstep(0.,.9,dv))*smoothstep(.0,.09,dv);\n' +
  ' vec3 pr=mix(vec3(1.),tx,dens);inkv=1.-dot(pr,vec3(.333));\n' +
  ' alb=pr;if(!front){N=-N;float ghost=dot(tx,vec3(.333));alb=vec3(.985,.985,.98)*mix(.94,1.,mix(1.,ghost,dens));}\n' +
  ' float f1=fibre(vec2(x,py)),f2=fibre(vec2(x,py)+vec2(-.7,-.7));\n' +
  ' vec3 Nc=N;{vec2 cp=vec2(x*.0052,py*.0075);float c1=vn(cp+3.)-.5,c2=vn(cp*2.7+11.)-.5;Nc.y+=(c1*.085+c2*.04)*bend;Nc.x+=(vn(cp.yx*1.6+5.)-.5)*.07*bend;Nc=normalize(Nc);}\n' +
  ' float E=irr(Nc,front?vR.x:1.,front?vR.z:1.)*(1.-.03*bend*x/uT.w);\n' +
  ' E+=(f1-f2)*.030*bend*(1.-.6*smoothstep(1.,2.5,fw));E*=1.-.085*vR.y;\n' +
  // light through the sheet where it stands clear
  ' float Eb=irr(-N,1.,1.);E+=uE.w*.17*max(Eb-.3,0.)*bend;\n' +
  ' E=min(E,1.);\n' +
  ' vec3 lin=toLin(alb)*E*mix(vec3(1.),vec3(.955,.985,1.025),smoothstep(0.,.5,1.-E));\n' +
  // the coating: a broad, low sheen. Zero on the flat so the type there matches the page
  ' vec3 H=normalize(uS+V);float nh=max(dot(Nc,H),0.);float s=pow(nh,70.);float s0=pow(max(H.z,0.),70.);\n' +
  ' float rows=1.+.18*sin(py/uD.y*6.2832)*step(fw,1.6);\n' +
  ' float sh=max(s-s0,0.)*smoothstep(.02,.2,tilt);lin+=vec3(.97,.985,1.)*sh*(front?mix(.02,.085*rows,inkv):.015);\n' +
  ' float fres=pow(1.-abs(dot(N,V)),4.);lin+=vec3(.82,.86,.90)*fres*.16;\n' +
  // cut edges
  ' float oe=max(-x,x-uT.w);float ed=min(x,uT.w-x);float ee=1.-smoothstep(.0,1.1,ed);float eb=1.-smoothstep(0.,1.2,uE.z-py);lin*=1.-.16*max(ee*bend,eb);\n' +
  ' float a=smoothstep(uE.x,uE.x+uE.y,py);\n' +
  ' vec3 c=toS(lin);if(oe>0.){float ha=mix(.12,.20,bend)*a;o=vec4(vec3(.082,.09,.106)*ha,ha);return;}o=vec4(c*a,a);}';

var SOLID_V = HEAD + CAM + 'in vec3 aP;in vec3 aN;out vec3 vP;out vec3 vN;void main(){vP=aP;vN=aN;gl_Position=project(aP);}';
var SOLID_F = HEAD + LIGHT + 'in vec3 vP;in vec3 vN;out vec4 o;uniform vec4 uA;uniform vec4 uB;uniform vec4 uCam;uniform int uKind;\n' +
  // uA: axis y, axis z, outer r, core r   uB: wrap thickness, phi, sheet width, aux
  'void main(){vec3 N=normalize(vN);vec3 V=normalize(vec3(uCam.xy,uCam.z)-vP);vec2 q=vP.yz-uA.xy;float r=length(q),an=atan(q.y,q.x);vec3 alb=vec3(.97);float ao=1.;float E;\n' +
  ' float gnd=smoothstep(0.,uA.z*1.1,vP.z);\n' +
  ' if(uKind==0){alb=vec3(.965,.968,.972);ao=mix(.28,1.,gnd)*.55;E=irr(N,ao,.25);}\n' +
  ' else if(uKind==1){\n' +                                           // the end of the roll: the edges of the wraps
  '  float tn=(uA.z-r)/uB.x+(an+uB.y)/6.28318;float w=fwidth(tn);float id=floor(tn);float f=fract(tn);\n' +
  '  float ln=1.-smoothstep(0.,.20+w,min(f,1.-f));ln*=1.-smoothstep(.35,.9,w);\n' +
  '  float lay=h21(vec2(id,3.7))-.5;float fine=vn(vec2(tn*5.3,1.5))-.5;\n' +
  '  float dent=.5+.5*sin(an*1.-uB.y+.8+tn*.25);\n' +
  '  alb=vec3(.955,.958,.962)*(1.-.17*ln+.05*lay*(1.-smoothstep(.3,1.,w))+.05*fine)*(1.-.05*dent);\n' +
  '  ao=mix(.42,1.,gnd)*mix(.75,1.,smoothstep(uA.w,uA.w+7.,r));\n' +
  '  E=irr(N,ao,1.)*1.18+.10;E*=1.-.25*smoothstep(uA.z-1.6,uA.z,r);}\n' +
  ' else if(uKind==2){float hel=fract((vP.x*.5+(an+uB.y)*uA.z)/23.);float ln=smoothstep(.03,.0,abs(hel-.5)-.012);alb=vec3(.83,.82,.805)*(1.-.15*ln)*(1.+.05*(vn(vP.xy*vec2(.5,2.))-.5));ao=mix(.35,1.,gnd);E=irr(N,ao,1.);}\n' +
  ' else if(uKind==3){alb=vec3(.80,.79,.775)*(.95+.1*h21(floor(vec2(r*2.,an*9.))));ao=mix(.5,1.,gnd);E=irr(N,ao,1.)*1.0+.04;}\n' +
  ' else {float d=smoothstep(uA.w*1.0,uA.w*.2,r);alb=vec3(.33,.33,.335)*mix(1.,.35,d);E=.55;}\n' +
  ' o=vec4(toS(toLin(alb)*min(E,1.)),1.);}';

var SHAD_V = HEAD + 'in vec3 aP;uniform vec4 uBox;uniform vec3 uDir[16];flat out int vI;out float vZ;void main(){vZ=aP.z;vec3 d=uDir[gl_InstanceID];vec2 q=aP.xy-d.xy/d.z*aP.z;gl_Position=vec4(q.x/uBox.x*2.-1.,1.-q.y/uBox.y*2.,0.,1.);vI=gl_InstanceID;}';
var SHAD_F = HEAD + 'flat in int vI;in float vZ;layout(location=0)out vec4 a;layout(location=1)out vec4 b;layout(location=2)out vec4 c;layout(location=3)out vec4 d;void main(){if(vZ<.3)discard;vec4 v=vec4(vI%4==0,vI%4==1,vI%4==2,vI%4==3);int g=vI/4;a=g==0?v:vec4(0);b=g==1?v:vec4(0);c=g==2?v:vec4(0);d=g==3?v:vec4(0);}';
var QUAD_V = HEAD + 'out vec2 uv;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);uv=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
var SUM_F = HEAD + 'in vec2 uv;out vec4 o;uniform sampler2D a,b,c,d,e,f,g,h;uniform float uN;void main(){vec4 q=vec4(.25);float s=dot(texture(a,uv),q)+dot(texture(b,uv),q)+dot(texture(c,uv),q)+dot(texture(d,uv),q);s+=dot(texture(e,uv),q)+dot(texture(f,uv),q)+dot(texture(g,uv),q)+dot(texture(h,uv),q);o=vec4(s/(4.*uN));}';
/* the plane the paper lies on: shadow over the page, and paper not yet inked over type that has passed the head */
var PLANE_F = HEAD + LIGHT + 'in vec2 uv;out vec4 o;uniform sampler2D uKey,uDome,uDev;uniform vec4 uBox;uniform vec4 uD;uniform vec4 uE;uniform vec4 uM;uniform vec2 uPx;\n' +
  // uM: margin x, sheet w, seam y (canvas px), paperY(rel) of canvas top
  'float blur(sampler2D t,vec2 u,float r){vec2 p=r/vec2(textureSize(t,0));return texture(t,u).r*.2+(texture(t,u+vec2(p.x,0.)).r+texture(t,u-vec2(p.x,0.)).r+texture(t,u+vec2(0.,p.y)).r+texture(t,u-vec2(0.,p.y)).r)*.12+(texture(t,u+p).r+texture(t,u-p).r+texture(t,u+vec2(p.x,-p.y)).r+texture(t,u+vec2(-p.x,p.y)).r)*.08;}\n' +
  'void main(){vec2 p=vec2(uv.x,1.-uv.y)*uBox.xy;float key=blur(uKey,uv,2.6)*.55+blur(uKey,uv,1.1)*.45,dome=blur(uDome,uv,2.3)*.6+blur(uDome,uv,1.2)*.4;\n' +
  ' vec2 ed=min(p,uBox.xy-p);float fd=smoothstep(0.,46.+uPx.y,ed.y)*smoothstep(0.,46.,ed.x*1.5);dome*=fd;key*=fd;{float ins=step(uM.x,p.x)*step(p.x,uM.x+uM.y)*step(p.y,uM.z);dome*=1.-ins;key*=1.-ins;}float E=(uK.x*(1.-dome*.92)+uK.y*(1.-key)*1.)/(uK.x+uK.y);E=max(E,.02);float sa=1.-pow(E,1./2.2);sa=clamp(sa*uPx.x+(h21(p*3.7)-.5)*.006*step(.002,sa),0.,1.);\n' +
  ' float py=uM.w+p.y,x=p.x-uM.x;float wa=0.;\n' +
  ' if(x>0.&&x<uM.y&&p.y<uM.z){float k=(uD.x-py)/uD.y;float dv=k<0.?0.:k>=uD.z-.5?1.:texture(uDev,vec2((floor(k)+.5)/uD.z,.5)).r;\n' +
  '  if(dv<.999){float band=abs(fract(py/uD.y)-.5)*2.;float ew=.12+.5/uD.w/uD.y;float cov=smoothstep(band-ew,band+ew,dv*1.55);cov=mix(cov,1.,smoothstep(.72,1.,dv));wa=1.-cov*mix(.42,1.,smoothstep(0.,.9,dv))*smoothstep(.0,.09,dv);}}\n' +
  ' vec3 sc=vec3(.055,.07,.095);o=vec4(vec3(wa)*(1.-sa)+sc*sa,wa+sa-wa*sa);}';

var SHEET_DEFS = { sheet: [SHEET_V, SHEET_F, ['aP', 'aQ', 'aR']], solid: [SOLID_V, SOLID_F, ['aP', 'aN']], shad: [SHAD_V, SHAD_F, ['aP']], sum: [QUAD_V, SUM_F, []], plane: [QUAD_V, PLANE_F, []] };

/* ------------------------------------------------------------------ GL context */
var QUALITY = 1;
function GLX(canvas) {
  var gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: true, depth: true, stencil: false, preserveDrawingBuffer: false, powerPreference: 'low-power', desynchronized: false });
  if (!gl) return null;
  var G = { gl: gl, lost: false };
  /* programs are compiled off the main thread where the browser can, and nothing asks for a result before it is there */
  G.compile = function (defs, then, fail) {
    var list = [], par = null, tasks = [function () { par = gl.getExtension('KHR_parallel_shader_compile'); }];
    Object.keys(defs).forEach(function (k) { tasks.push(function () { var d = defs[k], p = gl.createProgram(), v = gl.createShader(gl.VERTEX_SHADER), f = gl.createShader(gl.FRAGMENT_SHADER); gl.shaderSource(v, d[0]); gl.compileShader(v); gl.shaderSource(f, d[1]); gl.compileShader(f); gl.attachShader(p, v); gl.attachShader(p, f); d[2].forEach(function (n, i) { gl.bindAttribLocation(p, i, n); }); gl.linkProgram(p); list.push([k, p, v, f]); }); });
    tasks.push(poll); chain(tasks, fail);
    function poll() {
      if (gl.isContextLost()) return;
      if (par && !manual && !list.every(function (q) { return gl.getProgramParameter(q[1], par.COMPLETION_STATUS_KHR); })) { setTimeout(poll, 12); return; }
      chain(list.map(function (q) { return function () { var p = q[1], u = {}, n, i, a; if (gl.isContextLost()) return; if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('paper: ' + q[0] + ' ' + gl.getProgramInfoLog(p) + gl.getShaderInfoLog(q[2]) + gl.getShaderInfoLog(q[3])); n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (i = 0; i < n; i++) { a = gl.getActiveUniform(p, i); u[a.name.replace('[0]', '')] = gl.getUniformLocation(p, a.name); } G[q[0]] = { p: p, u: u }; }; }).concat([function () { if (!gl.isContextLost()) then(); }]), fail);
    }
  };
  G.build = function () {
    G.vbS = gl.createBuffer(); G.ibS = gl.createBuffer(); G.vaS = gl.createVertexArray(); gl.bindVertexArray(G.vaS); gl.bindBuffer(gl.ARRAY_BUFFER, G.vbS); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, G.ibS);
    [[0, 3, 0], [1, 4, 12], [2, 3, 28]].forEach(function (a) { gl.enableVertexAttribArray(a[0]); gl.vertexAttribPointer(a[0], a[1], gl.FLOAT, false, 40, a[2]); });
    G.vaSh = gl.createVertexArray(); gl.bindVertexArray(G.vaSh); gl.bindBuffer(gl.ARRAY_BUFFER, G.vbS); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, G.ibS); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 40, 0);
    G.vbB = gl.createBuffer(); G.vaB = gl.createVertexArray(); gl.bindVertexArray(G.vaB); gl.bindBuffer(gl.ARRAY_BUFFER, G.vbB); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12);
    G.va0 = gl.createVertexArray(); gl.bindVertexArray(null);
    G.dev = tex(gl.LINEAR); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, DEVN, 1, 0, gl.RED, gl.UNSIGNED_BYTE, null);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    G.key = null; G.dome = null; G.ring = null;
  };
  function tex(f, wrapT) { var t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrapT || gl.CLAMP_TO_EDGE); return t; }
  G.tex = tex;
  function target(w, h, n) { var T = { w: w, h: h, t: [], f: [] }, k, f; for (k = 0; k < n; k++) { T.t[k] = tex(gl.LINEAR); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); }
    for (k = 0; k < n / 4; k++) { f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); for (var j = 0; j < 4; j++) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + j, gl.TEXTURE_2D, T.t[k * 4 + j], 0); gl.drawBuffers([0, 1, 2, 3].map(function (q) { return gl.COLOR_ATTACHMENT0 + q; })); T.f[k] = f; }
    T.s = tex(gl.LINEAR); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R8, w, h); T.sf = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, T.sf); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, T.s, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null); return T; }
  function drop(T) { if (!T) return; T.t.forEach(function (x) { gl.deleteTexture(x); }); T.f.forEach(function (x) { gl.deleteFramebuffer(x); }); gl.deleteTexture(T.s); gl.deleteFramebuffer(T.sf); }
  G.sizeShadow = function (w, h, q) { var kw = Math.max(8, Math.round(w * q)), kh = Math.max(8, Math.round(h * q)), dw = Math.max(8, Math.round(w * .25)), dh = Math.max(8, Math.round(h * .25)); if (G.key && G.key.w === kw && G.key.h === kh) return; drop(G.key); drop(G.dome); G.key = target(kw, kh, 8); G.dome = target(dw, dh, 16); };
  G.fixShadow = function (kw, kh, dw, dh) { if (kw) { drop(G.key); G.key = target(kw, kh, 8); } if (dw) { drop(G.dome); G.dome = target(dw, dh, 16); } };
  return G;
}

/* light samples: a disc around the key, a cosine dome */
var KEYDIR = [], DOMEDIR = [];
(function () {
  var L = LOOK.C, u = norm([L[2], 0, -L[0]]), v = [L[1] * u[2] - L[2] * u[1], L[2] * u[0] - L[0] * u[2], L[0] * u[1] - L[1] * u[0]], i, r, a, d, rad = .27;
  for (i = 0; i < 32; i++) { r = Math.sqrt((i + .5) / 32) * rad; a = i * 2.399963; d = norm([L[0] + (u[0] * Math.cos(a) + v[0] * Math.sin(a)) * r, L[1] + (u[1] * Math.cos(a) + v[1] * Math.sin(a)) * r, L[2] + (u[2] * Math.cos(a) + v[2] * Math.sin(a)) * r]); KEYDIR.push(d[0], d[1], d[2]); }
  for (i = 0; i < 64; i++) { r = Math.sqrt((i + .5) / 64) * .86; a = i * 2.399963 + .4; DOMEDIR.push(r * Math.cos(a), r * Math.sin(a), Math.sqrt(1 - r * r)); }
})();

KEYDIR = new Float32Array(KEYDIR); DOMEDIR = new Float32Array(DOMEDIR);
/* soft shadow on the plane: the geometry thrown along many light directions, one channel each, and averaged */
function shadows(G, T, dirs, w, h, occluders) {
  var gl = G.gl, P = G.shad, k, i; gl.useProgram(P.p); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendEquation(gl.MAX); gl.blendFunc(gl.ONE, gl.ONE); gl.viewport(0, 0, T.w, T.h); gl.uniform4f(P.u.uBox, w, h, 0, 0); gl.clearColor(0, 0, 0, 0);
  var NF = QUALITY < 1 ? 2 : T.f.length; for (k = 0; k < NF; k++) { gl.bindFramebuffer(gl.FRAMEBUFFER, T.f[k]); gl.clear(gl.COLOR_BUFFER_BIT); gl.uniform3fv(P.u.uDir, dirs.subarray(k * 48, k * 48 + 48)); occluders(); }
  gl.blendEquation(gl.FUNC_ADD); gl.bindFramebuffer(gl.FRAMEBUFFER, T.sf); gl.clear(gl.COLOR_BUFFER_BIT); gl.useProgram(G.sum.p); gl.bindVertexArray(G.va0); var pairs = NF / 2;
  gl.uniform1f(G.sum.u.uN, 2 * pairs); for (i = 0; i < 8; i++) gl.uniform1i(G.sum.u['abcdefgh'[i]], i);
  for (k = 0; k < pairs; k++) { for (i = 0; i < 8; i++) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, T.t[k * 8 + i]); } gl.drawArrays(gl.TRIANGLES, 0, 3); }
}

/* ------------------------------------------------------------------ reading the page: what is printed, and where */
function collect(root, X0, Y0, W, L, skip) {
  var ops = [], sx = window.scrollX, sy = window.scrollY, range = document.createRange(), mctx = collect.ctx, fcache = {};
  function add(o) { if (o.y + o.h < -4 || o.y > L + 4 || o.x + o.w < 0 || o.x > W) return; ops.push(o); }
  function box(r) { return { x: r.left + sx - X0, y: r.top + sy - Y0, w: r.width, h: r.height }; }
  function fontOf(cs) { var key = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily, f = fcache[key]; if (!f) { mctx.font = key; var m = mctx.measureText('Hx'); f = fcache[key] = { font: key, a: m.fontBoundingBoxAscent, d: m.fontBoundingBoxDescent }; } return f; }
  function text(str, b, cs, f) { var ra = Math.round(f.a), rd = Math.round(f.d), base = Math.abs(b.h - ra - rd) < .75 ? b.y + ra : b.y + f.a * b.h / (f.a + f.d); add({ k: 't', x: b.x, y: b.y - 4, w: b.w + 8, h: b.h + 8, s: str, base: base, font: f.font, ls: cs.letterSpacing === 'normal' ? '0px' : cs.letterSpacing, c: cs.color }); }
  function visible(c) { return c && c !== 'transparent' && !/^rgba\(.*, 0\)$/.test(c); }
  function fill(cs, b) {
    if (visible(cs.backgroundColor) && cs.display !== 'inline') add({ k: 'r', x: b.x, y: b.y, w: b.w, h: b.h, c: cs.backgroundColor, rad: parseFloat(cs.borderTopLeftRadius) || 0 });
    var g = /^repeating-linear-gradient\(90deg, (rgba?\([^)]*\)) 0(?:px|%), rgba?\([^)]*\) ([\d.]+)px, .*? ([\d.]+)px\)/.exec(cs.backgroundImage);
    if (g) { var off = parseFloat(cs.backgroundPositionX) || 0; add({ k: 'd', x: b.x + off, y: b.y, w: b.w - off, h: b.h, c: g[1], on: +g[2], per: +g[3] }); }
  }
  (function walk(el) {
    if (el.nodeType !== 1 || (skip && skip(el))) return;
    var cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') return;
    if (cs.position === 'absolute' && cs.width === '1px' && cs.height === '1px') return;
    var b = box(el.getBoundingClientRect()), hit = b.x + b.w > 0 && b.x < W, i;
    if (hit && el !== root) {
      fill(cs, b);
      var bt = parseFloat(cs.borderTopWidth); if (bt && cs.borderTopStyle === 'solid' && visible(cs.borderTopColor)) add({ k: 'r', x: b.x, y: b.y, w: b.w, h: bt, c: cs.borderTopColor, rad: 0 });
      var bb = parseFloat(cs.borderBottomWidth); if (bb && cs.borderBottomStyle === 'solid' && visible(cs.borderBottomColor)) add({ k: 'r', x: b.x, y: b.y + b.h - bb, w: b.w, h: bb, c: cs.borderBottomColor, rad: 0 });
      if (el.tagName === 'IMG' && el.complete && el.naturalWidth) add({ k: 'i', x: b.x, y: b.y, w: b.w, h: b.h, img: el, px: cs.imageRendering === 'pixelated' });
      ['::before', '::after'].forEach(function (p) { var ps = getComputedStyle(el, p), c = ps.content; if (c === '""' && ps.position === 'absolute' && ps.display !== 'none') { fill(ps, { x: b.x + parseFloat(ps.left), y: b.y + parseFloat(ps.top), w: parseFloat(ps.width), h: parseFloat(ps.height) }); } if (c && /^".+"$/.test(c) && ps.position === 'absolute') { var f = fontOf(ps); text(c.slice(1, -1), { x: b.x + (parseFloat(ps.left) || 0), y: b.y, w: f.a, h: b.h }, ps, f); } });
    }
    for (var n = el.firstChild; n; n = n.nextSibling) {
      if (n.nodeType === 1) walk(n);
      else if (n.nodeType === 3 && visible(cs.color) && /\S/.test(n.data)) {
        var re = /\S+/g, m, f = fontOf(cs), rs;
        while ((m = re.exec(n.data))) {
          range.setStart(n, m.index); range.setEnd(n, m.index + m[0].length); rs = range.getClientRects();
          if (rs.length === 1 && (cs.letterSpacing === 'normal' || 'letterSpacing' in mctx)) text(m[0], box(rs[0]), cs, f);
          else for (i = 0; i < m[0].length; i++) { range.setStart(n, m.index + i); range.setEnd(n, m.index + i + 1); rs = range.getClientRects(); if (rs.length) text(m[0][i], box(rs[0]), cs, f); }
        }
        if (cs.textDecorationLine && /underline/.test(cs.textDecorationLine)) { range.selectNodeContents(n); rs = range.getClientRects(); for (i = 0; i < rs.length; i++) { var q = box(rs[i]); add({ k: 'r', x: q.x, y: q.y + Math.round(f.a) + (parseFloat(cs.textUnderlineOffset) || 2), w: q.w, h: parseFloat(cs.textDecorationThickness) || 1, c: cs.color, rad: 0 }); } }
      }
    }
  })(root);
  return ops;
}
function paintOps(c, ops, y0, y1) {
  var i, o;
  for (i = 0; i < ops.length; i++) { o = ops[i]; if (o.y > y1 || o.y + o.h < y0) continue;
    if (o.k === 't') { c.font = o.font; if ('letterSpacing' in c) c.letterSpacing = o.ls; c.fillStyle = o.c; c.fillText(o.s, o.x, o.base); }
    else if (o.k === 'r') { c.fillStyle = o.c; if (o.rad) { c.beginPath(); c.roundRect(o.x, o.y, o.w, o.h, o.rad); c.fill(); } else c.fillRect(o.x, o.y, o.w, o.h); }
    else if (o.k === 'd') { c.fillStyle = o.c; for (var x = o.x; x < o.x + o.w; x += o.per) c.fillRect(x, o.y, Math.min(o.on, o.x + o.w - x), o.h); }
    else if (o.k === 'i') { c.imageSmoothingEnabled = !o.px; c.drawImage(o.img, o.x, o.y, o.w, o.h); }
  }
}

/* ------------------------------------------------------------------ the sheet's section: flat, up, over the roll.
   Curvature is a function of arc length, so length is kept and the surface stays developable. */
var DEVN = 256;
function Strip(n) { this.cap = n; this.n = 0; this.y = new Float32Array(n); this.z = new Float32Array(n); this.th = new Float32Array(n); this.s = new Float32Array(n); this.ao = new Float32Array(n); this.cav = new Float32Array(n); this.vis = new Float32Array(n).fill(1); }
function rollSection(S, o) {
  var R = o.R, al = o.alpha, Lf = o.Lf, Lr = Math.min(o.Lr, R * .95), Zc = o.Zc, Yc = o.Yc, i, k, M = 40, yA, zA, yC, zC, thc, Ls, tries = 0, h, t;
  for (;;) {
    yA = zA = 0; h = Lf / M; for (i = 0; i < M; i++) { t = al * ss5((i + .5) / M); yA += Math.cos(t) * h; zA += Math.sin(t) * h; }
    thc = al - Lr / (2 * R); yC = zC = 0; h = Lr / M; for (i = 0; i < M; i++) { k = (i + .5) * h; t = al - k * k / (2 * Lr * R); yC += Math.cos(t) * h; zC += Math.sin(t) * h; }
    Ls = (Zc + R * Math.cos(thc) - zA - zC) / Math.sin(al);
    if (Ls >= 0 || ++tries > 30) break; Lf *= .88; if (tries > 10) al *= .95;
  }
  Ls = Math.max(0, Ls);
  var yb = Yc - R * Math.sin(thc) - (yA + Ls * Math.cos(al) + yC), sT = Lf + Ls + Lr, psi = o.psiEnd, n = 0;
  var y = yb, z = 0, s = 0, th = 0;
  function put(cav) { S.y[n] = y; S.z[n] = z; S.th[n] = th; S.s[n] = yb + s; S.ao[n] = 1; S.cav[n] = cav; n++; }
  y = yb - o.over; s = -o.over; put(0); y = yb; s = 0;
  function run(len, cnt, fn, cavf) { var q, sub = 4, dh = len / (cnt * sub), a, b; for (a = 0; a < cnt; a++) { for (b = 0; b < sub; b++) { q = (a * sub + b + .5) * dh; t = fn(q); y += Math.cos(t) * dh; z += Math.sin(t) * dh; s += dh; } th = fn((a + 1) * len / cnt); put(cavf((a + 1) / cnt)); } }
  put(0);
  run(Lf, 26, function (q) { return al * ss5(q / Lf); }, function (k) { return ss(.15, .9, k); });
  if (Ls > .5) run(Ls, 5, function () { return al; }, function () { return 1; });
  run(Lr, 12, function (q) { return al - q * q / (2 * Lr * R); }, function (k) { return 1 - ss(0, .9, k); });
  var arc = Math.max(.01, (psi + thc) * R), left = o.end - (yb + s); if (left < arc) arc = Math.max(.01, left);
  run(arc, 60, function (q) { return thc - q / R; }, function () { return 0; });
  S.n = n; o.yb = yb; o.sT = sT; o.psiT = -thc; o.paperT = yb + sT;
  /* sky seen by the paper on the far side of the roll: the ground and the roll's own turn take it away */
  for (i = 0; i < n; i++) S.ao[i] = 1 - .16 * ss(.02, .9, i / 27) * (1 - ss(1, 1.6, i / 27)) * 0 - 0;
  return S;
}

/* ------------------------------------------------------------------ a strip of paper as a chain: lengths are kept, bending has a rest
   curvature (the set the roll left in it) and the air takes hold of its face. XPBD with small steps. */
function Chain(n, h) { this.n = n; this.h = h; this.y = new Float64Array(n); this.z = new Float64Array(n); this.py = new Float64Array(n); this.pz = new Float64Array(n); this.vy = new Float64Array(n); this.vz = new Float64Array(n); this.k0 = new Float64Array(n); this.fixed = 20; this.comp = 1; }
Chain.prototype.step = function (dt, sub, o) {
  var n = this.n, y = this.y, z = this.z, py = this.py, pz = this.pz, vy = this.vy, vz = this.vz, h = this.h, i, q, d = dt / sub, al = o.bend / (d * d), mu = o.mu;
  for (q = 0; q < sub; q++) {
    for (i = this.fixed; i < n; i++) {
      var a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), ty = y[b] - y[a], tz = z[b] - z[a], tl = Math.hypot(ty, tz) || 1, ny = -tz / tl, nz = ty / tl;
      vy[i] += o.gy * d; vz[i] += (z[i] < 3 && i < n * .5 ? o.gz * 14 : o.gz) * d;
      var vn = vy[i] * ny + vz[i] * nz, kn = 1 - Math.exp(-o.air * d), kt = 1 - Math.exp(-o.air * .12 * d), gnd = z[i] < 9 ? 1 + (9 - z[i]) * o.cush : 1, near = 1 - Math.exp(-o.air * gnd * d); kn = vn * nz < 0 ? Math.max(kn, near) : kn;
      vy[i] -= vy[i] * kt; vz[i] -= vz[i] * kt; vy[i] -= ny * vn * (kn - kt); vz[i] -= nz * vn * (kn - kt);
      py[i] = y[i]; pz[i] = z[i]; y[i] += vy[i] * d; z[i] += vz[i] * d;
    }
    for (i = 1; i < n - 1; i++) {                                   // bending towards the rest curvature
      var ay = y[i] - y[i - 1], az = z[i] - z[i - 1], by = y[i + 1] - y[i], bz = z[i + 1] - z[i], C = Math.atan2(ay * bz - az * by, ay * by + az * bz) - this.k0[i] * h;
      var la = ay * ay + az * az, lb = by * by + bz * bz, g0y = -(-az) / la * -1, g0z = -(ay) / la * -1;
      g0y = -az / la; g0z = ay / la; var g2y = -bz / lb, g2z = by / lb, g1y = -g0y - g2y, g1z = -g0z - g2z;
      var w0 = i - 1 < this.fixed ? 0 : 1, w1 = i < this.fixed ? 0 : 1, w2 = i + 1 < this.fixed ? 0 : 1;
      var den = w0 * (g0y * g0y + g0z * g0z) + w1 * (g1y * g1y + g1z * g1z) + w2 * (g2y * g2y + g2z * g2z); if (den < 1e-12) continue; var lam = -C / (den + al);
      y[i - 1] += w0 * lam * g0y; z[i - 1] += w0 * lam * g0z; y[i] += w1 * lam * g1y; z[i] += w1 * lam * g1z; y[i + 1] += w2 * lam * g2y; z[i + 1] += w2 * lam * g2z;
    }
    for (i = this.fixed; i < n; i++) if (z[i] < 0) { z[i] = 0; y[i] -= (y[i] - py[i]) * mu; }
    for (var it = 0; it < 2; it++) for (i = 0; i < n - 1; i++) { var ex = y[i + 1] - y[i], ez = z[i + 1] - z[i], l = Math.hypot(ex, ez) || 1e-9, wA = i < this.fixed ? 0 : 1, wB = i + 1 < this.fixed ? 0 : 1; if (!(wA + wB)) continue; var f = (l - h) / l / (wA + wB); y[i] += ex * f * wA; z[i] += ez * f * wA; y[i + 1] -= ex * f * wB; z[i + 1] -= ez * f * wB; }
    for (i = this.fixed; i < n; i++) { vy[i] = (y[i] - py[i]) / d; vz[i] = (z[i] - pz[i]) / d; }
  }
};
Chain.prototype.energy = function () { var e = 0, i; for (i = this.fixed; i < this.n; i++) e = Math.max(e, Math.abs(this.vy[i]) + Math.abs(this.vz[i])); return e; };
/* chain to strip: a smooth curve through the nodes, its own sky and its own shadow */
Chain.prototype.strip = function (S, s0, over, C) {
  var n = this.n, m = 2, i = 0, k, j, N = (n - 1) * m, r = 0, y = this.y, z = this.z, h = this.h;
  S.y[0] = y[0] - over; S.z[0] = 0; S.th[0] = 0; S.s[0] = s0 - over; S.ao[0] = S.vis[0] = 1; S.cav[0] = 0; r = 1;
  function cr(a, b, c, d, t) { return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t); }
  function cd(a, b, c, d, t) { return .5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * t + 3 * (3 * b - a - 3 * c + d) * t * t); }
  var prev = 0;
  for (k = 0; k <= N; k++) { i = Math.min(n - 2, Math.floor(k / m)); var t = k / m - i, a = Math.max(0, i - 1), d = Math.min(n - 1, i + 2);
    S.y[r] = cr(y[a], y[i], y[i + 1], y[d], t); S.z[r] = Math.max(0, cr(z[a], z[i], z[i + 1], z[d], t)); var ty = cd(y[a], y[i], y[i + 1], y[d], t), tz = cd(z[a], z[i], z[i + 1], z[d], t), th = Math.atan2(tz, ty); while (th - prev > PI) th -= 2 * PI; while (th - prev < -PI) th += 2 * PI; prev = th; S.th[r] = th; S.s[r] = s0 + (i + t) * h; S.cav[r] = ss(3, 16, S.z[r]) * .5; r++; }
  S.n = r;
  for (k = 1; k < 3; k++) for (i = 2; i < r - 1; i++) S.th[i] = (S.th[i - 1] + 2 * S.th[i] + S.th[i + 1]) / 4;
  for (i = 1; i < r; i++) { var ny = -Math.sin(S.th[i]), nz = Math.cos(S.th[i]), tyy = nz, tzz = -ny, aL = 1, aR = 1, block = 0;
    for (j = 1; j < r; j += 2) { if (Math.abs(j - i) < 3) continue; var dy = S.y[j] - S.y[i], dz = S.z[j] - S.z[i], l = Math.hypot(dy, dz); if (l < 2) continue; var up = (dy * ny + dz * nz) / l, al2 = (dy * tyy + dz * tzz) / l; if (up > 0) { var ce = Math.sqrt(Math.max(0, 1 - up * up)); if (al2 > 0) aR = Math.min(aR, ce); else aL = Math.min(aL, ce); }
      var cr2 = (dy * C[2] - dz * C[1]) / l, fw = dy * C[1] + dz * C[2]; if (fw > 3) block = Math.max(block, 1 - ss(.0, .34, Math.abs(cr2) - 3 / l)); }
    var far = ss(0, 60, S.s[i] - S.s[0]); S.ao[i] = 1 - far * .55 * (1 - (aL + aR) / 2); S.vis[i] = 1 - far * block * .72; }
  for (k = 0; k < 4; k++) for (i = 2; i < r - 1; i++) { S.ao[i] = (S.ao[i - 1] + 2 * S.ao[i] + S.ao[i + 1]) / 4; S.vis[i] = (S.vis[i - 1] + 2 * S.vis[i] + S.vis[i + 1]) / 4; }
};

/* ------------------------------------------------------------------ mount */
function mount(sheetEl, opts) {
  opts = opts || {};
  var root = opts.root || sheetEl.parentNode, reduce = global.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var done = function () { if (opts.ready) { var f = opts.ready; opts.ready = null; f(); } };
  var me = { cost: 0, state: 'boot', dead: false, sheet: sheetEl };
  var stage, veil, canvas, G, gl, tile, tctx, ops = [], W = 0, L = 0, X0 = 0, Y0 = 0, vw = 0, vh = 0, dpr = 1, ts = 1, cw = 0, ch = 0, M = 72, small = false;
  var strip = new Strip(160), strip2 = null, vbuf = new Float32Array(160 * 10 * 9), vcount = 0, icount = 0, icols = 0, irows = 0, ishad = 0;
  var TH = 128, RN = 8, owner = [], rowP = 2, rowT = null, front = 0, devb = new Uint8Array(DEVN);
  var R0 = 46, R1 = 15, GAP = 30, ALPHA = .72, Lf = 58, A = 360, B = 150, EYE = { x: 560, y: 420, d: 3400 };
  var Yc = 0, vY = 0, u = 0, du = 0, lift = 0, vlift = 0, t0 = -1, last = -1, Slast = 0, vS = 0, phi = 0, paperT = 0, R = R0, canvasTop = 0, sec = { over: 14, psiEnd: 3.5 };
  var SY = 0, docH = 0, limit = 0, seam = 0, vs0 = 0, phase = 'wait', needs = false, zAxis = 0;

  function destroy() { if (me.dead) return; me.dead = true; me.state = 'dead'; if (stage) stage.remove(); var i = live.indexOf(me); if (i >= 0) live.splice(i, 1); removeEventListener('scroll', onScroll); removeEventListener('resize', onResize); if (me.story) me.story.free(); if (ro) ro.disconnect(); done(); }
  me.destroy = destroy; var slow = 0, mid = 0, wasBusy = false;
  function guard(fn) { return function () { if (me.dead) return false; try { return fn.apply(null, arguments); } catch (e) { if (global.console) console.error('[paper]', e); destroy(); return false; } }; }

  canvas = document.createElement('canvas'); G = GLX(canvas);
  if (!G) { done(); return me; }
  var dbg = G.gl.getExtension('WEBGL_debug_renderer_info'), soft = dbg && /swiftshader|llvmpipe|software|basic render/i.test(G.gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL));
  if (soft && !manual && !opts.force) reduce = true;
  gl = G.gl;

  stage = document.createElement('div'); stage.className = 'paper-stage'; stage.setAttribute('aria-hidden', 'true');
  stage.style.cssText = 'position:absolute;pointer-events:none;z-index:4;overflow:hidden;overflow:clip;contain:layout style;';
  veil = document.createElement('div'); veil.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;will-change:transform'; var GR = opts.ground || groundOf(sheetEl); veil.innerHTML = '<i></i><i></i><i></i>'; [0, 1, 2].forEach(function (i) { veil.children[i].style.cssText = 'position:absolute;top:0;bottom:0;' + (i === 1 ? 'left:10px;right:20px;background:' + GR : (i ? 'right:0;width:20px;' : 'left:0;width:10px;') + 'background:linear-gradient(rgba(231,234,237,0),' + GR + ' 34px)'); });
  canvas.style.cssText = 'position:absolute;left:0;top:0;display:block;pointer-events:none;will-change:transform';
  var vclip = document.createElement('div'); vclip.style.cssText = 'position:absolute;overflow:hidden;overflow:clip;pointer-events:none;'; vclip.appendChild(veil);
  stage.appendChild(vclip); stage.appendChild(canvas);
  tile = document.createElement('canvas'); tile.style.cssText = 'position:absolute;left:0;top:0;visibility:hidden;width:1px;height:1px'; stage.appendChild(tile);
  tctx = tile.getContext('2d'); collect.ctx = collect.ctx || document.createElement('canvas').getContext('2d');
  function groundOf(el) { for (var e = el.parentNode; e && e.nodeType === 1; e = e.parentNode) { var c = getComputedStyle(e).backgroundColor; if (c && c !== 'transparent' && !/, 0\)$/.test(c)) return c; } return '#e7eaed'; }

  /* ---- measuring */
  function measure(part) {
    me.dirty = true; SY = scrollY; docH = document.documentElement.scrollHeight; var r = sheetEl.getBoundingClientRect(), rr = root.getBoundingClientRect();
    vw = document.documentElement.clientWidth; vh = window.innerHeight; dpr = Math.min(QUALITY < 1 ? 1.25 : 2, window.devicePixelRatio || 1);
    W = r.width; L = r.height; X0 = Math.round((r.left + scrollX) * dpr) / dpr; Y0 = Math.round((r.top + scrollY) * dpr) / dpr; small = vw < 620; scenic = vw <= 900;
    R0 = small ? 25 : clamp(vh * .056, 38, 50); R1 = small ? 10 : 15; GAP = small ? 14 : clamp(vh * .024, 16, 28); Lf = small ? 40 : 74; ALPHA = small ? .84 : .90; A = small ? 300 : 360; B = small ? 100 : 150;
    M = small ? Math.max(10, Math.min(40, X0)) : 80; EYE = small ? { x: 330, y: 360, d: 2600 } : { x: 1300, y: 800, d: 6000 };
    ts = dpr < 1.5 ? 2 : dpr; rowP = dpr < 1.5 ? 3 : 2;
    cw = Math.ceil(W + 2 * M); ch = A + B + 64;
    var sx = Math.round((rr.left + scrollX)), top = 200;
    stage.style.left = (X0 - M - rr.left - scrollX) + 'px'; stage.style.width = cw + 'px'; stage.style.top = (Y0 - rr.top - scrollY - top) + 'px'; var nx = root.nextElementSibling, nt = nx ? nx.getBoundingClientRect().top + scrollY - Y0 : L + Math.min(900, Math.max(0, docH - (Y0 + L))); limit = Math.floor((nt - 1.5) * dpr) / dpr; stage.style.height = (limit + top) + 'px';
    vclip.style.left = (M - 12) + 'px'; vclip.style.width = (W + 32) + 'px'; vclip.style.top = top + 'px'; vclip.style.height = (L + 16) + 'px'; veil.style.width = '100%'; veil.style.height = (L + 20) + 'px'; me.top = top;
    if (canvas.width !== Math.round(cw * dpr) || canvas.height !== Math.round(ch * dpr)) sizeCanvas();
    var tw = Math.ceil(W * ts), th = TH * ts; if (tile.width !== tw || tile.height !== th || !G.ring) { tile.width = tw; tile.height = th; if (G.ring) gl.deleteTexture(G.ring); G.ring = G.tex(gl.LINEAR, gl.REPEAT); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, tw, th * RN); }
    owner = []; pend = -1; if (part !== 1) read();
  }
  function read() {
    var rows = Math.ceil(L / rowP) + 8; if (!rowT || rowT.length !== rows) { var nt = new Float64Array(rows).fill(Infinity); if (rowT) for (var i = 0; i < rows; i++) nt[i] = i * rowP <= front ? -1e9 : Infinity; rowT = nt; }
    ops = collect(root, X0, Y0, W, L, skip); var lastInk = 0; ops.forEach(function (o) { lastInk = Math.max(lastInk, o.y + o.h); }); LF = clamp(L - lastInk - 6, small ? 84 : 120, small ? 150 : 240); sceneY = L; if (opts.story) { var bg = root.querySelector(opts.story.big); if (bg) { var br = bg.getBoundingClientRect(); sceneY = br.top + scrollY - Y0 - outE() - 90; me.bigBottom = br.bottom + scrollY - Y0; me.bigTop = br.top + scrollY - Y0; } var w0 = root.querySelector(opts.story.word), hd = opts.story.header && document.querySelector(opts.story.header); me.wordTop = w0 ? w0.getBoundingClientRect().top + scrollY : 1e9; me.headH = hd ? hd.offsetHeight : 0; }
  }
  function skip(el) { return el === stage || el === sheetEl || el._paperHold || el.hasAttribute('data-paper-skip'); }
  function sizeCanvas() { canvas.width = Math.round(cw * dpr); canvas.height = Math.round(ch * dpr); canvas.style.width = cw + 'px'; canvas.style.height = ch + 'px'; G.sizeShadow(cw, ch, small ? 1 : .75); }

  /* ---- the print, in tiles drawn once and kept in a ring. Ahead of need a tile is drawn in one frame and uploaded in the next */
  var pend = -1;
  function ensureTiles(a, b) { var i0 = Math.max(0, Math.floor(a / TH)), i1 = Math.floor(b / TH), i; for (i = i0; i <= i1; i++) if (owner[i % RN] !== i) { if (pend !== i) rasterTile(i); uploadTile(i); } }
  function prefetch(a, b) {
    if (pend >= 0) { uploadTile(pend); return true; }
    var i0 = Math.max(0, Math.floor(a / TH)), i1 = Math.floor(b / TH), i; for (i = i0; i <= i1; i++) if (owner[i % RN] !== i) { rasterTile(i); return true; }
    return false;
  }
  function rasterTile(i) {
    pend = i; var y0 = i * TH; tctx.setTransform(1, 0, 0, 1, 0, 0); tctx.fillStyle = '#fff'; tctx.fillRect(0, 0, tile.width, tile.height);
    tctx.setTransform(ts, 0, 0, ts, 0, -y0 * ts); tctx.textBaseline = 'alphabetic'; tctx.fontKerning = 'auto'; if ('textRendering' in tctx) tctx.textRendering = 'auto'; paintOps(tctx, ops, y0 - 2, y0 + TH + 2);
  }
  function uploadTile(i) { pend = -1; owner[i % RN] = i; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, G.ring); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, (i % RN) * TH * ts, gl.RGBA, gl.UNSIGNED_BYTE, tile); }

  /* ---- radius and turn from how much paper has left */
  function radius(used) { used = clamp(used, 0, L); return Math.sqrt(Math.max(R1 * R1, R0 * R0 - (R0 * R0 - R1 * R1) * used / L)); }
  function turn(r) { return 2 * (R0 - r) * L / (R0 * R0 - R1 * R1); }
  function wrapT() { return Math.max(2.2, PI * (R0 * R0 - R1 * R1) / L); }
  function rest(S) { return S - Y0 + vh - GAP - R; }
  var out = 0, dout = 0, scenic = false, sceneY = 0, tArr = -1e9;
  function outE() { return 2 * R0 + GAP + 70; }
  function wantOut(S, t) { if (!scenic) return 0; if (t - tArr < 420) return 0; return S - Y0 + vh > sceneY ? 0 : 1; }

  function section() {
    for (var i = 0; i < 2; i++) { R = radius(paperT); zAxis = R + lift; sec.R = R; sec.Zc = zAxis; sec.Yc = Yc; sec.alpha = ALPHA * clamp(.75 + .25 * R / R0, .7, 1); sec.Lf = Lf * clamp(.45 + .55 * R / R0, .4, 1); sec.Lr = R * .8; sec.end = L; rollSection(strip, sec); paperT = sec.paperT; }
    phi = turn(R); seam = sec.yb;
  }

  /* ---- time */
  var TAU = 78, ROCK = 15.5, ZETA = .34;
  function step(t) {
    var dt = last < 0 ? 1 / 60 : clamp((t - last) / 1000, .0005, .05), S = SY = scrollY, busy = false; if (me._skip) { dt = 1 / 60; me._skip = false; }
    last = t; var v = (S - Slast) / dt; Slast = S;
    if (phase === 'arrive') {
      busy = true; var e = (t - t0) / 1000, goal = rest(S);
      if (S - me.S0 > vh * .7) { lift = vlift = 0; phase = 'follow'; tArr = -1e9; Yc = rest(S); u = du = 0; vS = 0; return true; }
      /* it drops on to the desk, then the motor takes it */
      if (lift > 0 || vlift) { var g = me.lift0 * 18.4, n = 4, h = dt / n, i; for (i = 0; i < n; i++) { vlift -= g * h; lift += vlift * h; if (lift <= 0) { lift = 0; vlift = vlift < -60 ? -vlift * .14 : 0; } } }
      if (e > .42) {
        var span = me.span, dist = goal - Yc, cap = (inked(front) ? (small ? 1.12 : .92) : 1.4) * span / .86 * (1 + Math.min(3, Math.abs(v) / 1500)), acc = span * 9, dec = span * 4.2;
        cap = Math.min(cap, Math.sqrt(Math.max(0, 2 * dec * Math.max(0, dist)))); vY += clamp(cap - vY, -acc * 3 * dt, acc * dt);
        var tick = inked(front) ? 1 + .30 * Math.sin(2 * PI * 24 * e) : 1; Yc += Math.max(0, vY) * tick * dt;
        if (dist < .6 || Yc >= goal) { phase = 'follow'; tArr = t; u = Yc - goal; du = Math.min(150, vY * .4 + 70); vS = v; }
      } else Yc = me.start;
    } else if (phase === 'follow') {
      /* the roll is a mass on a damped mount: it answers a change of speed, never speed itself */
      var f = 1 - Math.exp(-dt / .035), v0 = vS; vS += (v - vS) * f; du -= (vS - v0) * .34; var ns = 4, hh = dt / ns, j, w = ROCK;
      for (j = 0; j < ns; j++) { var k = w * w * (1 + Math.pow(u / 30, 2)); du += (-k * u - 2 * ZETA * w * du) * hh; u += du * hh; }
      u = clamp(u, -46, 30); if (scenic) { var wo = wantOut(S, t); for (j = 0; j < ns; j++) { dout += ((wo - out) * 64 - dout * 15) * hh; out += dout * hh; } if (Math.abs(wo - out) > .002 || Math.abs(dout) > .02 || t - tArr < 500) busy = true; else { out = wo; dout = 0; } } else out = 0; Yc = rest(S) + u + out * outE();
      var hold = L - HOLD() + (sec.Yc - sec.paperT);
      if (sec.paperT && Yc > hold) { Yc = hold; if (u > 0) { u = 0; du = 0; } var atEnd = S + vh > docH - 2; if (Y0 + hold - S < vh * RELEASE || atEnd) { release(t); return true; } }
      if (Math.abs(u) > .04 || Math.abs(du) > .6 || Math.abs(v) > .5 || Math.abs(vS) > 4) busy = true; else { u = 0; du = 0; } me.hidden = out > .985 && !busy && false;
    }
    else if (phase === 'run') {
      busy = true; if (offscreen()) { finish(); return true; }
      vY += (RUN - vY * 1.1) * dt; Yc += vY * dt; if (L - sec.paperT - vY * dt < R1 * .72) detach(t);
    } else if (phase === 'free') {
      busy = true; if (offscreen()) { finish(); return true; }
      var age = (t - t1) / 1000; core.v += 1150 * dt; core.y += core.v * dt; if (core.y > L + R1 * .4) { core.vz -= 3400 * dt; core.z += core.vz * dt; } core.w += (core.v / R1 - core.w) * (1 - Math.exp(-dt / .16)); core.phi -= core.w * dt;
      stepChains(dt, age);
      if (core.on && (core.y - R1 > limit + 2 || core.z < -R1 * 3)) core.on = false;
      if (!core.on && age > 1.2 && (Math.max(cA.energy(), cB.energy()) < 1.2 || age > 5)) { phase = 'done'; B = Math.min(B, small ? 110 : 160); ch = A + B + 64; sizeCanvas(); me.dirty = true; }
    }
    return busy;
  }
  /* ---- the end of the roll */
  var RELEASE = .66, RUN = 900, t1 = 0, cA = null, cB = null, core = { on: false, y: 0, z: 0, vz: 0, v: 0, w: 0, phi: 0 }, LF = 240, stripR = new Strip(160);
  function HOLD() { return 2 * PI * R1 * 1.22 + 10; }
  function offscreen() { var b = Y0 + L - SY; return b < -120 || b > vh + 420; }
  function release(t) { phase = 'run'; vY = 0; u = du = 0; t1 = t; B = Math.max(B, Math.min(vh, limit - Yc + 60)); ch = A + B + 64; sizeCanvas(); me.anchor = Yc; }
  function chainSet(c, k, age) { var i, n = c.n, q = LF / 240, rel = age < .55 ? 1 : Math.exp(-Math.pow((age - .55) / 1.0, 1.6)), K = mix(1 / (150 * q), 1 / (27 * q), rel) * k, on = ss(0, .25, age), w; for (i = 0; i < n; i++) { w = i / (n - 1); c.k0[i] = mix(c.ki[i], K * ss(.30, .80, w) * (.6 + .5 * w), on); } }
  function detach(t) {
    var n = 57, h = LF / (n - 1), i, j, src = strip, base = L - LF;
    [cA, cB] = [new Chain(n, h), new Chain(n, h)];
    [cA, cB].forEach(function (c, q) { j = 0; for (i = 0; i < n; i++) { var s = base + i * h; if (s <= src.s[0]) { c.y[i] = s; c.z[i] = 0; } else { while (j < src.n - 2 && src.s[j + 1] < s) j++; var k = clamp((s - src.s[j]) / (src.s[j + 1] - src.s[j] || 1), 0, 1.6); c.y[i] = mix(src.y[j], src.y[j + 1], k); c.z[i] = mix(src.z[j], src.z[j + 1], k); } c.vz[i] = 0; }
      c.ki = new Float64Array(n); for (i = 1; i < n - 1; i++) { var ay = c.y[i] - c.y[i - 1], az = c.z[i] - c.z[i - 1], by = c.y[i + 1] - c.y[i], bz = c.z[i + 1] - c.z[i]; c.ki[i] = Math.atan2(ay * bz - az * by, ay * by + az * bz) / h; } });
    core.on = true; core.y = Yc; core.z = R1; core.vz = 0; core.v = vY; core.w = -vY / R1; core.phi = turn(R); phase = 'free'; t1 = t; front = L;
  }
  function stepChains(dt, age) {
    var o = { gy: 60, gz: -700, air: 5, cush: .35, bend: 4e-9, mu: .9 };
    [[cA, 1, 0], [cB, .90, .05]].forEach(function (p) { chainSet(p[0], p[1], Math.max(0, age - p[2])); p[0].step(dt, 24, o); });
  }
  function finish() {                                              // lie down at once: the resting curve, without the fall
    var n = 57, h = LF / (n - 1), i; [cA, cB] = [1, .88].map(function (k) { var c = new Chain(n, h), y = L - LF, z = 0, th = 0, w; for (i = 0; i < n; i++) { c.y[i] = y; c.z[i] = z; w = i / (n - 1); th += h * k * .40 / (150 * LF / 240) * ss(.30, .80, w) * (.6 + .5 * w); y += Math.cos(th) * h; z += Math.sin(th) * h; } c.ki = new Float64Array(n); return c; });
    core.on = false; front = L; seam = L - LF; sec.paperT = L; me.anchor = L; for (i = 0; i < rowT.length; i++) rowT[i] = -1e9; phase = 'done'; me.dirty = true; if (me.story) me.story.free(); B = small ? 110 : 160; ch = A + B + 64; sizeCanvas(); }
  var inkRows = null;
  function inked(py) { if (!inkRows || inkRows.ops !== ops) { inkRows = new Uint8Array(Math.ceil(L / 16) + 2); inkRows.ops = ops; ops.forEach(function (o) { for (var y = Math.max(0, o.y); y < Math.min(L, o.y + o.h); y += 8) inkRows[Math.floor(y / 16)] = 1; }); } return !!inkRows[clamp(Math.floor(py / 16), 0, inkRows.length - 1)]; }

  /* rows heated as the paper passes the head; each keeps the time it was printed */
  var PSI = .92, psiNow = .92;
  function print(t) {
    if (phase === 'arrive') { if (!vY) return false; psiNow = mix(.08, PSI, ss(0, 170, Yc - me.start)); } else psiNow = PSI; var f = Math.min(L, sec.paperT + (psiNow - sec.psiT) * R), i, n0 = Math.ceil(front / rowP), n1 = Math.floor(f / rowP), m = n1 - n0, busy = false;
    if (f > front) { for (i = n0; i <= n1 && i < rowT.length; i++) rowT[i] = t - (m > 0 ? (n1 - i) / (m + 1) * 16 : 0); front = f; }
    var top = Math.floor(front / rowP); for (i = 0; i < DEVN; i++) { var r = top - i, a = r < 0 ? 1e9 : t - rowT[r], d = a < 0 ? 0 : 1 - Math.exp(-a / TAU); if (d > .995 || i === DEVN - 1) d = 1; else if (r >= 0) busy = true; devb[i] = d * 255; }
    return busy;
  }

  /* ---- drawing */
  function strips(SL, SR, cols) {
    var n = SL.n, i, c, o = 0, ct = canvasTop, kx, x, need = n * cols * 10; if (vbuf.length < need) vbuf = new Float32Array(need);
    var base = Math.floor(Math.max(0, seam) / (TH * RN)) * TH * RN; me.base = base;
    for (i = 0; i < n; i++) for (c = 0; c < cols; c++) { kx = c / (cols - 1); x = -.5 + kx * (W + 1);
      vbuf[o++] = x + M; vbuf[o++] = mix(SL.y[i], SR.y[i], kx) - ct; vbuf[o++] = mix(SL.z[i], SR.z[i], kx);
      vbuf[o++] = mix(SL.th[i], SR.th[i], kx); vbuf[o++] = SL.s[i] - base; vbuf[o++] = x; vbuf[o++] = -(SR.z[i] - SL.z[i]) / W * Math.cos(SL.th[i]); vbuf[o++] = mix(SL.ao[i], SR.ao[i], kx); vbuf[o++] = SL.cav[i]; vbuf[o++] = mix(SL.vis[i], SR.vis[i], kx); }
    gl.bindBuffer(gl.ARRAY_BUFFER, G.vbS); gl.bufferData(gl.ARRAY_BUFFER, vbuf.subarray(0, o), gl.DYNAMIC_DRAW);
    for (i = 0; i < n && Math.max(SL.z[i], SR.z[i]) < .9; i++); ishad = Math.min(n - 1, i) * (cols - 1) * 6;
    if (icols !== cols || irows !== n) { var ib = new Uint16Array((n - 1) * (cols - 1) * 6), q = 0; for (i = 0; i < n - 1; i++) for (c = 0; c < cols - 1; c++) { var a = i * cols + c; ib[q++] = a; ib[q++] = a + cols; ib[q++] = a + 1; ib[q++] = a + 1; ib[q++] = a + cols; ib[q++] = a + cols + 1; } gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, G.ibS); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ib, gl.DYNAMIC_DRAW); icols = cols; irows = n; icount = q; }
  }
  var solids = [], sbuf = new Float32Array(6 * 6 * 400);
  function buildSolids(list) {          // cylinders and discs for the body of the roll and its core
    var o = 0, i, N = 72, a0, a1, parts = [];
    function vtx(x, y, z, nx, ny, nz) { sbuf[o++] = x + M; sbuf[o++] = y - canvasTop; sbuf[o++] = z; sbuf[o++] = nx; sbuf[o++] = ny; sbuf[o++] = nz; }
    list.forEach(function (d) { var f = o / 6;
      for (i = 0; i < N; i++) { a0 = i / N * 2 * PI; a1 = (i + 1) / N * 2 * PI; var c0 = Math.cos(a0), s0 = Math.sin(a0), c1 = Math.cos(a1), s1 = Math.sin(a1);
        if (d.t === 'cyl') { vtx(d.x0, d.y + d.r * c0, d.z + d.r * s0, 0, c0, s0); vtx(d.x1, d.y + d.r * c0, d.z + d.r * s0, 0, c0, s0); vtx(d.x0, d.y + d.r * c1, d.z + d.r * s1, 0, c1, s1); vtx(d.x0, d.y + d.r * c1, d.z + d.r * s1, 0, c1, s1); vtx(d.x1, d.y + d.r * c0, d.z + d.r * s0, 0, c0, s0); vtx(d.x1, d.y + d.r * c1, d.z + d.r * s1, 0, c1, s1); }
        else { vtx(d.x1, d.y + d.r0 * c0, d.z + d.r0 * s0, 1, 0, 0); vtx(d.x1, d.y + d.r * c0, d.z + d.r * s0, 1, 0, 0); vtx(d.x1, d.y + d.r0 * c1, d.z + d.r0 * s1, 1, 0, 0); vtx(d.x1, d.y + d.r0 * c1, d.z + d.r0 * s1, 1, 0, 0); vtx(d.x1, d.y + d.r * c0, d.z + d.r * s0, 1, 0, 0); vtx(d.x1, d.y + d.r * c1, d.z + d.r * s1, 1, 0, 0); } }
      parts.push({ f: f, n: o / 6 - f, d: d }); });
    gl.bindBuffer(gl.ARRAY_BUFFER, G.vbB); gl.bufferData(gl.ARRAY_BUFFER, sbuf.subarray(0, o), gl.DYNAMIC_DRAW); solids = parts;
  }
  function occluders() { gl.bindVertexArray(G.vaSh); if (icount > ishad) gl.drawElementsInstanced(gl.TRIANGLES, icount - ishad, gl.UNSIGNED_SHORT, ishad * 2, 16); if (solids.length) { gl.bindVertexArray(G.vaB); solids.forEach(function (q) { gl.drawArraysInstanced(gl.TRIANGLES, q.f, q.n, 16); }); } }
  function draw() {
    if (G.lost) return;
    var ex = W + EYE.x + M, ey = SY - Y0 + vh + EYE.y - canvasTop, base = me.base, i;
    gl.activeTexture(gl.TEXTURE0);
    shadows(G, G.key, KEYDIR, cw, ch, occluders); shadows(G, G.dome, DOMEDIR, cw, ch, occluders);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clearDepth(1); gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, G.dev); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, DEVN, 1, gl.RED, gl.UNSIGNED_BYTE, devb);
    function light(P) { gl.uniform3fv(P.u.uL, LOOK.L); gl.uniform3fv(P.u.uS, LOOK.S); gl.uniform2f(P.u.uK, LOOK.ka, LOOK.kd); gl.uniform4f(P.u.uCam, ex, ey, EYE.d, 0); gl.uniform4f(P.u.uBox, cw, ch, 0, 900); }
    var fr = Math.floor(front / rowP) * rowP + rowP - .001;
    gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    var P = G.plane; gl.useProgram(P.p); light(P); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, G.key.s); gl.uniform1i(P.u.uKey, 0); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, G.dome.s); gl.uniform1i(P.u.uDome, 1); gl.uniform1i(P.u.uDev, 2);
    gl.uniform4f(P.u.uD, fr - base, rowP, DEVN, dpr); gl.uniform4f(P.u.uM, M, W, seam - canvasTop, canvasTop - base); gl.uniform2f(P.u.uPx, 1 - ss(0, (me.lift0 || 430) * .62, lift), 130 * ss(0, 90, lift)); gl.bindVertexArray(G.va0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    P = G.solid; gl.useProgram(P.p); light(P); gl.bindVertexArray(G.vaB);
    solids.forEach(function (s) { var d = s.d; gl.uniform1i(P.u.uKind, d.k); gl.uniform4f(P.u.uA, d.y - canvasTop, d.z, d.R, d.rc); gl.uniform4f(P.u.uB, wrapT(), d.phi, W, 0); gl.drawArrays(gl.TRIANGLES, s.f, s.n); });
    P = G.sheet; gl.useProgram(P.p); light(P); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, G.ring); gl.uniform1i(P.u.uTex, 0); gl.uniform1i(P.u.uDev, 2);
    gl.uniform4f(P.u.uT, tile.width, TH * RN * ts, ts, W); gl.uniform4f(P.u.uD, fr - base, rowP, DEVN, dpr); gl.uniform4f(P.u.uE, seam - sec.over - base, sec.over - 2, L - base, phase === 'free' || phase === 'done' ? 1 : 0); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, G.key.s); gl.uniform1i(P.u.uKey, 1); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, G.dome.s); gl.uniform1i(P.u.uDome, 3);
    gl.bindVertexArray(G.vaS); gl.drawElements(gl.TRIANGLES, icount, gl.UNSIGNED_SHORT, 0); gl.bindVertexArray(null);
  }

  /* ---- one frame */
  function place() {
    var an = phase === 'free' || phase === 'run' || phase === 'done' ? (me.anchor === undefined ? L : me.anchor) : Yc; canvasTop = Math.floor((an - A + Y0) / 64) * 64 - Y0;
    canvas.style.transform = 'translate(0px,' + (canvasTop + me.top) + 'px)';
    var sv = clamp(Math.max(seam, vs0), -40, L + 4); vs0 = seam; veil.style.transform = 'translate(0px,' + sv + 'px)';
  }
  var frameFn = guard(function (t) {
    if (phase === 'wait' || phase === 'gone') return false; me.ran = true; if (phase === 'done') { if (me.story && me.story.busy()) me.story.tick(t, front, SY); if (!me.dirty) return !!(me.story && me.story.busy()); me.dirty = false; }
    if (!manual && last > 0 && wasBusy && phase !== 'done') { if (t - last > 42 && t - last < 400) { if (++slow > 14) { destroy(); return false; } } else slow = Math.max(0, slow - 1); if (t - last > 24 && t - last < 400) { if (++mid > 24 && QUALITY === 1) { QUALITY = .5; me.dirty = true; canvas.width = 1; measure(); } } else mid = Math.max(0, mid - 1); }
    var busy = step(t), free = phase === 'free' || phase === 'done', d = [];
    if (!free) section(); else { cA.strip(strip, L - LF, sec.over, LOOK.C); cB.strip(stripR, L - LF, sec.over, LOOK.C); seam = L - LF; sec.paperT = L; }
    if (print(t)) busy = true; place();
    if (phase === 'follow' && Y0 + seam - SY > vh + 12) { veil.style.visibility = ''; if (me.story) me.story.tick(t, front, SY); return busy; }
    ensureTiles(seam - 20, Math.min(L - 1, sec.paperT + R * 3.4)); if (!free && prefetch(sec.paperT, Math.min(L - 1, sec.paperT + R * 3.4 + TH * 2.4))) busy = true;
    strips(strip, free ? stripR : strip, free ? 12 : 2);
    if (free) { if (core.on) d = coreSolids(core.y, core.z, core.phi); }
    else if (L - sec.paperT < 2 * PI * R) d = coreSolids(Yc, zAxis, phi).concat(R > R1 + .5 ? [{ t: 'disc', k: 1, x1: W, y: Yc, z: zAxis, r0: R1, r: R, R: R, rc: R1, phi: phi }] : []);
    else d = [{ t: 'cyl', k: 0, x0: 0, x1: W, y: Yc, z: zAxis, r: R - .8, R: R, rc: R1, phi: phi }, { t: 'disc', k: 1, x1: W, y: Yc, z: zAxis, r0: R1 * .98, r: R - .25, R: R, rc: R1, phi: phi }, { t: 'disc', k: 3, x1: W, y: Yc, z: zAxis, r0: R1 * .74, r: R1, R: R, rc: R1, phi: phi }, { t: 'disc', k: 4, x1: W - .2, y: Yc, z: zAxis, r0: 0, r: R1 * .76, R: R, rc: R1, phi: phi }];
    buildSolids(d.length ? d : []); draw(); if (!me.shown) { me.shown = true; canvas.style.visibility = ''; veil.style.visibility = ''; } if (me.story) me.story.tick(t, front, SY);
    if (opts.onframe) opts.onframe(me);
    wasBusy = busy; return busy;
  });
  function coreSolids(y, z, ph) { return [{ t: 'cyl', k: 2, x0: 0, x1: W, y: y, z: z, r: R1 - .4, R: R1, rc: R1, phi: ph }, { t: 'disc', k: 3, x1: W, y: y, z: z, r0: R1 * .74, r: R1 - .4, R: R1, rc: R1, phi: ph }, { t: 'disc', k: 4, x1: W - .2, y: y, z: z, r0: 0, r: R1 * .76, R: R1, rc: R1, phi: ph }]; }
  me._frame = frameFn;
  me.debug = function () { return { phase: phase, Yc: Yc, u: u, R: R, phi: phi, seam: seam, front: front, paperT: paperT, L: L, W: W, X0: X0, Y0: Y0, canvasTop: canvasTop, cost: me.cost, chain: cA && [Array.from(cA.y), Array.from(cA.z)], core: core }; };
  me.look = LOOK; me.set = function (o) { for (var k in o) { if (k === 'EYE') EYE = o[k]; if (k === 'ALPHA') ALPHA = o[k]; if (k === 'Lf') Lf = o[k]; } wake(); };

  function onScroll() { wake(); }
  var rt = 0; function onResize() { clearTimeout(rt); rt = setTimeout(guard(remeasure), manual ? 0 : 60); }
  function remeasure() { if (phase === 'wait') return; var r0 = sheetEl.getBoundingClientRect(); if (Math.abs(r0.width - W) < .6 && Math.abs(r0.height - L) < .6 && Math.abs(r0.top + scrollY - Y0) < 1 && document.documentElement.clientWidth === vw && Math.min(QUALITY < 1 ? 1.25 : 2, devicePixelRatio) === dpr) { vh = innerHeight; wake(); if (manual) frameFn(vnow); return; } measure(); if (phase === 'follow') { u = du = 0; Yc = rest(scrollY); } wake(); if (manual) frameFn(vnow); }
  var ro = global.ResizeObserver ? new ResizeObserver(function () { var r = sheetEl.getBoundingClientRect(); if (W && (Math.abs(r.height - L) > .6 || Math.abs(r.width - W) > .6)) onResize(); }) : null;

  function begin() {
    canvas.style.visibility = 'hidden'; if (reduce || scrollY >= 60 || location.hash) veil.style.visibility = 'hidden';
    root.appendChild(stage); if (getComputedStyle(root).position === 'static') root.style.position = 'relative';
    chain([
      function () { return 'paint'; },
      function () { G.build(); },
      function () { if (opts.story && !reduce) me.story = story(me, opts.story, root, function () { ops = collect(root, X0, Y0, W, L, skip); owner = []; pend = -1; wake(); }); measure(1); return 'paint'; },
      function () { done(); return 'paint'; },
      function () { read(); },
      function () { Slast = scrollY; R = radius(0); if (!reduce) { rasterTile(0); } },
      function () { if (!reduce) uploadTile(0); },
      function () { if (!reduce && L > TH) rasterTile(1); },
      function () { if (!reduce && L > TH) uploadTile(1); },
      function () { if (!reduce && L > TH * 2) rasterTile(2); },
      function () { if (!reduce && L > TH * 2) uploadTile(2); },
      function () {
        if (me.dead) return;
        if (reduce) { L && finish(); last = now(); }
        else if (scrollY < 60 && !location.hash) { phase = 'arrive'; t0 = now(); lift = me.lift0 = small ? 200 : 430; vlift = 0; me.S0 = scrollY; me.start = R0 + (small ? 8 : 12); Yc = me.start; me.span = Math.max(120, rest(scrollY) - Yc); front = 0; }
        else { phase = 'follow'; paperT = rest(scrollY); Yc = rest(scrollY); section(); front = clamp(sec.paperT, 0, L); for (var i = 0; i < front / rowP && i < rowT.length; i++) rowT[i] = -1e9; }
        listen();
      }
    ], function (e) { if (global.console) console.error('[paper]', e); destroy(); });
  }
  function listen() {
    addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onResize); if (ro) ro.observe(sheetEl);
    canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); G.lost = true; stage.style.display = 'none'; });
    canvas.addEventListener('webglcontextrestored', guard(function () { G.compile(SHEET_DEFS, guard(function () { G.build(); G.lost = false; icols = irows = 0; canvas.width = 1; stage.style.display = ''; measure(); wake(); }), destroy); }));
    if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', guard(function () { if (phase !== 'wait') { measure(); wake(); } }));
    live.push(me); wake(); if (!manual) watch();
  }
  function watch() { setTimeout(function () { if (!me.ran && !me.dead) { if (document.hidden) document.addEventListener('visibilitychange', watch, { once: true }); else destroy(); } }, 900); }
  var go = guard(begin), fonts = false, progs = false, started = false;
  function both() { if (fonts && progs && !started && !me.dead) { started = true; go(); } }
  G.compile(SHEET_DEFS, function () { progs = true; both(); }, function (e) { if (global.console) console.error(e); destroy(); });
  if (document.fonts && document.fonts.status !== 'loaded') { document.fonts.ready.then(function () { fonts = true; both(); }); setTimeout(function () { fonts = true; both(); }, 600); } else { fonts = true; both(); }
  return me;
}

/* ------------------------------------------------------------------ the story: the word is left blank until it has been printed */
function story(me, o, root, changed) {
  var big = root.querySelector(o.big), words = [].slice.call(root.querySelectorAll(o.word)), st = 0, t1 = 0; if (!big || !words.length) return null;
  words.forEach(function (w) { w._paperHold = true; w.style.clipPath = 'inset(0 0 100% 0)'; });
  function free() { words.forEach(function (w) { w._paperHold = false; w.style.clipPath = ''; }); st = 2; }
  return { free: free, tick: function (t, front, sy) {
    if (st === 2 || me.bigBottom === undefined) return;
    /* three clocks, whichever is ahead: the big word as it prints, the header coming near, and time once it has begun */
    var h = me.bigBottom - me.bigTop, pf = clamp((front - me.bigTop - h * .45) / (h * .5), 0, 1), near = 1 - clamp((me.wordTop - sy - me.headH - 125) / 90, 0, 1), k, n, rows = 14;
    if (st === 0 && (pf > 0 || near >= 1 || (near > 0 && front > me.bigTop + h * .15))) { st = 1; t1 = t; }
    if (st === 1) { k = Math.max(clamp((t - t1) / 560, 0, 1), pf, near); n = Math.floor(k * rows) / rows; words.forEach(function (w) { w.style.clipPath = 'inset(-4% 0 ' + (104 - n * 112) + '% 0)'; }); if (k >= 1) { free(); changed(); } else wake(); }
  }, busy: function () { return st === 1; }, st: function () { return st; } };
}

/* ------------------------------------------------------------------ loose paper: labels, the edges of cut labels, one lifted corner.
   One WebGL context draws them all off screen and each is copied to its own small 2D canvas, so what has come to rest stays as a plain picture. */
var LOOSE_V = HEAD + CAM + 'in vec3 aP;in vec3 aN;in vec2 aU;out vec3 vP;out vec3 vN;out vec2 vU;void main(){vP=aP;vN=aN;vU=aU;gl_Position=project(aP);}';
var LOOSE_F = HEAD + LIGHT + 'in vec3 vP;in vec3 vN;in vec2 vU;out vec4 o;uniform sampler2D uTex;uniform vec4 uCam,uA,uB,uC;\n' +
  // uA: w, h, emerged length, development length   uB: torn, peel, kind (0 label, 1 edge, 2 corner), fade   uC: teeth period, teeth duty, depth, print row
  'void main(){vec2 p=vU;float a=1.;\n' +
  ' if(uB.z<.5){if(p.y>uA.z)discard;vec2 fw=fwidth(p);float tw=fw.x/uC.x,s1=fract(p.x/uC.x+.3),s2=fract(p.x/uC.x);float q1=smoothstep(uC.y-tw,uC.y+tw,s1)*(1.-smoothstep(1.-2.*tw,1.,s1)),q2=smoothstep(uC.y-tw,uC.y+tw,s2)*(1.-smoothstep(1.-2.*tw,1.,s2));a=smoothstep(-.7,.7,(p.y-uC.z*q1)/fw.y);if(uB.x>.5)a*=smoothstep(-.7,.7,(uA.y-uC.z*q2-p.y)/fw.y);if(a<.03)discard;}\n' +
  ' else if(uB.z<1.5){if(p.y<uC.z*step(uC.y,fract(p.x/uC.x)))discard;a=1.-smoothstep(uA.y-uB.w,uA.y,p.y);}\n' +
  ' else{float t=((p.x-uA.x)+(p.y-uA.y))*.70711+uB.y;a=smoothstep(-22.,-8.,t);}\n' +
  ' vec3 N=normalize(vN);vec3 V=normalize(vec3(uCam.xy,uCam.z)-vP);bool front=dot(N,V)>0.;vec3 alb=vec3(1.);float ink=0.;\n' +
  ' if(uB.z<.5){vec2 uv=p/uA.xy,dx=dFdx(uv)*.25,dy=dFdy(uv)*.25;vec3 tx=vec3(0.);if(uB.w>.5){for(int i=0;i<16;i++){vec2 k=vec2(float(i%4)-1.5,float(i/4)-1.5);tx+=texture(uTex,uv+dx*k.x+dy*k.y,-2.).rgb;}tx/=16.;}else{for(int i=0;i<4;i++){vec2 k=vec2(float(i%2)*2.-1.,float(i/2)*2.-1.);tx+=texture(uTex,uv+dx*k.x+dy*k.y,-1.).rgb;}tx*=.25;}float k=clamp((uA.z-p.y)/uA.w,0.,1.);float band=abs(fract(p.y/uC.w)-.5)*2.;float cov=mix(smoothstep(band-.3,band+.3,k*1.5),1.,smoothstep(.7,1.,k));alb=mix(vec3(1.),tx,cov*mix(.45,1.,k)*smoothstep(0.,.05,k));ink=1.-alb.g;}\n' +
  ' if(!front){N=-N;alb=uB.z<.5?vec3(.90,.905,.90):vec3(.95,.953,.95);}\n' +
  ' float tilt=1.-N.z;float bend=smoothstep(.02,.4,tilt);float E=irr(N,1.,1.);E+=(fibre(p*2.2)-fibre(p*2.2-.6))*.04*bend;E+=.13*max(irr(-N,1.,1.)-.3,0.)*bend;\n' +
  ' if(uB.z!=1.&&uB.y>.5&&front){float pt=((p.x-uA.x)+(p.y-uA.y))*.7071+uB.y;float r=uB.z<.5?1.:2.2;float sh=smoothstep(-15.*r,-1.,pt)*smoothstep(3.*r,-1.,pt);E*=1.-mix(.34,.20,step(1.5,uB.z))*sh*smoothstep(2.,18.*r,uB.y);}\n' +
  ' if(!front)E*=.90;E=min(E,1.);\n' +
  ' vec3 lin=toLin(alb)*E*mix(vec3(1.),vec3(.955,.985,1.025),smoothstep(0.,.5,1.-E));vec3 H=normalize(uS+V);float s=pow(max(dot(N,H),0.),40.),s0=pow(max(H.z,0.),40.);lin+=max(s-s0,0.)*mix(.02,.07,ink);\n' +
  ' float ex=min(p.x,uA.x-p.x),ey=uB.z<.5?min(p.y,uA.y-p.y):uB.z<1.5?p.y:uA.y-p.y;if(uB.z>1.5)ex=uA.x-p.x;float ed=1.-smoothstep(0.,uB.z<.5?.7:1.,min(ex,ey));lin*=1.-(uB.z<.5?.30:.16)*ed;\n' +
  ' o=vec4(toS(lin)*a,a);}';
var LPLANE_F = HEAD + LIGHT + 'in vec2 uv;out vec4 o;uniform sampler2D uKey,uDome;uniform vec4 uBox,uR;uniform vec2 uF;\n' +
  'float bl(sampler2D t,vec2 u,float r){vec2 p=r/uBox.xy;return texture(t,u).r*.2+(texture(t,u+vec2(p.x,0.)).r+texture(t,u-vec2(p.x,0.)).r+texture(t,u+vec2(0.,p.y)).r+texture(t,u-vec2(0.,p.y)).r)*.12+(texture(t,u+p).r+texture(t,u-p).r+texture(t,u+vec2(p.x,-p.y)).r+texture(t,u+vec2(-p.x,p.y)).r)*.08;}\n' +
  'void main(){vec2 p=vec2(uv.x,1.-uv.y)*uBox.xy;vec2 e=min(p,uBox.xy-p);float fd=smoothstep(0.,10.,min(e.x,e.y));float key=bl(uKey,uv,1.2)*fd,dome=bl(uDome,uv,4.5)*fd;if(uF.x>0.){float in_=1.-smoothstep(uF.x-1.,uF.x,p.y);key*=in_;dome*=in_;}float E=(uK.x*(1.-dome*.9)+uK.y*(1.-key))/(uK.x+uK.y);E=max(E,.06);float a=(1.-pow(E,1./2.2))*.92;a=max(0.,a-.004);if(uR.y>0.&&p.y>uR.z&&p.y<uR.w){float r=p.x-uR.y,l=uR.x-p.x;float c=r>0.?.12*smoothstep(1.,0.,r)+.11*exp(-r/2.6):l>0.?.10*smoothstep(1.,0.,l):0.;a=max(a,c);}o=vec4(vec3(.055,.07,.095)*a,a);}';

var bench = null;
function Bench() {
  var B = { ready: false, dead: false, wait: [] }, cv = document.createElement('canvas'), G = null, gl, idx = {}, vb, white;
  function init() {
    G.build(); G.key = null; G.dome = null; vb = gl.createBuffer(); idx = {}; white = G.tex(gl.LINEAR); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 255, 255, 255]));
  }
  function fail(e) { if (B.dead) return; B.dead = true; if (e && global.console) console.error('[paper]', e); var w = B.wait; B.wait = []; w.forEach(function (f) { f(false); }); if (B.onfail) B.onfail(); }
  function go() { G.compile({ shad: SHEET_DEFS.shad, sum: SHEET_DEFS.sum, lab: [LOOSE_V, LOOSE_F, ['aP', 'aN', 'aU']], lpl: [QUAD_V, LPLANE_F, []] }, function () { chain([function () { init(); }, function () { G.fixShadow(384, 320, 0, 0); }, function () { G.fixShadow(0, 0, 96, 80); }, function () { B.ready = true; G.lost = false; var tiny = document.createElement('canvas'); tiny.width = tiny.height = 8; B.draw({ ctx: tiny.getContext('2d'), W: 8, H: 8, dpr: 1, pos: new Float32Array([0, 0, 1, 8, 0, 1, 0, 8, 1, 8, 8, 1]), nx: 1, ny: 1, w: 8, h: 8, eye: [300, 300, 2600], A: [8, 8, 1e3, 13], B: [0, 0, 0, 0], C: [3, .5, 1, 1.5] }); }, function () { var w = B.wait; B.wait = []; w.forEach(function (f) { f(true); }); }], fail); }, fail); }
  cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); G.lost = true; B.ready = false; });
  cv.addEventListener('webglcontextrestored', function () { B.wait.push(function (ok) { if (ok && B.onrestore) B.onrestore(); }); go(); });
  B.when = function (f) { if (B.dead) f(false); else if (B.ready) f(true); else B.wait.push(f); };
  B.texture = function (src) { var t = G.tex(gl.LINEAR); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); var an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameteri(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8); return t; };
  B.free = function (t) { if (t) gl.deleteTexture(t); };
  function grid(nx, ny) {
    var k = nx + 'x' + ny, g = idx[k]; if (g) return g; var id = new Uint16Array(nx * ny * 6), q = 0, i, j, a;
    for (j = 0; j < ny; j++) for (i = 0; i < nx; i++) { a = j * (nx + 1) + i; id[q++] = a; id[q++] = a + nx + 1; id[q++] = a + 1; id[q++] = a + 1; id[q++] = a + nx + 1; id[q++] = a + nx + 2; }
    var va = gl.createVertexArray(), ib = gl.createBuffer(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, id, gl.STATIC_DRAW);
    [[0, 3, 0], [1, 3, 12], [2, 2, 24]].forEach(function (a) { gl.enableVertexAttribArray(a[0]); gl.vertexAttribPointer(a[0], a[1], gl.FLOAT, false, 32, a[2]); }); gl.bindVertexArray(null);
    return (idx[k] = { va: va, n: q });
  }
  /* it: { ctx, W, H, dpr, pos (nx+1)(ny+1)*3, u, nx, ny, rows, w, h, A, B, C, tex, eye, cut } */
  B.draw = function (it) {
    if (!B.ready || G.lost) return false;
    var pw = Math.round(it.W * it.dpr), ph = Math.round(it.H * it.dpr); if (cv.width < pw || cv.height < ph) { cv.width = Math.max(cv.width, pw); cv.height = Math.max(cv.height, ph); }
    var nx = it.nx, ny = it.ny, st = (nx + 1) * 3, pos = it.pos, o = 0, i, j, need = (nx + 1) * (ny + 1) * 8; if (!B.buf || B.buf.length < need) B.buf = new Float32Array(need); var buf = B.buf;
    for (j = 0; j <= ny; j++) for (i = 0; i <= nx; i++) { var p = (j * (nx + 1) + i) * 3, pl = i ? p - 3 : p, pr = i < nx ? p + 3 : p, pu = j ? p - st : p, pd = j < ny ? p + st : p, ax = pos[pr] - pos[pl], a2 = pos[pr + 1] - pos[pl + 1], a3 = pos[pr + 2] - pos[pl + 2], b1 = pos[pd] - pos[pu], b2 = pos[pd + 1] - pos[pu + 1], b3 = pos[pd + 2] - pos[pu + 2], x = a2 * b3 - a3 * b2, y = a3 * b1 - ax * b3, z = ax * b2 - a2 * b1, l = Math.hypot(x, y, z) || 1;
      buf[o++] = pos[p]; buf[o++] = pos[p + 1]; buf[o++] = pos[p + 2]; buf[o++] = x / l; buf[o++] = y / l; buf[o++] = z / l; buf[o++] = i / nx * it.w; buf[o++] = it.v ? it.v[j] : j / ny * it.h; }
    var g = grid(nx, ny), cnt = (it.rows === undefined ? ny : it.rows) * nx * 6, off = (it.first || 0) * nx * 6; gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, buf.subarray(0, need), gl.DYNAMIC_DRAW);
    function occ() { gl.bindVertexArray(g.va); if (cnt > off) gl.drawElementsInstanced(gl.TRIANGLES, cnt - off, gl.UNSIGNED_SHORT, off * 2, 16); }
    shadows(G, G.key, KEYDIR, it.W, it.H, occ); shadows(G, G.dome, DOMEDIR, it.W, it.H, occ);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, pw, ph); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, 0, pw, ph); gl.clearColor(0, 0, 0, 0); gl.clearDepth(1); gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    function light(P) { gl.uniform3fv(P.u.uL, LOOK.L); gl.uniform3fv(P.u.uS, LOOK.S); gl.uniform2f(P.u.uK, LOOK.ka, LOOK.kd); if (P.u.uCam) gl.uniform4f(P.u.uCam, it.eye[0], it.eye[1], it.eye[2], 0); gl.uniform4f(P.u.uBox, it.W, it.H, 0, 400); }
    var P = G.lpl; gl.useProgram(P.p); light(P); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, G.key.s); gl.uniform1i(P.u.uKey, 0); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, G.dome.s); gl.uniform1i(P.u.uDome, 1); gl.uniform2f(P.u.uF, it.cut || 0, 0); gl.uniform4fv(P.u.uR, it.R || [0, 0, 0, 0]); gl.bindVertexArray(G.va0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); P = G.lab; gl.useProgram(P.p); light(P); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, it.tex || white); gl.uniform1i(P.u.uTex, 0); gl.uniform4fv(P.u.uA, it.A); gl.uniform4fv(P.u.uB, it.B); gl.uniform4fv(P.u.uC, it.C); gl.bindVertexArray(g.va); gl.drawElements(gl.TRIANGLES, cnt, gl.UNSIGNED_SHORT, 0); gl.bindVertexArray(null);
    it.ctx.clearRect(0, 0, it.ctx.canvas.width, it.ctx.canvas.height); it.ctx.drawImage(cv, 0, cv.height - ph, pw, ph, 0, 0, pw, ph); return true;
  };
  chain([function () { cv.width = cv.height = 16; G = GLX(cv); if (!G) throw null; gl = G.gl; }, function () { var d = Math.min(2, devicePixelRatio || 1); cv.width = Math.ceil(Math.min(innerWidth + 90, 910) * d); cv.height = Math.ceil(280 * d); }, function () { go(); }], fail); return B;
}
function getBench() { return bench || (bench = new Bench()); }
function spring(x, v, to, om, z, dt) { v += ((to - x) * om * om - 2 * z * om * v) * dt; return [x + v * dt, v]; }
function overlay(parent, css) { var c = document.createElement('canvas'); c.setAttribute('aria-hidden', 'true'); c.className = 'paper-loose'; c.style.cssText = 'position:absolute;display:block;pointer-events:none;max-width:none;' + css; parent.appendChild(c); return c; }
function fit(c, w, h, most) { var d = Math.min(most || 2, devicePixelRatio || 1); c.width = Math.round(w * d); c.height = Math.round(h * d); c.style.width = w + 'px'; c.style.height = h + 'px'; return d; }
function join(me) { if (live.indexOf(me) < 0) live.push(me); wake(); }
function leave(me) { var i = live.indexOf(me); if (i >= 0) live.splice(i, 1); }

/* ---- a label for a pack. The pack's place for it is four corners in the drawing; print goes on in the drawing's own perspective */
function labels(host, opts) {
  var packs = opts.packs, all = [], off = false;
  if (global.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return null;
  if (!global.WebGL2RenderingContext) return null;
  var buttons = [].slice.call(host.querySelectorAll('button')); buttons.forEach(function (b, i) { if (packs[i]) all.push(one(b, packs[i])); });
  host.classList.add('paper');
  function giveUp() { if (off) return; off = true; host.classList.remove('paper'); all.forEach(function (a) { a.drop(); }); }
  var told = false, near = function () { if (told) return; told = true; getBench().when(function (ok) { if (!ok) { giveUp(); return; } var f = function () { chain(all.reduce(function (l, a) { return l.concat([function () { if (!off) a.draft(); }, function () { if (!off && bench.ready) a.warm(); }]); }, []), giveUp); }; if (document.fonts && document.fonts.load) Promise.all([document.fonts.load('400 12px ' + opts.mono), document.fonts.load('700 12px ' + opts.mono)]).then(f, f); else f(); }); bench.onfail = giveUp; bench.onrestore = function () { all.forEach(function (a) { a.again(); }); if (bench.more) bench.more.forEach(function (f) { f(); }); }; };
  if (global.IntersectionObserver && !manual) { var io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); near(); } }, { rootMargin: '900px 0px' }); io.observe(host); var calm = global.requestIdleCallback || function (f) { return setTimeout(f, 200); }; setTimeout(function () { calm(function () { io.disconnect(); near(); }, { timeout: 5000 }); }, 2400); } else near();

  function one(btn, pk) {
    var me = { cost: 0 }, pic = btn.querySelector('.pic'), cv = null, ctx = null, slot = null, tex = null, phase = 'idle', t0 = 0, tSt = 0, last = -1, W = 0, H = 0, dpr = 1, sc = 1, PAD = 14, PX = 14, PY = 14;
    var NX = 18, NY = 26, w = pk.w, h = pk.h, pos = new Float32Array((NX + 1) * (NY + 1) * 3), ph = new Float32Array(NY + 1), by = new Float32Array(NY + 1), bz = new Float32Array(NY + 1), Q = null, slotAt = [0, 0];
    var len, vlen, q, dq, tear, m, dm, flex, dflex, c, dc, hov, dhov, peel, dpeel, gam, dgam, near = 0, rec;
    function reset() { len = vlen = q = dq = tear = m = dm = flex = dflex = c = dc = hov = dhov = peel = dpeel = gam = dgam = rec = 0; last = -1; }
    function make() {
      if (cv) return; cv = overlay(pic, 'z-index:3;left:' + -PAD + 'px;top:' + -PAD + 'px;'); ctx = cv.getContext('2d');
      slot = document.createElement('i'); slot.setAttribute('aria-hidden', 'true'); slot.style.cssText = 'position:absolute;z-index:2;pointer-events:none;height:3px;border-radius:1.5px;background:linear-gradient(#07080a,#30353c);transform-origin:50% 50%;transform:scaleX(0)'; pic.appendChild(slot);
    }
    function measure(part) {
      var r = pic.getBoundingClientRect(), d = Math.min(3, devicePixelRatio || 1), ox = ((r.left + scrollX) * d - Math.floor((r.left + scrollX) * d + .001)) / d, oy = ((r.top + scrollY) * d - Math.floor((r.top + scrollY) * d + .001)) / d;
      sc = r.width / 336; var k = Math.max(.62, Math.min(1, sc)); w = pk.w * k; h = pk.h * k; PX = PAD + ox; PY = PAD + oy; W = Math.ceil(r.width + PAD * 2 + 1); H = Math.ceil(r.height + PAD * 2 + 10); dpr = fit(cv, W, H, 3); cv.style.left = -PX + 'px'; cv.style.top = -PY + 'px';
      var sx = r.width - w / 2 - 2, sy = r.height + 4; slot.style.left = (sx - w / 2 - 4) + 'px'; slot.style.width = (w + 8) + 'px'; slot.style.top = (sy - 1.5) + 'px'; slotAt = [sx + PX, sy + PY];
      Q = pk.at.map(function (p) { return [p[0] * sc + PX, p[1] * sc + PY]; });
      warm();
    }
    var sheet = null; function warm() { if (!tex) { tex = bench.texture(sheet || print(pk)); sheet = null; } }
    me.warm = warm; me.draft = function () { if (!tex) sheet = print(pk); };
    function at(u, v) { var a = Q[0], b = Q[1], d = Q[2], e = Q[3], s = (pk.sag || 0) * sc * 4 * u * (1 - u); return [(a[0] * (1 - u) + b[0] * u) * (1 - v) + (e[0] * (1 - u) + d[0] * u) * v, (a[1] * (1 - u) + b[1] * u) * (1 - v) + (e[1] * (1 - u) + d[1] * u) * v + s]; }
    function step(dt, t) {
      var e = (t - t0) / 1000, r, i, sub = 4, hh = dt / sub, REST = Math.min(8.5, h * .16);
      for (i = 0; i < sub; i++) {
        if (phase === 'feed') { var line = 7.4, f = (len % line) / line, want = e < .10 ? 0 : (f > .88 ? 34 : 190); vlen += clamp(want - vlen, -5200 * hh, 5200 * hh); len = Math.min(h, len + vlen * hh); dq += (want < 60 ? -1.1 : .16) * hh * 6; if (len >= h) { phase = 'hold'; tSt = t; dq -= 1.6; } }
        else if (phase === 'hold') { if (t - tSt > 120) { phase = 'tear'; tSt = t; dq -= 2; } }
        else if (phase === 'tear') { tear = Math.min(1, (t - tSt) / 150); r = spring(gam, dgam, -.085 * tear * tear, 60, .7, hh); gam = r[0]; dgam = r[1]; if (tear >= 1) { phase = 'fly'; tSt = t; dq += 5; } }
        else if (phase === 'fly') { r = spring(m, dm, 1, 10.5, .95, hh); var a0 = dm; m = r[0]; dm = r[1]; dflex += (dm - a0) / hh * .0011; r = spring(flex, dflex, m > .7 ? .011 : 0, 20, .28, hh); flex = r[0]; dflex = r[1]; r = spring(gam, dgam, 0, 12, .6, hh); gam = r[0]; dgam = r[1]; if (m > .972 && dm < .5) { phase = 'touch'; tSt = t; } }
        else if (phase === 'touch') { r = spring(m, dm, 1, 14, 1, hh); m = r[0]; dm = r[1]; r = spring(hov, dhov, 1, 26, .9, hh); hov = r[0]; dhov = r[1]; r = spring(flex, dflex, .0135, 16, .6, hh); flex = r[0]; dflex = r[1]; if (hov > .97) { dc += (9 * h - dc * 3.2) * hh; c = Math.min(h, c + dc * hh); if (c >= h) { phase = 'stuck'; tSt = t; m = 1; hov = 1; peel = 1; dpeel = 18 * REST; flex = 0; } } }
        else if (phase === 'stuck') { r = spring(peel, dpeel, REST * (1 + near * 1.8), 15, .42, hh); peel = r[0]; dpeel = r[1]; }
        else if (phase === 'away') { dpeel += 2600 * hh; peel += dpeel * hh; if (peel > (w + h) * .72) { phase = 'idle'; } }
        r = spring(q, dq, 0, 34, .16, hh); q = r[0]; dq = r[1];
      }
      var open = phase === 'feed' || phase === 'hold' || phase === 'tear' ? clamp(e / .09, 0, 1) : phase === 'idle' || phase === 'away' ? 0 : 1 - clamp((m - .25) * 3, 0, 1); slot.style.transform = 'scaleX(' + open.toFixed(3) + ')';
      if (phase === 'stuck') return !(Math.abs(dpeel) < .4 && Math.abs(peel - REST * (1 + near * 1.8)) < .05);
      return phase !== 'idle';
    }
    function shape() {
      var i, j, L = phase === 'feed' ? Math.max(len, .5) : h, b0 = .78, kg = 3.9 * (1 + q * .55) / (h * h * h), fl = phase === 'fly' || phase === 'touch' || phase === 'stuck' || phase === 'away', k1 = fl ? ss(0, .55, m) : 0, dv = h / NY, y = 0, z = 0, flat = phase === 'stuck' || phase === 'away';
      for (j = 0; j <= NY; j++) { var v = j * dv, s1 = Math.max(0, L - v), th = b0 - kg * (L * L * s1 - L * s1 * s1 + s1 * s1 * s1 / 3), pt = flex * (v - h * .5) * .9; if (phase === 'touch') pt = Math.max(0, v - c) * flex * 1.35 * 70 / h; else if (flat) pt = 0; else if (fl) pt = mix(pt, v * flex * 1.35, ss(.75, 1, m)); ph[j] = mix(-th, pt, k1); }
      by[0] = bz[0] = 0; for (j = 1; j <= NY; j++) { var a = (ph[j] + ph[j - 1]) / 2; y += Math.cos(a) * dv; z += Math.sin(a) * dv; by[j] = y; bz[j] = z; }
      var av = fl ? mix(L, 0, ss(0, 1, m)) : L, jf = clamp(av / dv, 0, NY), j0 = Math.min(NY - 1, Math.floor(jf)), ay = mix(by[j0], by[j0 + 1], jf - j0), az = mix(bz[j0], bz[j0 + 1], jf - j0), arc = Math.sin(PI * clamp(m, 0, 1)), cg = Math.cos(gam), sg = Math.sin(gam), o = 0;
      var Pz = mix(2.2, 12, ss(.2, .9, m)) * (phase === 'touch' || flat ? Math.max(0, 1 - hov) : 1) + arc * 30 * Math.max(.6, sc);
      for (j = 0; j <= NY; j++) for (i = 0; i <= NX; i++) {
        var lx = (i / NX - .5) * w, ly = by[j] - ay, lz = bz[j] - az, vv = j / NY * h, uu = i / NX * w;
        if (phase === 'tear' || (phase === 'fly' && Math.abs(gam) > 1e-4)) { var tx = lx + w / 2; lx = -w / 2 + tx * cg - ly * sg; ly = tx * sg + ly * cg; lz += tx * .10 * Math.abs(gam) / .085 * (phase === 'tear' ? tear : 1 - m); }
        if (flat && peel > 0) { var t = ((uu - w) + (vv - h)) * .70711 + peel; if (t > 0) { var rr = Math.min(9, 4.6 * Math.max(.55, h / 70) + peel * .10), na = Math.min(t / rr, phase === 'away' ? 4.4 : 2.9), st = rr * Math.sin(na) - t, up = rr * (1 - Math.cos(na)); lx += st * .70711; ly += st * .70711; lz += up; } }
        var pu = at(lx / w + .5, ly / h), fx = slotAt[0] + lx, fy = slotAt[1] + ly; pos[o++] = mix(fx, pu[0], m); pos[o++] = mix(fy, pu[1], m) - arc * 22 * Math.max(.6, sc); pos[o++] = Math.max(0, Pz + lz);
      }
    }
    function draw() {
      shape(); var feed = phase === 'feed', em = feed ? len : phase === 'hold' ? h + (last - tSt) * .1 : 1e3, kt = w / 80;
      bench.draw({ ctx: ctx, W: W, H: H, dpr: dpr, pos: pos, nx: NX, ny: NY, rows: feed ? Math.max(1, Math.floor(len / h * NY)) : NY, w: w, h: h, tex: tex, eye: [W + 260, H + 300, 2600], A: [w, h, em, 13], B: [feed || phase === 'hold' ? 0 : 1, phase === 'stuck' || phase === 'away' ? peel : 0, 0, phase === 'stuck' ? 1 : 0], C: [3.2 * Math.min(1, kt), .5, Math.min(1, kt, h / 34), 1.5 * Math.min(1, kt)] });
    }
    me._frame = function (t) {
      if (phase === 'idle' || !bench.ready) return false; var dt = last < 0 || me._skip ? 1 / 60 : clamp((t - last) / 1000, .0005, .05); me._skip = false; last = t;
      var busy = step(dt, t); if (phase === 'idle') { ctx.clearRect(0, 0, cv.width, cv.height); leave(me); return false; } draw(); if (!busy) leave(me); return busy;
    };
    me.state = function () { return { phase: phase, m: m, c: c, peel: peel, hov: hov, len: len, w: w, h: h }; };
    me.drop = function () { leave(me); if (cv) { cv.remove(); slot.remove(); cv = null; } phase = 'idle'; };
    me.again = function () { if (phase === 'stuck' && cv) { tex = null; measure(); draw(); } };
    function press() {
      if (off) return; var want = btn.classList.contains('is-on');
      getBench().when(function (ok) {
        if (!ok) { giveUp(); return; } if (want !== btn.classList.contains('is-on')) return;
        try { if (want) { if (phase === 'stuck') return; chain([make, function () { reset(); measure(); }, function () { if (!btn.classList.contains('is-on') || phase === 'stuck' || off) return; phase = 'feed'; t0 = now(); last = -1; join(me); }], giveUp); } else if (phase === 'stuck') { phase = 'away'; dpeel = Math.max(dpeel, 40); last = -1; join(me); } else if (phase !== 'idle') { phase = 'idle'; ctx.clearRect(0, 0, cv.width, cv.height); slot.style.transform = 'scaleX(0)'; leave(me); } } catch (e) { if (global.console) console.error('[paper]', e); giveUp(); }
      });
    }
    btn.addEventListener('click', press);
    btn.addEventListener('pointermove', function (ev) { if (phase !== 'stuck' || ev.pointerType === 'touch') return; var r = pic.getBoundingClientRect(), p = at(1, 1), d = Math.hypot(ev.clientX - r.left + PX - p[0], ev.clientY - r.top + PY - p[1]); near = 1 - ss(10, 90 * Math.max(.6, sc), d); join(me); });
    btn.addEventListener('pointerleave', function () { if (near) { near = 0; if (phase === 'stuck') join(me); } });
    var rz = 0; addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(function () { if (cv && bench && bench.ready && phase !== 'idle') { measure(); if (phase === 'stuck') draw(); } }, 80); });
    return me;
  }
  function print(pk) {
    var k = 6, t = document.createElement('canvas'); t.width = pk.w * k; t.height = pk.h * k; var x = t.getContext('2d', { willReadFrequently: true }), mono = opts.mono || 'monospace', y = pk.top || 12; x.scale(k, k); x.fillStyle = '#fff'; x.fillRect(0, 0, pk.w, pk.h); x.fillStyle = '#15171b'; x.textBaseline = 'alphabetic';
    var ts = pk.ts || 7.2, bs = pk.bs || 5.9, lead = pk.lead || 7.4, mx = pk.mx || 5; x.font = '700 ' + ts + 'px ' + mono; pk.name.forEach(function (s) { x.fillText(s, mx, y); y += ts * 1.14; });
    if (pk.rule !== 0) { y -= ts * .62; x.fillRect(mx, y, pk.w - mx * 2, .9); y += bs + 3.2; } else y += lead - ts * 1.14;
    pk.lines.forEach(function (ln) { var xx = mx; ln.forEach(function (s) { var b = s.charAt(0) === '*'; x.font = (b ? '700 ' : '400 ') + bs + 'px ' + mono; if (b) s = s.slice(1); x.fillText(s, xx, y); xx += x.measureText(s).width; }); y += lead; });
    return t;
  }
  return { all: all };
}

/* ---- the top edge of a cut label: still carrying a little of the roll's curl as it comes into the window, then it lies down */
function edges(list, opts) {
  opts = opts || {}; if (!list.length || !global.WebGL2RenderingContext || !global.IntersectionObserver || (global.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return null;
  var items = [].slice.call(list).map(edge);
  function edge(sec) {
    var me = { cost: 0 }, st = 'far', cv = null, ctx, W = 0, SL = 0, H = 0, dpr = 1, MX = 40, UP = 46, NX = 10, NY = 40, pos = new Float32Array((NX + 1) * (NY + 1) * 3), v = new Float32Array(NY + 1), a, b, K = 0, t0 = 0, last = -1, n = 22, first = 0;
    function box() { var cs = getComputedStyle(sec, '::after'), r = sec.getBoundingClientRect(); return { l: parseFloat(cs.left), w: parseFloat(cs.width), t: r.top, pad: parseFloat(getComputedStyle(sec).paddingTop) }; }
    function set(k, kA, kB) { [[a, kA], [b, kB]].forEach(function (p) { for (var i = 0; i < n; i++) { var w = i / (n - 1); p[0].k0[i] = k * p[1] * ss(.08, .55, w); } }); }
    function sim(dt) { var o = { gy: 0, gz: -700, air: 7, cush: .5, bend: 5e-9, mu: .9 }; a.step(dt, 14, o); b.step(dt, 14, o); }
    function arm() {
      var q = box(); W = q.w; SL = Math.min(78, q.pad - 5); if (SL < 20 || !W) return false; H = Math.ceil(UP + SL + 14); cv = overlay(sec, 'z-index:-1;left:' + (q.l - MX) + 'px;top:' + (-UP) + 'px;'); ctx = cv.getContext('2d'); dpr = fit(cv, Math.ceil(W + MX * 2), H);
      var h = SL / (n - 1), i; a = new Chain(n, h); b = new Chain(n, h); [[a, 1], [b, .46]].forEach(function (q) { var c = q[0], y = 0, z = 0, th = 0; c.fixed = 2; for (i = 0; i < n; i++) { c.y[i] = y; c.z[i] = z; th += h / (SL * 1.5) * q[1] * ss(.08, .55, i / (n - 1)); y += Math.cos(th) * h; z += Math.sin(th) * h; } }); K = 1 / (SL * .62);
      paint(); sec.style.setProperty('--lift', (SL - 14) + 'px'); st = 'armed'; return true;
    }
    function smp(c, k, j) { var f = j / NY * (n - 1), i = Math.min(n - 2, Math.floor(f)), t = f - i, A = Math.max(0, i - 1), D = Math.min(n - 1, i + 2), P = k ? c.z : c.y, p0 = P[A], p1 = P[i], p2 = P[i + 1], p3 = P[D]; return .5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t); }
    function paint() {
      var o = 0, i, j, TEETH = 1.5; first = NY; for (j = 0; j <= NY; j++) { var jj = NY - j, ya = smp(a, 0, jj), za = Math.max(0, smp(a, 1, jj)), yb = smp(b, 0, jj), zb = Math.max(0, smp(b, 1, jj)); v[j] = j / NY * (SL + TEETH); for (i = 0; i <= NX; i++) { var k = i / NX; pos[o++] = MX + k * W; pos[o++] = UP - TEETH + (SL + TEETH) - mix(ya, yb, k) * (SL + TEETH) / SL; pos[o++] = mix(za, zb, k); } }
      var rows = NY; for (j = NY; j > 0 && pos[(j * (NX + 1)) * 3 + 2] < .7 && pos[(j * (NX + 1) + NX) * 3 + 2] < .7; j--); rows = NY;
      getBench().draw({ ctx: ctx, W: Math.ceil(W + MX * 2), H: H, dpr: dpr, pos: pos, v: v, nx: NX, ny: NY, rows: rows, w: W, h: SL + TEETH, eye: [W + MX + 1300, H + 900, 6000], A: [W, SL + TEETH, 1e3, 13], B: [0, 0, 1, 10], C: [14, .43, TEETH, 2], R: [MX, MX + W, UP, UP + SL - 15.5] });
    }
    function clear() { sec.style.removeProperty('--lift'); if (cv) { cv.remove(); cv = null; } leave(me); st = 'done'; }
    me._frame = function (t) {
      if (st === 'armed') { var y = sec.getBoundingClientRect().top; if (y > innerHeight + 260 || y < -200) { clear(); return false; } if (y > innerHeight - (innerWidth < 620 ? 40 : 84)) return false; st = 'fall'; t0 = t; last = t; }
      if (st !== 'fall' || !bench.ready) return false; var dt = me._skip ? 1 / 60 : clamp((t - last) / 1000, .0005, .05); me._skip = false; last = t; var e = (t - t0) / 1000; set(K * Math.exp(-Math.pow(e / .34, 1.5)), 1, .62); sim(dt); paint();
      if (e > .5 && (Math.max(a.z[n - 1], b.z[n - 1]) < .35 || e > 1.9)) { clear(); return false; } return true;
    };
    me.clear = clear; me.sec = sec; me.state = function () { return st; }; me.tip = function () { return a && [a.z[n - 1], b.z[n - 1]]; };
    me.near = function () { if (st !== 'far') return; getBench().when(function (ok) { if (!ok || st !== 'far') return; var y = sec.getBoundingClientRect().top; if (y < innerHeight - 4) { st = 'done'; return; } try { if (arm()) join(me); } catch (e) { clear(); } }); };
    me.wake = function () { if (st === 'armed') wake(); };
    return me;
  }
  var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) items.forEach(function (m) { if (m.sec === x.target) { io.unobserve(m.sec); m.near(); } }); }); }, { rootMargin: '0px 0px 260px 0px' });
  items.forEach(function (m) { io.observe(m.sec); });
  addEventListener('scroll', function () { items.forEach(function (m) { m.wake(); }); }, { passive: true });
  addEventListener('resize', function () { items.forEach(function (m) { if (m.state() === 'armed' || m.state() === 'fall') m.clear(); }); });
  return { items: items };
}

/* ---- one corner of a blank sheet that comes up under the pointer */
function corner(el, opts) {
  opts = opts || {}; if (!global.WebGL2RenderingContext || (global.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return null;
  var me = { cost: 0 }, cv = null, ctx, S = 150, EX = 34, N = 30, pos = new Float32Array((N + 1) * (N + 1) * 3), peel = 0, dpeel = 0, near = 0, dpr = 1, last = -1, on = false, r0 = null, REST = 15, MAX = 62;
  function size() { var r = el.getBoundingClientRect(); r0 = r; S = Math.round(Math.min(170, r.height - 4)); REST = Math.min(15, S * .13); MAX = Math.min(62, S * .46); var side = S + EX; if (!cv) { cv = overlay(el, 'z-index:0;'); ctx = cv.getContext('2d'); } cv.style.left = (r.width - S) + 'px'; cv.style.top = (r.height - S) + 'px'; dpr = fit(cv, side, side); }
  function draw() {
    var i, j, o = 0, rr = 10 + peel * .18; for (j = 0; j <= N; j++) for (i = 0; i <= N; i++) { var x = i / N * S, y = j / N * S, z = 0, t = ((x - S) + (y - S)) * .70711 + peel; if (t > 0) { var na = Math.min(t / rr, 2.75), st = rr * Math.sin(na) - t; x += st * .70711; y += st * .70711; z = rr * (1 - Math.cos(na)); } pos[o++] = x; pos[o++] = y; pos[o++] = z; }
    getBench().draw({ ctx: ctx, W: S + EX, H: S + EX, dpr: dpr, pos: pos, nx: N, ny: N, w: S, h: S, eye: [S + 420, S + 380, 2600], A: [S, S, 1e3, 13], B: [0, peel, 2, 0], C: [14, .43, 0, 2] });
    var f = peel * 1.41421, w = r0.width, h = r0.height; el.style.setProperty('--cut', 'polygon(0 0, 100% 0, 100% ' + (h - f).toFixed(1) + 'px, ' + (w - f).toFixed(1) + 'px 100%, 0 100%)');
  }
  me._frame = function (t) {
    if (!on || !bench.ready) return false; var dt = last < 0 || me._skip ? 1 / 60 : clamp((t - last) / 1000, .0005, .05), i, r, to = REST + (MAX - REST) * near; me._skip = false; last = t; for (i = 0; i < 4; i++) { r = spring(peel, dpeel, to, 13, .46, dt / 4); peel = Math.max(.5, r[0]); dpeel = r[1]; } draw();
    if (Math.abs(dpeel) < .3 && Math.abs(peel - to) < .05) { leave(me); last = -1; return false; } return true;
  };
  function start() { getBench().when(function (ok) { if (!ok) return; try { size(); on = true; peel = 1; join(me); (bench.more = bench.more || []).push(function () { if (on) { size(); draw(); } }); } catch (e) { stop(); } }); }
  function stop() { on = false; if (cv) cv.remove(); cv = null; el.style.removeProperty('--cut'); }
  if (global.IntersectionObserver && !manual) { var io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); start(); } }, { rootMargin: '0px 0px -60px 0px' }); io.observe(el); } else start();
  (opts.zone || el).addEventListener('pointermove', function (ev) { if (!on || ev.pointerType === 'touch') return; var r = el.getBoundingClientRect(), d = Math.hypot(ev.clientX - r.right + 14, ev.clientY - r.bottom + 14); near = 1 - ss(18, 190, d); join(me); });
  (opts.zone || el).addEventListener('pointerleave', function () { near = 0; if (on) join(me); });
  var rz = 0; addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(function () { if (on) { size(); draw(); } }, 80); });
  me.state = function () { return { peel: peel, on: on }; }; return me;
}

var pst = document.createElement('style'); pst.textContent = '@media print{.paper-stage,.paper-loose{display:none!important}}'; (document.head || document.documentElement).appendChild(pst);
addEventListener('pageshow', function (e) { if (e.persisted) { live.forEach(function (l) { l._skip = true; }); wake(); } });
global.Paper = { mount: mount, labels: labels, edges: edges, corner: corner, look: LOOK, version: 1,
  manual: function (on) { manual = !!on; vnow = performance.now(); }, step: function (ms) { vnow += ms; pump(vnow); return vnow; }, get live() { return live; }, get bench() { return bench; } };
})(window);
