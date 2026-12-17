/**
 * Harbour of letters · BroAmStuck
 *
 * Run: node scripts/letterpress.mjs
 * Local, deterministic, seed 34131. No npm install, trackers, network requests
 * or JavaScript execution in the README. Writes only the five Nocturne SVGs.
 *
 * The sky is a flow of individual characters, the shore is a line of typed
 * buildings, and the sea is a field of punctuation. The calligraphic name
 * uses its own Bézier outlines. The three folios each present an original
 * architectural study from the repository's existing assets/models_3d.json.
 */
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const assets = fileURLToPath(new URL('../assets/', import.meta.url));
const out = assets + 'nocturne/';
fs.mkdirSync(out, { recursive: true });

const marks = [
['B',0,`
M-23 52 C-36 42 -16 9 20 1 C51 -6 95 -6 97 16 C99 36 66 48 39 51 C73 46 89 57 80 76 C68 101 21 106 3 94 C-7 87 -5 74 8 69 C20 64 31 68 28 75 C27 79 22 80 19 77 C25 72 20 68 12 70 C-6 75 -5 92 14 96 C38 101 61 88 67 74 C76 56 57 49 36 54 C29 55 27 51 33 50 C58 46 86 34 85 16 C84 -2 48 -6 14 7 C-9 16 -29 35 -24 47 C-21 55 -9 53 -1 46 C6 40 10 32 5 30 C3 30 1 31 0 32 C4 25 15 31 7 42 C-1 54 -17 59 -23 52 Z
M54 10 C52 11 44 14 40 18 C30 33 26 43 12 78 C8 89 0 96 -11 101 C-4 103 9 99 17 94 C28 87 34 67 39 54 C46 34 48 19 54 10 Z`],
['r',79,`M-7 83 C2 78 12 67 14 57 C15 49 23 50 24 55 C25 62 20 65 19 67 C23 62 34 51 40 54 C48 59 32 70 33 77 C36 82 44 76 51 68 L52 70 C41 86 24 86 24 78 C24 71 32 62 32 60 C26 61 18 72 15 79 L6 96 H-5 Q7 75 10 69 Q4 79 -7 86 Z`],
['o',121,`M9 62 C16 55 26 53 32 55 C43 60 35 76 29 84 C18 98 3 101 -2 92 C-7 85 0 70 9 62 Z M25 62 C11 71 2 92 10 94 C16 96 24 88 30 78 C33 72 36 61 31 59 C30 58 27 60 25 62 Z M27 61 C24 74 38 80 49 70 L50 73 C36 83 22 77 23 64 Z`],
['A',172,`M-13 84 C-18 79 -11 73 -8 77 C-10 78 -12 81 -10 83 C-5 87 4 85 13 80 C32 68 51 35 77 13 C87 4 96 0 100 2 C94 9 91 17 83 42 L73 76 C67 99 73 105 87 88 L89 90 C72 112 54 106 58 85 C60 72 66 62 73 40 C77 29 83 15 88 10 C64 26 39 69 16 83 C2 86 -9 89 -13 84 Z
M-20 70 C-21 55 4 47 23 50 C47 54 68 67 84 59 Q93 55 91 51 C99 53 92 64 80 65 C59 69 37 56 19 54 C-1 51 -16 58 -18 68 Z`],
['m',257,`M-1 74 C5 63 15 54 21 55 C28 55 24 64 21 71 C31 60 41 53 46 55 C51 57 49 64 45 71 C56 60 66 52 72 55 C81 58 59 83 61 90 C62 96 70 92 84 75 L86 76 C75 92 63 101 55 96 C47 91 56 77 62 65 C66 57 59 61 50 69 C42 76 35 91 32 96 H21 C31 76 41 60 37 61 C29 63 18 79 15 85 L9 96 H-2 L14 64 C18 55 8 65 1 75 Z`],
['S',352,`M10 64 C-2 60 -16 77 -10 89 C-6 98 19 99 37 92 C57 85 63 74 59 66 C51 50 19 47 19 30 C19 12 47 -4 72 -4 C91 -4 104 6 94 19 C85 31 66 32 63 25 C61 18 70 14 76 17 C69 16 64 22 68 25 C74 29 86 25 91 17 C97 7 87 0 74 0 C56 0 31 10 32 24 C33 41 72 45 73 65 C74 86 46 103 15 103 C-3 103 -21 94 -14 78 C-9 66 1 60 10 61 C21 62 23 76 12 80 C6 82 2 79 2 76 C10 80 19 67 10 64 Z`],
['t',427,`M-4 76 Q12 65 30 29 L42 27 Q35 39 28 53 L46 52 L44 55 L27 56 C13 82 11 88 13 91 C17 96 26 90 38 74 L39 76 C28 93 13 102 5 95 C-1 91 4 79 14 62 L-2 79 Z M3 57 L8 53 L40 53 L39 55 Z`],
['u',466,`M-2 76 C3 68 8 60 11 56 L22 55 Q5 88 8 91 C13 98 30 79 40 56 L51 55 C43 71 31 92 38 92 Q44 92 57 74 L58 77 C46 94 37 100 31 96 Q25 93 30 81 C17 98 6 101 0 94 C-6 87 6 73 5 69 L-2 79 Z`],
['c',518,`M32 70 C23 74 22 65 30 61 C33 60 31 57 28 58 C16 61 1 87 12 92 C21 96 36 87 46 74 L47 76 C37 93 15 102 4 95 C-9 89 5 59 26 55 C40 52 42 63 32 70 Z`],
['k',563,`M-5 76 C13 59 21 31 39 18 C51 8 63 14 55 30 C49 42 33 54 24 59 L15 75 C27 60 42 51 49 56 C59 64 42 74 27 76 C38 76 30 93 41 94 C54 96 74 74 87 72 C102 70 104 81 96 84 C92 86 88 84 88 80 C94 83 101 76 94 75 C77 70 50 113 31 97 C25 92 30 80 20 78 Q26 76 34 71 C44 65 43 55 34 61 Q22 67 13 82 L6 96 H-5 L10 64 Q6 69 0 78 Z M27 53 Q44 42 50 30 C58 16 52 13 45 20 Q34 32 27 53 Z`]
];

