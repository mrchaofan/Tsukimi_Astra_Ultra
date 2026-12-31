import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const $=id=>document.getElementById(id),view=$('stage'),radians=Math.PI/180, A=$('angles');
const records=JSON.parse($('records').textContent);
let selected=0, layer='final',real=false;
const sections=JSON.parse($('cuts').textContent);
function section(){
 const z=$('zcut').value, c=document.createElement('canvas');c.width=c.height=560;const g=c.getContext('2d');
 g.fillStyle='#e4e5e6';g.fillRect(0,0,560,560);g.lineWidth=1;g.strokeStyle='#d3d6d9';g.beginPath();
 for(let i=10;i<560;i+=30){g.moveTo(i,0);g.lineTo(i,560);g.moveTo(0,i);g.lineTo(560,i)}g.stroke();
 g.strokeStyle='#b38644';g.beginPath();g.moveTo(280,0);g.lineTo(280,560);g.stroke();g.beginPath();
 for(const seg of sections[z]){g.moveTo(280+3*seg[0][0],280-3*(seg[0][1]-838));g.lineTo(280+3*seg[1][0],280-3*(seg[1][1]-838))}
 g.lineWidth=2.15;g.lineCap='round';g.strokeStyle='#303954';g.stroke();return c.toDataURL()
}
$('zcut').onchange=()=>compare();
function compare(){
 $('plane').hidden=layer!='slice';
 const a=records[selected];$('ref').src=a.ref;$('match').src=layer=='slice'?section():a[layer];$('stat').textContent=a.label+'　·　偏航 '+a.yaw.toFixed(1)+'°　俯角 '+a.pitch.toFixed(1)+'°　·　拟合点均方根误差 '+a.rms.toFixed(1)+' px';
 for(const el of document.querySelectorAll('[data-v]'))el.classList.toggle('on',+el.dataset.v==selected)
 for(const el of document.querySelectorAll('[data-m]'))el.classList.toggle('on',el.dataset.m==layer);
}
for(const el of document.querySelectorAll('[data-v]'))el.onclick=()=>{selected=+el.dataset.v;compare()};
for(const el of document.querySelectorAll('[data-m]'))el.onclick=()=>{layer=el.dataset.m;compare()};
$('compare').onclick=()=>{compare();$('dialog').showModal()};
$('close').onclick=()=>$('dialog').close();
const err=() => {$('state').textContent='当前设备无法显示 WebGL 预览，可查看右上角的渲染图。';view.classList.add('fallback')};
function init(){
 const render=new THREE.WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'});
 render.setPixelRatio(Math.min(2,Math.max(1.35,window.devicePixelRatio)));render.setClearColor(0,0);render.outputColorSpace=THREE.SRGBColorSpace;
 render.toneMapping=THREE.AgXToneMapping; render.toneMappingExposure=1.07;
 view.appendChild(render.domElement);
 const scene=new THREE.Scene(),cam=new THREE.OrthographicCamera(-1,1,1,-1,.04,16);
 const controls=new OrbitControls(cam,render.domElement);
 controls.enableDamping=false;controls.zoomToCursor=true;controls.minZoom=.67;controls.maxZoom=14;controls.rotateSpeed=.7;controls.zoomSpeed=.82;
 controls.minPolarAngle=.17;controls.maxPolarAngle=Math.PI*.87;
 const pm=new THREE.PMREMGenerator(render),room=new RoomEnvironment();scene.environment=pm.fromScene(room,.06).texture;scene.environmentIntensity=.25;room.dispose();pm.dispose();
 scene.add(new THREE.HemisphereLight(0xfdfdff,0xd3b9b5,.54));
 function light(color,intensity,x,y,z){let l=new THREE.DirectionalLight(color,intensity);l.position.set(x,y,z);scene.add(l);return l}
 const key=light(0xffede1,1.82,-2.1,3.3,3.7);
 render.shadowMap.enabled=true;render.shadowMap.type=THREE.PCFShadowMap;
 key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-.99,right:.99,top:1.15,bottom:-1.15,near:2.25,far:7.3});key.target.position.set(0,.81,0);scene.add(key.target);key.shadow.normalBias=.00085;key.shadow.bias=-.00009;key.shadow.radius=3;
 render.shadowMap.autoUpdate=false;
 light(0xe6efff,.59,3.6,1.1,2.6);light(0xfff6ef,.96,1.75,3.2,-3.52)
 const gray=new THREE.MeshStandardMaterial({color:0xa0a3a7,roughness:.68,side:THREE.DoubleSide});
 const wire=new THREE.MeshBasicMaterial({color:0x26324a,wireframe:true,transparent:true,opacity:.42});
 const styles=[null,gray,wire];let style=0,hair=true,head=false,ready=false,pending=false,realAngle=null;
 function draw(){
  pending=false;
  if(!ready)return;
  render.render(scene,cam);
  const a=controls.getAzimuthalAngle()/radians,b=90-controls.getPolarAngle()/radians;
  A.textContent='偏航 '+a.toFixed(1).replace('-0.0','0.0')+'°　俯角 '+b.toFixed(1).replace('-0.0','0.0')+'°';
  for(const el of document.querySelectorAll('[data-a]'))el.classList.toggle('on',Math.abs((a-el.dataset.a+540)%360-180)<.55&&Math.abs(+el.dataset.e-b)<.6);
  $('foot').style.opacity=cam.zoom<1.16&&Math.abs(b)<3&&Math.abs(controls.target.y-.81)<.04?'1':'0'
 }
 function request(){if(!pending){pending=true;requestAnimationFrame(draw)}}
 function resize(){
  const w=view.clientWidth,h=view.clientHeight,ratio=w/h;render.setSize(w,h);const span=Math.max(1.785,.68/ratio);
  cam.top=span/2;cam.bottom=-cam.top;cam.right=cam.top*ratio;cam.left=-cam.right;cam.updateProjectionMatrix();request()
 }
 function setView(a=0,b=0,close=head,zoom=close?4.3:1){
  head=close;$('head').classList.toggle('on',head);$('head').textContent=head?'查看全身':'头部特写';
  const focus=head?new THREE.Vector3(0,zoom>5?1.498:1.45,.038):new THREE.Vector3(0,.81,0);
  cam.position.setFromSphericalCoords(4,(90-b)*radians,a*radians).add(focus);cam.zoom=zoom;cam.updateProjectionMatrix();controls.target.copy(focus);controls.update();request();
 }
 controls.addEventListener('change',request);window.addEventListener('resize',resize);resize();setView();
 for(const el of document.querySelectorAll('[data-a]'))el.onclick=()=>setView(+el.dataset.a,+el.dataset.e);
 $('head').onclick=()=>setView(controls.getAzimuthalAngle()/radians,90-controls.getPolarAngle()/radians,!head);
 $('hair').onclick=()=>{hair=!hair;scene.traverse(o=>{if(o.userData.Part=='Hair • Bob')o.visible=hair});render.shadowMap.needsUpdate=true;$('hair').classList.toggle('on',!hair);$('hair').textContent=hair?'隐藏头发':'显示头发';request()};
 $('material').onclick=()=>{style=(style+1)%3;scene.overrideMaterial=styles[style];$('material').textContent=['材质','灰模','线框'][style];$('material').classList.toggle('on',!!style);request()};
 $('reset').onclick=()=>{if(!hair)$('hair').click();style=2;$('material').click();setView(0,0,false)};
 $('aligned').onclick=()=>{const a=records[selected];$('dialog').close();setView(a.yaw,a.pitch,true,6.25)};
 view.ondblclick=()=>$('head').click();
 const raw=atob($('asset').textContent);const bytes=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
 new GLTFLoader().parse(bytes.buffer,'',g=>{
  scene.add(g.scene);g.scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;const m=o.material;if(/^(墨|Silk •)/.test(m.name)){m.roughness=.59;m.envMapIntensity=.27;if('anisotropy' in m)m.anisotropy=.14;if('specularIntensity' in m)m.specularIntensity=.16}
  if(/(navy|twill|midnight|Knit|lining)/i.test(m.name)){m.roughness=.86;m.envMapIntensity=.25;if('sheen' in m)m.sheen*=.13;if('specularIntensity' in m)m.specularIntensity=.12;m.color.multiplyScalar(.76)}
  if(m.name.includes('Porcelain')){m.roughness=.53;m.envMapIntensity=.79}
  if(m.name.includes('Iris')){m.roughness=.205;m.envMapIntensity=1.7} if(m.name.includes('champagne')||m.name.includes('Crescent'))m.envMapIntensity=1.5;}});render.shadowMap.needsUpdate=true;ready=true;
  draw();$('state').hidden=true;document.body.dataset.ready=1;
 },err);
}
try{init()}catch(e){console.error(e);err()}
