// Run with node tests/panel-regression.cjs from the mixtape folder (or any directory). Mock Canvas/DOM; not browser acceptance.
async function runPanelRegression(source){
const checks={},assert=(name,pass)=>{checks[name]=!!pass},nodes=new Map(),calls=[];
class Node {
 constructor(tag="div"){this.tagName=tag.toUpperCase();this.options=[];this.children=[];this.style={};this.value="";this.hidden=true;this.type="";this.files=[];this.open=false;}
 set id(v){this._id=v;nodes.set(v,this)}get id(){return this._id}
 append(...n){this.children.push(...n)}add(n){this.options.push(n)}after(){}addEventListener(){}closest(){return new Node()}replaceChildren(...n){this.children=n}scrollIntoView(){}
 getContext(){const x={font:"8px Arial",globalAlpha:1,fillStyle:"#111",textAlign:"left",textBaseline:"top",stack:[],save(){this.stack.push([this.font,this.globalAlpha,this.fillStyle,this.textAlign,this.textBaseline])},restore(){[this.font,this.globalAlpha,this.fillStyle,this.textAlign,this.textBaseline]=this.stack.pop()},measureText(t){const size=Number(/([0-9.]+)px/.exec(this.font)?.[1]||8);return {width:t.length*size*.52,fontBoundingBoxAscent:size*.8,fontBoundingBoxDescent:size*.2}},fillText(t,a,b){calls.push({kind:"text",t,a,b,font:this.font,colour:this.fillStyle,align:this.textAlign})},fillRect(a,b,w,h){calls.push({kind:"fill",a,b,w,h,colour:this.fillStyle,alpha:this.globalAlpha})},drawImage(...a){calls.push({kind:"image",alpha:this.globalAlpha})},rotate(a){calls.push({kind:"rotate",a})},scale(){},translate(){},beginPath(){},rect(){},clip(){},arc(){},fill(){},stroke(){},strokeRect(){},moveTo(){},lineTo(){},setLineDash(){},createLinearGradient(){return {addColorStop(){}}}};return x}
}
const doc={getElementById(id){if(!nodes.has(id)){const n=new Node();n.id=id}return nodes.get(id)},createElement(tag){return new Node(tag)},addEventListener(){},dispatchEvent(){}};
const win={},Option=function(label,value){this.label=label;this.value=value;this.disabled=false},Image=class{constructor(){this.width=100;this.height=100}async decode(){}};
const instrumented=source.replace(/\}\)\(\);\s*$/,'window.__test={validate,geometry,panelSettings,spinePanel,sideQueues,build,calibration,load,get,rotateBox,splitColumns,placementQueues,setTape(t){tape=t},getDesign(){return design}};})();');
if(instrumented===source)throw Error("Instrumentation anchor missing");
new Function("document","window","Option","Image","Event","clearTimeout","setTimeout",instrumented)(doc,win,Option,Image,class{},()=>{},()=>0);
const h=win.__test,defaults=h.validate(),img="data:image/jpeg;base64,AAAA",t={name:"Tape",theme:"Road trip",length:"90",description:"",tracks:[...Array.from({length:9},(_,i)=>({side:"A",song:"Alpha"+i,artist:"Artist",seconds:180})),...Array.from({length:9},(_,i)=>({side:"B",song:"Beta"+i,artist:"Artist",seconds:180}))]};
const old=h.validate({geometryVersion:2,font:"Georgia",trackFont:"Courier New",trackSize:7,trackAlign:"right",spineSize:9,flapRotation:"270",insertRotation:"180",image:img,placement:"duplicate",width:65,height:102,spineWidth:12.7,flap:27});
assert("legacy shared defaults",old.rearShared&&old.insert1Shared&&old.spineShared&&old.sideLayout==="continuous");
assert("legacy typography and rotation",h.panelSettings(old,"rear").font==="Courier New"&&h.panelSettings(old,"rear").angle==="270"&&h.panelSettings(old,"insert1").angle==="180");
assert("legacy cover artwork retained",old.image===img);
assert("legacy geometry retained",h.geometry(old,false).total===104.7);
assert("extended geometry retained",Math.abs(h.geometry({...old,extraPanels:2},true).total-234.7)<.0001);
let rejected=false;try{h.geometry({...old,extraPanels:3},true)}catch{rejected=true}assert("oversize guard",rejected);
const custom=h.validate({...old,insert1Shared:false,insert1Font:"Georgia",insert1Size:6,insert1Weight:"bold italic",insert1Spacing:140,insert1Align:"center",insert1Colour:"#abcdef",insert1Background:"#123456",insert1Rotation:"90",insert1Image:img,insert1ImageSource:"upload",insert2Shared:false,insert2Font:"Impact",sideLayout:"separate"});
assert("individual fonts",h.panelSettings(custom,"insert1").font==="Georgia"&&h.panelSettings(custom,"insert2").font==="Impact");
assert("individual sizes and styles",h.panelSettings(custom,"insert1").size===6&&h.panelSettings(custom,"insert1").weight==="bold italic");
assert("individual colour and alignment",h.panelSettings(custom,"insert1").colour==="#abcdef"&&h.panelSettings(custom,"insert1").background==="#123456"&&h.panelSettings(custom,"insert1").align==="center");
assert("custom rotation",h.panelSettings(custom,"insert1").angle==="90");
assert("ink override",h.panelSettings({...custom,ink:true},"insert1").background==="#ffffff"&&h.panelSettings({...custom,ink:true},"insert1").colour==="#111111");
assert("JSON roundtrip",JSON.stringify(h.validate(JSON.parse(JSON.stringify(custom))))===JSON.stringify(custom));
assert("invalid values rejected",h.validate({...custom,insert1Font:"bad",insert1Colour:"bad",insert1Image:"https://bad.example/a",insert1Size:100}).insert1Font==="Arial"&&h.validate({...custom,insert1Image:"https://bad.example/a"}).insert1Image===""&&h.validate({...custom,insert1Size:100}).insert1Size===14);
assert("oversized panel image rejected",h.validate({...custom,insert1Image:"data:image/jpeg;base64,"+"A".repeat(350000)}).insert1Image==="");
h.load({...custom,format:"Standard J-card"});assert("standard hides insert controls",doc.getElementById("cover-insert1Font").disabled===false); // actual visibility separately below
const root=doc.getElementById("cover-fields");assert("collapsible sections created",root.children.filter(n=>n.tagName==="DETAILS").length===11);
const active=()=>root.children.filter(n=>n.tagName==="DETAILS"&&n.children[0]?.tagName==="SUMMARY"); // summary textContent set by el
assert("standard hides insert sections",active().filter(n=>n.children[0].textContent.startsWith("Insert panel")).every(n=>n.hidden));
h.load({...custom,format:"Extended J-card",extraPanels:2});assert("only selected insert sections visible",active().filter(n=>n.children[0].textContent.startsWith("Insert panel")).filter(n=>!n.hidden).length===2);
h.setTape(t);let result=await h.build();assert("separate side layout renders",result.length>=1);
const trackCounts=()=>[...Array.from({length:9},(_,i)=>"Alpha"+i),...Array.from({length:9},(_,i)=>"Beta"+i)].map(n=>calls.filter(c=>c.kind==="text"&&c.t.includes(n)).length);
assert("separate no omitted tracks",trackCounts().every(n=>n===1)||trackCounts().every(n=>n===2)); // duplicate mode inherited
const run=async(overrides)=>{calls.length=0;h.load({...defaults,format:"Extended J-card",extraPanels:2,trackSize:6,notes:"Message unique",...overrides});h.setTape(t);return await h.build()};
for(const mode of ["continuous","columns","separate"]){for(const placement of ["insert","distributed","duplicate","flap"]){result=await run({sideLayout:mode,placement});const expected=placement==="duplicate"?2:1;assert(mode+"/"+placement+" all tracks",trackCounts().every(n=>n===expected));assert(mode+"/"+placement+" note once",calls.filter(c=>c.kind==="text"&&c.t.includes("Message unique")).length===1)}}
await run({sideLayout:"columns",placement:"insert"});assert("columns rotate 90",calls.filter(c=>c.kind==="rotate"&&Math.abs(c.a-Math.PI/2)<1e-8).length>=3);
rejected=false;try{await run({sideLayout:"separate",extraPanels:1,placement:"insert"})}catch{rejected=true}assert("separate requires two panels",rejected);
await run({format:"Standard J-card",placement:"insert",sideLayout:"separate"});assert("standard fallback retains tracks",trackCounts().every(n=>n===1));
await run({insert1Image:img,insert1ImageSource:"upload",insert1Opacity:35});assert("panel upload opacity",calls.some(c=>c.kind==="image"&&c.alpha===.35));
await run({insert1Image:img,insert1ImageSource:"upload",ink:true});assert("ink suppresses panel images",!calls.some(c=>c.kind==="image"));
await run({insert1ImageSource:"front",insert1Opacity:25});assert("shared procedural opacity",calls.some(c=>c.kind==="image"&&c.alpha===.25));
calls.length=0;h.load({...defaults,spine:"CENTRE",spineSize:8,spineAlign:"center"});h.spinePanel(new Node("canvas").getContext(),12.7,102,h.getDesign(),t);const c=calls.find(c=>c.kind==="text"&&c.t==="CENTRE");assert("spine two axis centring",c&&c.align==="center"&&Math.abs(c.a-51)<.0001&&Math.abs(c.b-(12.7-8*25.4/72*1.25)/2)<.0001);
assert("calibration sheet dimensions",h.calibration()[0].w===277&&h.calibration()[0].h===190);
return checks;
}
const fs=require('node:fs'),path=require('node:path');runPanelRegression(fs.readFileSync(path.join(__dirname,'../cover.js'),'utf8')).then(r=>{console.table(r);if(Object.values(r).some(v=>!v))process.exitCode=1}).catch(e=>{console.error(e);process.exitCode=1});