function wordmark(c='#ffe5a4') {

return '<g fill="'+c+'" fill-rule="evenodd">'+marks.map(([k,x,d])=>{
let paths = d.trim().split(/(?=M)/);
if (k==='o'||k==='k'){paths=[paths.slice(0,2).join(' '),...paths.slice(2)]}
return '<g transform="translate('+x+')">'+paths.map(q=>'<path d="'+q.replace(/\s+/g,' ')+'"/>').join('')+'</g>'}).join('')+'</g>'
}

let seed = 34131;
const {sin,cos,PI,round,max,min,floor}=Math,τ=2*PI;
const r = ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;
return seed/4294967296};
const between = (a,b)=>a+(b-a)*r(),pick=a=>a[floor(a.length*r())],n=x=>+(x.toFixed(1)),pt=(x,y)=>n(x)+' '+n(y);
const gold = '#f7ba53',ivory='#fff0c6';
const p = (d,f,o=1,ext='')=>'<path fill="'+f+'" '+(o==1?'':'opacity="'+o+'" ')+'d="'+d+'"'+ext+'/>';
const line = (d,f,w=1,o=1,ext='')=>'<path d="'+d+'" fill="none" stroke="'+f+'" stroke-width="'+n(w)+'" '+(o==1?'':'opacity="'+o+'" ')+'stroke-linecap="round"'+ext+'/>';

function group(s,transform='',ext='') {return '<g'+(transform?' transform="'+transform+'"':'')+ext+'>'+s+'</g>'}

function t(x,y,txt,font,size,c,ext='') {return '<text x="'+x+'" y="'+y+'" font-family="'+font+'" font-size="'+size+'" fill="'+c+'" '+ext+'>'+txt+'</text>'}
const roman = "Georgia, 'Times New Roman', serif",sans="'Segoe UI', Helvetica, Arial, sans-serif",mono="'Courier New', monospace";

function stops(q) {return q.map(([o,c,a=1])=>'<stop offset="'+o+'" stop-color="'+c+'" stop-opacity="'+a+'"/>').join('')}

