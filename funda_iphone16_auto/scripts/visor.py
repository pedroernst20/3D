#!/usr/bin/env python3
"""Genera previews/visor.html: visor 3D autónomo (WebGL, sin internet)."""
import base64, json, os, numpy as np, funda as F
def b(m):
    g = m.to_mesh(); return base64.b64encode(g.vert_properties[:, :3][g.tri_verts].astype("<f4").tobytes()).decode()
f, c, r, i = F.funda(), F.cabezal(), F.tapa_rotula(), F.iphone()
def pos(m, z): return m.rotate((180, 0, 0)).translate((F.CX, F.CY, z))
P = [("Funda", "#ff8c33", f), ("iPhone", "#555a66", i), ("Cabezal", "#c4c8cf", pos(c, 0)), ("Tapa con bola", "#5a9ae6", pos(r, -F.PIEL - F.H_ANILLO))]
D = [dict(n=n, c=[int(h[k:k+2], 16)/255 for k in (1, 3, 5)], h=h, d=b(m.translate((-F.CX, -F.CY, 0)))) for n, h, m in P]
H = r'''<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>Funda iPhone 16 - visor 3D</title>
<style>body{margin:0;overflow:hidden;background:#eef0f3;font:16px sans-serif;color:#222}canvas{display:block;width:100vw;height:100vh;cursor:grab;touch-action:none}
#p{position:fixed;top:16px;left:16px;background:#fff;padding:14px 18px;border-radius:8px}label{display:block;margin:8px 0}i{display:inline-block;width:12px;height:12px;margin:0 6px;border-radius:3px}input[type=range]{width:180px;display:block}</style>
<canvas id="c"></canvas><div id="p"><b>Funda iPhone 16 + soporte</b><div id="l"></div><label>Separar piezas<input type="range" id="s" min="0" max="40" value="15"></label><small>Arrastrar: girar · Rueda: zoom</small></div>
<script>const D=__D__,c=document.getElementById('c'),g=c.getContext('webgl',{antialias:true,preserveDrawingBuffer:true});
if(!g)document.getElementById('p').textContent='Este navegador tiene WebGL desactivado.';
const S=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw g.getShaderInfoLog(o);return o},p=g.createProgram();
g.attachShader(p,S(g.VERTEX_SHADER,'attribute vec3 a,n;uniform mat3 R;uniform vec2 k;uniform float z;varying vec3 v;void main(){vec3 q=R*(a+vec3(0,0,z));v=R*n;gl_Position=vec4(q.xy*k,-q.z/600.,1);}'));
g.attachShader(p,S(g.FRAGMENT_SHADER,'precision mediump float;varying vec3 v;uniform vec3 c;void main(){float d=max(dot(normalize(v),normalize(vec3(-.35,.5,.8))),0.);gl_FragColor=vec4(c*(.38+.62*d),1);}'));
g.linkProgram(p);g.useProgram(p);g.enable(g.DEPTH_TEST);const U=n=>g.getUniformLocation(p,n),A=g.getAttribLocation(p,'a'),N=g.getAttribLocation(p,'n');g.enableVertexAttribArray(A);g.enableVertexAttribArray(N);
const l=document.getElementById('l'),s=document.getElementById('s');let az=.5,el=2.3,zo=1;
for(const o of D){const f=new Float32Array(Uint8Array.from(atob(o.d),x=>x.charCodeAt(0)).buffer),m=new Float32Array(f.length*2);
for(let i=0;i<f.length;i+=9){const u=[0,1,2].map(j=>f[i+3+j]-f[i+j]),w=[0,1,2].map(j=>f[i+6+j]-f[i+j]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],q=Math.hypot(...n)||1;
for(let v=0;v<3;v++)for(let j=0;j<3;j++){m[i*2+v*6+j]=f[i+v*3+j];m[i*2+v*6+3+j]=n[j]/q}}
o.b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,o.b);g.bufferData(g.ARRAY_BUFFER,m,g.STATIC_DRAW);o.t=f.length/3;
const e=document.createElement('label');e.innerHTML='<input type="checkbox" checked><i style="background:'+o.h+'"></i>'+o.n;l.append(e);o.e=e.firstChild;o.e.onchange=dib}
function dib(){const r=devicePixelRatio;c.width=innerWidth*r;c.height=innerHeight*r;g.viewport(0,0,c.width,c.height);g.clearColor(.933,.941,.953,1);g.clear(16640);
const C=Math.cos(az),Q=Math.sin(az),a=Math.cos(el),b=Math.sin(el);g.uniformMatrix3fv(U('R'),false,[C,Q*a,Q*b,-Q,C*a,C*b,0,-b,a]);
const k=zo/95;g.uniform2f(U('k'),k*Math.min(1,innerHeight/innerWidth),k*Math.min(1,innerWidth/innerHeight));
D.forEach((o,i)=>{if(!o.e.checked)return;g.uniform1f(U('z'),[0,1,-1,-2][i]*s.value);g.uniform3fv(U('c'),o.c);g.bindBuffer(g.ARRAY_BUFFER,o.b);g.vertexAttribPointer(A,3,g.FLOAT,false,24,0);g.vertexAttribPointer(N,3,g.FLOAT,false,24,12);g.drawArrays(g.TRIANGLES,0,o.t)})}
s.oninput=dib;onresize=dib;c.onpointerdown=e=>c.setPointerCapture(e.pointerId);c.onpointermove=e=>{if(e.buttons){az+=e.movementX*.01;el+=e.movementY*.01;dib()}};
c.addEventListener('wheel',e=>{e.preventDefault();zo=Math.min(8,Math.max(.3,zo*Math.exp(-e.deltaY*.001)));dib()},{passive:false});dib()</script></html>'''
open(os.path.join(F.AQUI, "..", "previews", "visor.html"), "w").write(H.replace("__D__", json.dumps(D)))
