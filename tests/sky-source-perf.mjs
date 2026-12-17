import { readFileSync } from 'node:fs';
import { LiquidStarrySky, evaluateDayNightCycle } from '../docs/sky-engine.js';
import { strict as assert } from 'node:assert';
// Model-only: a DOM and no-op 2D contexts. No browser, painting or GPU benchmarking.
const documentW = 1440, documentH = 1900, viewH = 900, ratio = 1.5;
const markup = JSON.parse(readFileSync(new URL('../docs/assets/vangogh_scene.json', import.meta.url), 'utf8'));
let renders = [], schedules = 0, prefersReduced = false;
const pending = new Map(), handlers = {}, media = {};
const events = new Map(), intersection = new Map();
const listener = {};

const cssPixelBudget = 4;
global.window = { innerWidth:documentW, innerHeight:viewH, devicePixelRatio:ratio, scrollY:0,
  matchMedia:() => ({matches:prefersReduced,addEventListener:(n, cb)=>{media[n]=cb;}}),
  addEventListener:(name,fn)=> {listener[name]=fn;}
};
global.document = { hidden: false, addEventListener:(n,fn)=> { handlers[n]=fn; }, documentElement:{clientWidth:documentW,scrollHeight:documentH},
  body:{offsetHeight:documentH}, createElement:() => fakeCanvas('offscreen')
};
global.requestAnimationFrame = (cb) => { pending.set(++schedules,cb); return schedules; };
global.cancelAnimationFrame = (id) => { pending.delete(id); };
global.IntersectionObserver = class { constructor(cb){this.cb=cb;} observe(t){intersection.set(t,this.cb);} };
global.ResizeObserver = class { constructor(cb){this.cb=cb;} observe(){} };
function inc(canvas, method, args) {
  if (method === 'drawImage') {
    const src = args[0];
    renders.push({target: canvas, src, full: args.length === 5 && args[1] === 0 && args[2] === 0 && args[3] === documentW && args[4] === documentH});
  }
}
function fakeCanvas(name, w = 0, h = 0, y = 0) {
  const canvas = {name, width:w, height:h, y, getBoundingClientRect:()=>({left:0,top:canvas.y,bottom:canvas.y+h,width:w,height:h}), addEventListener:(n,fn)=> {events.set(name+':'+n,fn);} };
  canvas.getContext=()=>new Proxy({
    measureText:() => ({width:60}),
    createLinearGradient:() => ({addColorStop:()=>{}}),
    createRadialGradient:() => ({addColorStop:()=>{}}),
    createConicGradient:() => ({addColorStop:()=>{}})
  },{get(obj,key){return Object.hasOwn(obj,key) ? obj[key] : (...args)=>inc(canvas,key,args);}});
  return canvas;
}
function show(s){const full=renders.filter((n)=>n.full);return {allCanvasImageCalls:renders.length,documentSizedCalls:full.length,documentSizedVisibleBackgroundCalls:full.filter((n)=>n.target===s.bgCanvas).length};}
function step(s,name,count,evt,type) {
  renders=[];
  for(let i=0;i<count;i++) {
    if(evt) listener.pointermove({clientX:460+(i%8)*12,clientY:500,movementX:9,movementY:3});
    if(type==='normal') s.renderFrame(1/60);
  }
  return {name,count,...show(s)};
}
let labels=[];
const sky=new LiquidStarrySky(fakeCanvas('bg'),fakeCanvas('hero',1120,296),fakeCanvas('garden',1120,312,1300),markup,s=>labels.push(s));
assert.equal(sky._panVisible,true);
assert.equal(sky._garVisible,false);
assert.ok(renders.some(x=>x.target===sky.panCanvas));
assert.ok(!renders.some(x=>x.target===sky.garCanvas));
sky.focusBody('sun');
assert.match(labels.at(-1),/sun/i);
assert.equal(pending.size,1);
const skySurfaces=[sky.bgCanvas,sky.bgBaked,sky.bgBakedDay,sky._bgComp];
const bytes = skySurfaces.reduce((a,c)=>a+c.width*c.height*cssPixelBudget,0);
const mainScope={docRaster:skySurfaces[0].width+'x'+skySurfaces[0].height,retainedDocSurfaces:skySurfaces.length,
  retainedDocBackingMiB: +(bytes/1024/1024).toFixed(2)};
sky._panVisible = sky._garVisible = false;
sky.setCycleTime(10);
const idle=step(sky,'offscreen scene, idle pointer',30,false,'normal');
const pointer=step(sky,'offscreen scene, pointer crossing elsewhere',30,true,'normal');
assert.ok(idle.documentSizedCalls <= 2);
assert.equal(pointer.documentSizedCalls,0);
assert.ok(pointer.allCanvasImageCalls>0,"clipped pointer wake image copies still present");
const half=[...Array(60).keys()].find((x)=>{const v=evaluateDayNightCycle(x).daylight;return v>0.3&&v<0.7;});
sky.setCycleTime(half);
const dawn=step(sky,'offscreen scene, pointer crossing elsewhere during blend',15,true,'normal');
assert.equal(dawn.documentSizedCalls,0);
const hiddenStart = sky.cycleTime;
document.hidden = true;
handlers.visibilitychange();
assert.equal(pending.size,0);
sky._startLoop();
assert.equal(pending.size,0);
renders=[];
listener.pointermove({clientX:20,clientY:50,movementX:9,movementY:3});
sky.renderFrame(1); sky.renderFrame(0);
assert.equal(renders.length,0);
assert.equal(sky.cycleTime,hiddenStart);
document.hidden = false;
handlers.visibilitychange(); handlers.visibilitychange();
assert.equal(pending.size,1);
assert.equal(sky.cycleTime,hiddenStart);
sky._stopLoop();
prefersReduced=true;
const reduced=new LiquidStarrySky(fakeCanvas('bg2'),fakeCanvas('hero2',1120,296,1200),fakeCanvas('garden2',1120,312,1700),markup);
assert.equal(pending.size,0);
assert.equal(reduced._panVisible,false);
assert.equal(reduced._garVisible,false);
const reduce=step(reduced,'reduced-motion, both panels offscreen, same pointer',30,true,'reduced');
assert.equal(reduce.allCanvasImageCalls,0);
reduced.renderFrame(0);
assert.equal(renders.length,0);
const showPane=(canvas) => intersection.get(canvas)([{target:canvas,isIntersecting:true}]);
showPane(reduced.garCanvas);
assert.ok(renders.some(x=>x.target===reduced.garCanvas));
assert.ok(!renders.some(x=>x.target===reduced.panCanvas));
assert.equal(pending.size,0);
renders=[]; showPane(reduced.garCanvas);
assert.equal(renders.length,0);
showPane(reduced.panCanvas);
assert.ok(renders.some(x=>x.target===reduced.panCanvas));
assert.ok(!renders.some(x=>x.target===reduced.garCanvas));
const stillTargets = pending.size;
media.change({matches:false});
assert.equal(pending.size,1);
media.change({matches:true});
assert.equal(pending.size,0);
assert.equal(stillTargets,0);

console.log(JSON.stringify({mainScope, idle, pointer, dawn, reduce, checks:{initialVisible: true, sunInspect: true, reducedReentry: true, pauseResume: true}},null,2));