function grad(id,q,s='x1="0" y1="0" x2="0" y2="1"') {return '<linearGradient id="'+id+'" '+s+'>'+stops(q)+'</linearGradient>'}
const motion = `<style>
/* Only a few small groups move; no animation is required to read the plate. */
@keyframes tide{0%,100%{opacity:.36}50%{opacity:.9}}
@keyframes gleam{0%,100%{opacity:.5}45%{opacity:1}}
@keyframes pass{0%,74%{opacity:0;transform:translate(0,0)}80%{opacity:.88}90%,100%{opacity:0;transform:translate(202px,72px)}}
.tide{animation:tide 6.8s ease-in-out infinite}.gleam{animation:gleam 5.5s ease-in-out infinite}.trail{animation:pass 17s linear -11s infinite}
@media(prefers-reduced-motion:reduce){.tide,.trail,.gleam{animation:none}.trail{opacity:0}}
</style>`
const esc = s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const inkFamily = "'DejaVu Sans Mono', 'Liberation Mono', Consolas, monospace";
const colors = ['#234669','#375d83','#387ba6','#4895b7','#65adc1','#87cecb','#c6dfcd'];
const glowColors = ['#715441','#986c3b','#b68a45','#d09951','#e9ac50','#f5bd62','#ffd585','#ffe2a6','#fff2c2'];
const f = (ar,i)=>ar[max(0,min(round(i),ar.length-1))];
const near = (x,y,r)=>x*x+y*y<r*r;

// Collect like colours into runs. Absolute glyph positions preserve the composition
// if the visitor has a different monospace font. No text is fetched externally.
class Type {
  constructor(size=12.6){this.size=size;this.set=new Map()}
  add(x,y,ch,c,angle=0,size=this.size) {
      if (!ch||ch===' ')return
      let key = [c,n(size)].join('/');
      if (!this.set.has(key))this.set.set(key,[]);
      const a = angle*PI/180;
      this.set.get(key).push([round(x-size*.33*sin(a)),round(y+size*.33*cos(a)),round(angle),ch])
  }
  markup(extra='') {
  let ret = '<g font-family="'+inkFamily+'" font-weight="bold" text-anchor="middle"'+extra+'>';
  for (let [k,marks] of this.set){let [c,s]=k.split('/');
      ret+='<text font-size="'+s+'" fill="'+c+'" x="'+marks.map(e=>e[0]).join(' ')+'" y="'+marks.map(e=>e[1]).join(' ')+'"'+(marks.some(e=>e[2])?' rotate="'+marks.map(e=>e[2]).join(' ')+'"':'')+'>'+esc(marks.map(e=>e[3]).join(''))+'</text>\n';
  }
  return ret+'</g>'
  }
}
// Integrate equal-length spacing along a curve. The letters themselves carry
// the brush angle: the path never appears in the SVG.
function ribbon(g,curve,cols,width,spacing=7,mask=()=>false) {
  let count = round(width/(spacing*1.18)), chars=['.\'·:;,~','.:=~:~','~:=%+=xo','=*o+:~','+~==-);','.:~:~.', '.:;.,'];
  for (let j=0;j<count;j++) {
  let offset = (j-(count-1)/2)*spacing*1.21;
  let strength=1-abs(j-(count-1)/2)/count*2;
  let pos = curve(0,offset),cadence=between(0,spacing);
  for (let i=1;i<=380;i++) {
    let b = i/380,q=curve(b,offset),dx=q[0]-pos[0],dy=q[1]-pos[1];cadence+=Math.hypot(dx,dy);
    if (cadence>spacing) {
        let [x,y]=q;
        let angle=Math.atan2(dy,dx)*180/PI;
        if (angle<-90)angle+=180;
        if (angle>90)angle-=180;
        if (!mask(x,y)&&r()>.11*(1-strength)) {
            let ch = pick(f(chars,j/count*6)),c=f(cols,(cols.length-1)*strength*.78+between(-1.2,1.3)+.7*sin(i*.045+j*.3));
            g.add(x,y,ch,c,angle,spacing*1.53)
        }
        cadence=0
    }pos=q
  }
  }
}
const abs = Math.abs;

function turning(g,cx,cy,size,angle,ratio,layers,spread,cols,mask,step=7) {
  ribbon(g,(t,v)=>{let a=t*τ*layers+angle,rad=(1-t)**1.34*size+6+v*(1-t*.72);
  return [cx+cos(a)*rad,cy+sin(a)*rad*ratio]},cols,spread,step,mask)
}

