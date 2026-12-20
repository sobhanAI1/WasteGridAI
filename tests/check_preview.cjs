/* Test rendering functions and selected event handlers without real browser DOM. */
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync('WasteGrid_AI_V0.2_Preview.html','utf8').split('<script>')[1].split('</script>')[0];
const elements=new Map();
function decode(s){return s.replace(/&amp;/g,'&').replace(/&#39;/g,"'").replace(/&quot;/g,'"').replace(/&lt;/g,'<').replace(/&gt;/g,'>')}
function elem(id){if(elements.has(id))return elements.get(id);let e={id,value:'',style:{},disabled:false,selectedIndex:0,textContent:'',files:[]};Object.defineProperty(e,'innerHTML',{get(){return e.html||''},set(s){e.html=s;if(id==='view'){for(let m of s.matchAll(/<(?:select|input|button|div|p|img)[^>]*\bid="([^"]+)"[^>]*>/g)){let k=m[1],el=elem(k),v=m[0].match(/\bvalue="([^"]*)"/);if(v)el.value=decode(v[1]);}for(let m of s.matchAll(/<select[^>]*\bid="([^"]+)"[^>]*>([\s\S]*?)<\/select>/g)){let v=m[2].match(/<option>([^<]*)<\/option>/);if(v)elem(m[1]).value=decode(v[1]);}}else if(/<option>/.test(s)){let v=s.match(/<option>([^<]*)<\/option>/);if(v)e.value=decode(v[1])}}});elements.set(id,e);return e}
['nav','view','state','category','reset'].forEach(elem);
const ctx=vm.createContext({document:{getElementById:elem,querySelectorAll:()=>[]},window:{scrollTo(){}},alert:()=>{},structuredClone,console,Date,URL,Math});
vm.runInContext(src,ctx);
for(let i=0;i<20;i++){vm.runInContext('page='+i+';render()',ctx);assert(elem('view').innerHTML.includes('<h1>'),'no heading '+i)}
vm.runInContext('page=15;render()',ctx);
assert(!elem('intSubmit').disabled,'first demo bid is blocked');
elem('intSubmit').onclick();assert.equal(vm.runInContext('ibids.length',ctx),1);
elem('intAccept').onclick();assert(vm.runInContext('ibids[0].status',ctx).startsWith('Reserved'));
vm.runInContext('page=17;render()',ctx);
elem('recReceived').value='100';elem('recRecovered').value='70';elem('recTreat').value='10';elem('recStored').value='5';elem('recDisposed').value='5';elem('recSave').onclick();
assert.equal(vm.runInContext('data.importReceipts[0].unresolved_t',ctx),10);
console.log('20 preview sections rendered in DOM stub; international bid, reservation and receipt update passed. Not a visual browser test.');