function crescent(g,cx,cy,size,step=7.55) {
  let radius = size+step*.9;
  for (let y=-size;y<=size;y+=step*1.02)for (let x=-size;x<=size;x+=step*.91) {
    let len = Math.hypot(x,y);
    if (len>size+.9) continue;
    let face = near(x-size*.38,y+size*.21,size*.8);
    let a = face?pick(['@','O','o','o','#','8','0']):pick(['%','#','*','@','&']);
    g.add(cx+x,cy+y,a,face?pick(['#fff5c0','#ffebae','#ffe49c','#fff5c2']):f(glowColors,6+between(-1.4,1.1)),0,step*1.56)
  }
  for (let i=0;i<10;i++) {
  let radius = size+step*.89+i*step*1.17,amt=round(τ*radius/step),off=r()*τ;
  for (let k=0;k<amt;k++) {
    let a = off+τ*k/amt,rr=radius+sin(a*4+off)*1.6,x=cx+rr*cos(a),y=cy+rr*sin(a)*(.99+i*.005);
    if (r()<i*.065||cy<80&&y>137) continue;
    let c = f(glowColors,7-i*.74+sin(a*4+off)*1.2);
    if (i>=6&&r()<.5)c=f(colors,8-i+r());
    g.add(x,y,pick(i<3?'@%+*:o=':i<6?'+*-:o);=':'~:·;.~'),c,a*180/PI+90,step*1.55)
  }
  }
}

function sparkle(g,x,y,size,warm=true) {
  let c = warm?'#ffe497':'#beebe5',c2=warm?'#d59648':'#70bbd1';
  g.add(x,y,'*',ivory,0,size*1.8);
  for (let i=0;i<4;i++) {
  let a = τ*i/4;
  g.add(x+cos(a)*size*.85,y+sin(a)*size*.77,i%2?'|':'-',c,0,size);
  g.add(x+cos(a)*size*1.22,y+sin(a)*size*1.36,':',c2,0,size*.82)
  }
}

function wind(m) {
  let w = m?660:1200,x=m?539:1001,y=m?72:114,R=m?29:44;
  let q = new Type(), stars=new Type(), b=new Type(); let hide=(px,py)=>near(px-x,py-y,R+64)||(m?(py>126&&px<480||py>135):px>123&&px<791&&py>103-.045*px&&py<255);
  for (let i=0;i<(m?78:225);i++) {
  let a = r()*w,h=r()*(m?137:310);
  if (!hide(a,h))q.add(a,h,pick('·.·.:˙·+'),pick([colors[1],colors[2],colors[4],'#c2ba8a']),0,pick([8,9.5,11,12]))
  }
  ribbon(q,(t,v)=>[w*t,m?30+18*sin(9*t+.28)+7*cos(t*16)+v:38+22*sin(8*t-.9)+10*cos(13*t+.5)+v*(1+.30*cos(13.2*t))*1.21],colors,m?60:69,m?8:7,hide);
  if (!m) {
  turning(q,865,138,170,2.75,.79,1.68,55,['#2e6790','#3e7a9b','#559fbb','#7bc5cf','#c8decd'],hide);
  turning(q,66,132,100,.61,.90,1.52,42,colors,hide,6.8);
  ribbon(q,(t,v)=>[697+521*t,237+28*sin(5.9*t+.21)+8*cos(12*t)+v*(.24+t)],colors,54,7,(x,y)=>hide(x,y)||x>1012&&y>206);
  ribbon(q,(t,v)=>[601*t,275+8*sin(4*t)+7*cos(11*t)+v*(1-t*.95)],colors.slice(1,5),46,7,hide);
  for (let [x,y,a] of [[59,86,14],[865,138,11],[714,26,11],[399,52,11],[1115,41,13],[1149,155,9],[122,214,6],[896,258,6]])sparkle(stars,x,y,a,x!==714&&x!==865);
  } else {
  turning(q,112,62,138,.7,.66,1.66,48,colors,hide,7.7);
  for (let [x,y,a] of [[110,61,10],[321,40,13],[435,95,9],[53,27,9]])sparkle(stars,x,y,a,x!==435)
  }
  crescent(b,x,y,R,m?7.8:7.5);
  return q.markup()+b.markup(' opacity=".77"')+stars.markup(' class="gleam"')+
  group(t(m?188:130,m?68:41,'· · · · · -*',mono,13,ivory,'transform="rotate(17 '+(m?188:130)+' '+(m?68:41)+')"'),'',' class="trail"')
}

function hills(q,w,h,m) {
  let sx = m?7.1:6.3,sy=m?9.9:9.2;
  for (let x=4;x<w;x+=sx) {
    let ridge = sin(x*.015)*.33+.23*cos(x*.023)+.14*sin(x*.047)+.06*sin(.12*x);
    let altitude = h-48+(m?36:45)*ridge+13*cos(.019*x+.45);
    let alt2 = h-25+25*sin(x*.013+.4)+7*cos(.025*x-.39);
    for (let y=h-4;y>altitude-1;y-=sy) {
      let surf = y-altitude,back=y<alt2,slope=sin(x*.03)*.34+cos(.015*x)*.34;
      let tone = back?f(['#2d577b','#3e7898','#5796a9','#8dbab7'],(45-surf)/21+slope+between(-.8,.5)):f(['#1a3e5d','#295475','#356b7d','#4a8590'],(20-surf)/29+slope+between(-.8,.5));
      let ch = surf<sy?(slope<0?'/':'\\'):back?pick('/:,:~;.=^'):pick('MW%#=x+#:');
      q.add(x,y,ch,tone,0,sx*1.59);
    }
  }
}

function harbor(q,w,Y,m) {
  for (let j=0;j<13;j++) {
  let y = Y+6+j*10;
  let step=m?8.45:7.9;
  for (let x=between(0,10);x<w;x+=step) {
    let refl = near(x-(m?523:983),0,45+j*2)||near(x-(m?181:324),0,26+j);
    let brush = sin(.089*x+.67*j)+cos(.041*x-.5*j)+sin(x*.017)+r();
    let c = refl&&brush>.41?f(glowColors,(brush+1.62)*1.39):f(['#112e49','#174066','#2d5779','#477a9a','#5599b3','#70b0bd'],brush*1.3+1.95-j*.13);
    if (brush<-.65&&r()<.69) continue;
    q.add(x,y+sin(x*.051+j*.25)*1.4,pick(refl&&brush>.4?'*=~#=-+m':'~~--=;.-·~='),c,0,step*1.57);
  }
  }
}
Type.prototype.clear=function(f) {
  for (let [k,marks] of this.set){let s=+k.split('/')[1];this.set.set(k,marks.filter(([x,y])=>!f(x,y-.33*s)))}
}

// Erase only the typographic cells under the visible span of each sprite row.
function stamp(q,x,y,rows,step,colors,sy=step*1.34) {
  let grid = rows.map(row=>[row.search(/[^ ]/),row.trimEnd().length]);
  q.clear((a,b)=>{
    let j = round((b-y)/sy);
    if (j<0||j>=rows.length) return false;
    let [lo,hi]=grid[j];
    return lo>=0&&a>x+(lo-1)*step&&a<x+hi*step;
  })
  rows.forEach((row,j)=>{[...row].forEach((ch,i)=>{
  if (ch===' ')return;
  let c = typeof colors==="function"?colors(ch,i,j):colors[ch]||colors.default;
  q.add(x+i*step,y+j*sy,ch,c,0,step*1.57)
  })})
}

function houses(q,m,Y) {
  let sx = 6.2,sy=8.35;
  for (let i=0;i<(m?7:11);i++) {
    let x = 30+i*(m?29:35),y=Y-sy*(r()>.63?4:3)-6;
    let co = pick(['#5d95a7','#7babc0','#528392','#cc845b','#c7865d']);
    let sh = pick(['#274664','#3e5f7b','#34637d']);
    stamp(q,x,y,['  /~\\  ',' /###\\_','| [] #|','|_+__-|'],sx,(ch,i,j)=>{
      if (ch==='+'||ch==='['||ch===']') return pick([gold,ivory,glowColors[2]]);
      return j<2?co:sh
    })
  }
  let rows = ['    +  ','    |  ','   /|\\','   /A\\','  /###\\','   |o|  ','   |:|  ','   |H|  ','___|H|_'];
  stamp(q,m?141:291,Y-sy*8-6,rows,sx,(ch,i,j)=>['o',':','+','H'].includes(ch)?'#ffdf92':j<=4?'#d69753':'#78a8b8');
}

function dome(q,w,Y,m) {
  const model = [
  '                         *        ',
  '                    ___ /|\\ ___   ',
  '                  ,=--O-+-O--=,  ',
  '     #\\         ,~ / ,/ | \\, \\ ~,',
  '     #XX\\      / /# /##|##\\ #\\ \\',
  '       \\##\\   / /##/###|###\\##\\ \\',
  '         \\##\\ | |##|###|###|##| |',
  '           \\#|_|__|___|___|__|_|',
  '             +=================+',
  '              | |||  |||  ||| | ',
  '              |/ O\\ / O\\ / O\\| ',
  '              || H| | H| | H|| ',
  '              || H| | H| | H|| ',
  '              |___|_|__|_|___| ',
  '             [=================]'];
  let step = m?6.12:7.1,x=w-step*35,y=Y-step*1.35*14;
  stamp(q,x,y,model,step,(ch,i,j)=>{
    if ('OH*'.includes(ch)) return j<4?ivory:'#ffbc54';
    if (i<14&&j<9) return ch==='X'||ch==='#'?'#9c6434':gold;
    if (j<8) return ch==='#'?f(['#17465a','#1e5260','#2b6873','#417e7e','#5a958f'],(31-i)/4.3):j<3?'#f7bd5d':'#bdc7a1';
    if (j==8||j===14) return '#879d99';
    if (j<10) return '#4c6c7c';
    return '#457189'
  });
}

function green(q,cx,y0,h,w) {
  for (let j=0;j<h;j++) {
    let x = cx+sin(j*.48+cx)*1.75-1.2*cos(j*.39),b=(.12+.88*(j/h)**.66)*w,step=5.8;
    let y = y0+8.1*j;
    q.clear((xx,yy)=>abs(xx-x)<b+2&&abs(yy-y)<5.4);
    for (let i=-floor(b/step);i<=floor(b/step);i++) {
      let l = i*step/b;
      q.add(x+i*step,y,pick(l<-.5?'/{}MY':l>.5?'YX|\\}':'{#MW%%&'),f(['#1a3551','#245961','#2c6c6e','#498f82','#82b997'],.8-1.5*l+between(-.92,1.2)),0,10);
    }
  }
}

function boat(q,x,y,m) {
  let sx = m?6.4:7.4,sy=sx*1.30;
  let rows = ['     <-+       ','       |       ','      /|\\      ','      /|#\\     ','     /*|##\\    ','    /**|###\\   ','   /+++|####\\  ','  /====|=====\\ ',' ______|_______',' \\XXXXXXXXXX/ ','  ~~~~~~~~~~  '];
  stamp(q,x,y,rows,sx,(ch,i,j)=>{
    if (j===0) return '#dd6f44'; if (j>8) return ch==='X'?'#527684':'#b2d1c9';
    if (ch==='|') return '#d1ded0';
    return i>7?ch==='#'?'#e2a447':ivory:ch==='*'?'#cc7f42':'#efc471'
  },sy);
}

function flowers(q,x,y,w,count) {
  for (let j=0;j<count;j++) {
    let a = between(x,x+w),b=y+between(0,40);
    for (let i=1;i<7;i++)q.add(a+i*2,b+i*8,pick(i%2?'/|\\':'|Yv'),pick(['#45785e','#8b975b','#63917c']),0,10.4);
    q.add(a,b,pick('*+#'),pick([gold,'#a36a35','#ffce82','#e8ac56']),0,between(12,19))
  }
}

function view(m) {
  let w = m?660:1200,h=m?534:492,Y=m?401:358,q=new Type();
  hills(q,w,Y,m);harbor(q,w,Y,m);
  q.clear((x,y)=>y>Y+3+4*sin(x*.025)&&x>w-(m?146:193)-(y-Y)*.3||x<.29*w+(y-h)*.85&&y>Y+24);
  houses(q,m,Y);dome(q,w,Y,m);
  // A brass railing gives the lone spectator a perch.

  for (let a=0;a<(m?25:40);a++) {
      let x = (m?21:80)+a*6.6,y=Y+(m?45:48);
      if (x>(m?165:268))break;
      q.add(x,y,'=',a%4?'#517588':'#89a49c',0,10.6);
      if (a%4===0)for (let j=1;j<5;j++)q.add(x,y+j*8,'|','#38556b',0,9.5)
  }
  // Light glints on the breakwater at the foot of the dome.
  for (let j=0;j<5;j++) for (let a=0;a<(m?15:20);a++) {
      let x = w-a*7-j*7-4,y=Y+8+j*8+3*sin(a*.31);
      q.add(x,y,'^/=-=::#/'[(j*5+a)%9],f(['#173957','#295573','#385e72','#638280'],(a%7)*.36+.64-j*.37),0,10.5);
  }
  green(q,m?21:33,Y-156,26,15);green(q,m?51:82,Y-96,19,13);
  if (!m)green(q,116,Y-68,16,9);
  boat(q,m?287:667,Y-23,m);
  stamp(q,m?70:149,Y+1,['     ____    ','    /#%%#\\   ','    |@@@/   ','     \\==   ','    /%##%\\  ',' __/##%#%|_ ','   |##%##|  ','   |#===#|  ','    |> <|   ','    [| |]   '],m?6.7:7.3,(ch,i,j)=>j<3?ch=='/'||ch=='\\'?'#f9c074':ch==='_'?'#ba9164':'#5a7792':j<8?(ch=='_'?'#93b4b4':i>7?'#edb251':i>5?'#e18d4a':'#b9603e'):'#547787');
  let flora = new Type(); flowers(flora,13,h-46,m?153:258,m?17:28);flowers(flora,w-(m?96:169),h-54,m?79:155,m?8:19);
  let name = group(wordmark('url(#word)'),m?'translate(59 154) rotate(-3 320 50) scale(.87)':'translate(142 108) rotate(-3 319 50) scale(.98)');
  let type = m?t(330,286,'Web   /   Games   /   Interactive art',roman,28,ivory,'text-anchor="middle" font-style="italic"'):t(455,253,'WEB  /  GAMES  /  INTERACTIVE ART',sans,19,ivory,'letter-spacing="4" text-anchor="middle"');
  let frame = '<rect x="9" y="9" width="'+(w-18)+'" height="'+(h-18)+'" rx="13" fill="none" stroke="#ffd8a3" stroke-width=".9" opacity=".43"/>';
  let each = t(118,251,'- - - +',mono,14,gold)+t(700,251,'+ - - -',mono,14,gold);
  let art = wind(m)+q.markup()+flora.markup()+frame+name+type+(m?'':each);
  let sea = grad('base',[[0,'#071327'],[.44,'#0b203b'],[.64,'#112d49'],[.74,'#10253d'],[1,'#031120']]);
  let outsvg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-labelledby="title desc">\n<title id="title">BroAmStuck</title><desc id="desc">A telescope watches a star above a harbour of letters. A wind of type blows over the hillside and a small sailboat returns by moonlight.</desc>\n'+motion+'<defs>'+sea+grad('word',[[0,'#fff7d9'],[.62,'#ffe9ae'],[1,'#f2bd71']])+'</defs>\n<rect width="'+w+'" height="'+h+'" rx="17" fill="url(#base)"/>\n'+art+'</svg>\n';
  fs.writeFileSync(out+'harbour'+(m?'-pocket':'')+'.svg',outsvg)
}
view(false);
view(true);

const models = JSON.parse(fs.readFileSync(assets + 'models_3d.json', 'utf8'));

// Painter-sort the public mesh in a fixed camera. There is no WebGL dependency.
function model(index,angle,pitch,maxW=300,maxH=149) {
let {faces,lines}=models['v'+index];
let θ=angle*PI/180,φ=pitch*PI/180;

function camera([x,y,z]) {
  let u = x*cos(θ)+z*sin(θ),w=-x*sin(θ)+z*cos(θ),v=y*cos(φ)-w*sin(φ),d=y*sin(φ)+w*cos(φ),k=380/(380-d)
  return [u*k,-v*k,d]
}
let mesh = faces.map(f=>({...f,pts:f.pts.map(camera)})), points=mesh.map(({pts})=>pts).flat(1);
let xs = points.map(v=>v[0]),ys=points.map(v=>v[1]),ow=max(...xs)-min(...xs),oh=max(...ys)-min(...ys);
let scale = min(maxW/ow,maxH/oh), xOffset=195-(min(...xs)+max(...xs))*.5*scale,yOffset=111-(min(...ys)+max(...ys))*.5*scale;
let point = ([x,y])=>pt(x*scale+xOffset,y*scale+yOffset);
let display = [];
let warm = ['#fbbf24','#fde047','#fef08a','#fde68a','#d97706','#f59e0b','#fef3c7','#b45309','#78350f','#9a3412'];
let tones = {'#0d4a3a':'#1a5751','#14532d':'#204448','#115e59':'#236e6a','#134e4a':'#16494a','#fde047':'#efbe6d','#fbbf24':'#d8934e','#f59e0b':'#c06a48','#b45309':'#a75839','#78350f':'#813c2b','#d97706':'#ab6437','#1d4ed8':'#22618a','#2563eb':'#38799c'};
let stroke = c=>warm.includes(c)?'#ffdc8f':c==='#115e59'?'#477064':c.includes('34d3')?'#abcfb3':'#8cbdc9';
for (let f of mesh){let depth=f.pts.reduce((a,c)=>a+c[2],0)/f.pts.length;
  let label = f.fill,base=tones[label]||label;
  let d = 'M'+f.pts.map(point).join('L')+'Z';
  let shape = p(d,base,1,' stroke="'+stroke(f.stroke)+'" stroke-width="'+(f.stroke==='#115e59'?.56:.9)+'" stroke-opacity="'+(f.stroke==='#115e59'?.64:.86)+'" stroke-linejoin="round"');
  display.push([depth,shape])
}
for (let l of lines){let a=camera(l.p0),b=camera(l.p1);display.push([(a[2]+b[2])*.5+.55,line('M'+point(a)+'L'+point(b),stroke(l.stroke),l.width*1.08,.86)])}
display.sort((a,b)=>a[0]-b[0]);
return display.map(a=>a[1]).join('');
}
// Each folio projects the owner's original architecture. The ambient light,
// sky, weather and water are type; the three foreground studies are linework.
function folio(index,angle,pitch,title) {
  const w = 392,h=265;
  const g = new Type(10),a=new Type(11);
  ribbon(g,(t,v)=>[w*t,30+15*sin(6*t+index)+v],colors,31,6.9);
  for (let i=0;i<4;i++)for (let x=5;x<w;x+=6.9) {
      let y = 161+8*i+2*sin(.06*x+i*.7);
      g.add(x,y,pick('~-=::..-·'),pick(colors.slice(0,4)),0,9.6);
  }
  if (index===1) {
      const halo = new Type();
      crescent(halo,319,51,18,5.4);
      halo.clear((x,y)=>y>=95||x<265);
      for (const [k,v] of halo.set)g.set.set(k,(g.set.get(k)||[]).concat(v));
      a.add(64,52,'v',ivory,0,11);a.add(77,41,'v',gold,0,14);a.add(80,60,'v',ivory,0,11);
  } else if (index===2) {
      for (let j=0;j<12;j++)for (let i=0;i<22;i++) {
          let x = (17*i-j*3.2+394)%392,y=12*j+between(-2,2);
          if (r()<.36||x>122&&x<280&&y>56) continue;
          a.add(x,y,'/',pick(['#4b889c','#6ca6b2','#77b8c0']),0,11);
      }
      ribbon(g,(t,v)=>[w*t,134+10*cos(t*τ-.7)+v*.87],['#5d9dae','#58989e','#7fb2aa'],23,6.3)
  }else {
      for (let i=0;i<56;i++)g.add(r()*390,12+r()*130,pick('.+.:·'),pick(colors.slice(1,6)));
      for (let [x,y,z] of [[63,49,15],[234,21,9],[328,74,7]])sparkle(a,x,y,z)
  }
  let hue = index===3?'#21506c':index===2?'#295662':'#915637';
  let sky = grad('dusk',[[0,'#07152b'],[.48,hue],[.68,'#142d46'],[1,'#071626']]);
  let s = '<rect width="392" height="265" rx="16" fill="url(#dusk)"/>';
  s+=g.markup(' opacity=".74"')+a.markup(index===2?' class="tide"':' class="gleam"');
  s+=model(index,angle,pitch,317,151);
  s+=line('M22 199H369','#e3b679',1,.63);
  s+=t(25,246,'F-Forum v'+index,roman,43,ivory,'font-weight="500"');
  s+=line('M335 242L358 219M338 219H358V239',gold,2.65);
  s+='<rect x="7" y="7" width="378" height="251" rx="13" fill="none" stroke="#ffe294" stroke-width="1" opacity=".41"/>';
  let board = '<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-labelledby="title desc">\n<title id="title">F-Forum v'+index+'</title><desc id="desc">'+title+'</desc>\n'+motion+'<defs>'+sky+'</defs>\n'+s+'</svg>\n';
  fs.writeFileSync(out+'forum-v'+index+'.svg',board)
}
folio(3,32,24,'The glass studio under a constellation of stars.');
folio(2,27,17,'The suspension bridge in a passing shower.');
folio(1,27,24,'A copper-roofed campus pavilion at first light.');
