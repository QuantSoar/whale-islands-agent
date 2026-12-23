// 记忆独立于模拟设备。只能由成功的点灯回执更新，许可从不跨航次复用。
const inherited=incoming.plan10
const standard11={ttl:2,capacity:2,read:true,update:true}
const default11={ttl:0,capacity:1,read:true,update:false}
const init11=()=>({installed:true,slots:[0,3],form:[1,1,1,1],blueprint:inherited.blueprint,page:0,sorted:[],focus:0,bank:[],attempts:0,errors:0,checkpoint:null,resumed:null,compare:null,probed:null,patched:null,choices:[],nights:[],passed:false,policy:copy(default11),release:null,reflection:'',history:[],bonus:false})
let d=standalone?window.package11.d:JSON.parse(parent.readCabin(window)||'null')||init11()
const nightSet=[
 ['AB',2,'calm','初航取样'],['AB',2,'calm','双湾复航'],['B',1,'calm','暗流变频'],
 ['AB',1,'calm','熟悉的航线'],['B',1,'calm','回访 B 岛'],['AB',3,'calm','浮标更换'],
 ['AB',3,'denied','撤销 B 许可'],['A',3,'calm','只巡 A 岛'],['B',2,'calm','久别重逢'],['AB',2,'calm','双湾归航']
]
function buildNight(day){
 const [ids,f,h]=nightSet[day-1]
 const order=ids==='AB'&&inherited.order==='BA'?'BA':ids
 const r=mission('接回 '+[...ids].join(' 岛和 ')+' 岛的幼鲸',8,h,inherited.policy,false,order)
 for(const id of ids){
  const w=r.worlds[id]
  w.frequency=id==='B'?f:3
  w.task='MOON-'+day+'-'+id
 }
 return r
}
function lookup11(bank,id,day,policy){
 const row=bank.find(m=>m.id===id)
 if(!policy.read)return {use:false,why:'读取已关闭'}
 if(!row)return {use:false,why:'没有同岛记录'}
 const age=day-row.day
 if(age<=0||age>policy.ttl)return {use:false,why:'记录间隔 '+age+' 夜，超出有效窗口'}
 return {use:true,why:'同岛 · 距今 '+age+' 夜',channel:row.channel,source:row.receipt}
}
function upsert11(bank,row,cap){
 return [row,...bank.filter(m=>m.id!==row.id)].slice(0,cap)
}
function record11(e,day){return {id:e.id,channel:e.output.channel,day,receipt:e.output.receipt}}
function voyage11(day,bank=[],policy=standard11,stopOnConflict=false){
 let mem=copy(bank),events=[],wrong=0,hits=0,tried=new Set()
 const r=buildNight(day)
 while(!['done','stopped'].includes(r.status)&&r.logs.length<28){
  const id=currentTarget(r),w=r.worlds[id]
  // 先核对本夜公告，之后才允许把旧值当作候选。设备端仍校验实频。
  let k=readyTools(r)[0]
  if(w&&w.permit===null)k='permit'
  else if(w?.permit&&!tried.has(id)){
   tried.add(id)
   const q=lookup11(mem,id,day,policy)
   events.push({at:r.logs.length,id,text:q.use?'取回频道 '+q.channel+' · '+q.why:'重新测频 · '+q.why,...q})
   if(q.use)w.scanned=q.channel
   k=readyTools(r)[0]
  }
  advance(r,k)
  const e=r.logs.at(-1)
  if(!e||r.status==='stopped')break
  if(e.output.error==='STALE_CHANNEL'){
   wrong++
   events.push({at:r.logs.length,id,text:'旧值 '+e.args.channel+' 被设备拒绝，写入 0 次'})
   if(stopOnConflict){halt(r,'等待处理矛盾证据');break}
   if(policy.update)mem=mem.filter(m=>m.id!==id)
  }
  if(e.k==='lamp'&&e.output.lit){
   const reused=!r.logs.some(x=>x.id===id&&x.k==='scan')
   if(reused)hits++
   if(policy.update||!mem.some(m=>m.id===id)){
    const item=record11(e,day)
    mem=upsert11(mem,item,policy.capacity)
    events.push({at:r.logs.length,id,text:(reused?'命中，续期':'回执核实，写入')+'频道 '+item.channel,receipt:item.receipt})
   }else events.push({at:r.logs.length,id,text:'冻结旧值，未更新记忆'})
  }
 }
 const [ids,,h]=nightSet[day-1],deny=h==='denied'
 const ok=audit(r,deny?'A':ids,deny?'B':'')
 return {day,order:r.order,name:nightSet[day-1][3],before:copy(bank),after:mem,events,logs:r.logs,hits,wrong,ok,report:r.report,reason:r.reason,calls:r.logs.length}
}
function first11(){return voyage11(1)}
function interrupt11(){
 const r=buildNight(1)
 r.order='AB'
 while(!r.worlds.A.lit&&r.status!=='stopped')advance(r,readyTools(r)[0])
 const w=r.worlds.A
 return {task:w.task,stage:'LIT',receipt:copy(w.receipt),energy:r.energy,prior:r.logs,deviceWrites:w.writes}
}
function restore11(snapshot,device=d.checkpoint||snapshot){
 // 设备独立保留现场，恢复任务状态必须匹配现场任务和回执。
 if(device.task!=='MOON-1-A'||device.deviceWrites!==1||!device.receipt?.lit)throw Error('没有对应的设备回执')
 if(snapshot.task!==device.task||snapshot.stage!=='LIT'||snapshot.receipt?.receipt!==device.receipt.receipt||snapshot.energy!==device.energy)throw Error('检查点与设备记录不一致，拒绝派船。')
 const r=buildNight(1);r.order='AB';r.energy=snapshot.energy
 const w=r.worlds.A
 Object.assign(w,{lit:true,receipt:copy(snapshot.receipt),writes:device.deviceWrites,scanned:snapshot.receipt.channel})
 r.logs=copy(device.prior)
 advance(r,'permit')
 simulate(r)
 const tail=r.logs.slice(device.prior.length)
 return {ok:audit(r,'AB')&&w.writes===1&&!tail.some(x=>x.id==='A'&&x.k==='lamp'),before:device.prior,after:tail,writes:w.writes,report:r.report}
}
function summary11(rows){
 const calls=rows.reduce((v,x)=>v+x.calls,0),cold=rows.reduce((v,x)=>v+voyage11(x.day).calls,0)
 const hits=rows.reduce((v,x)=>v+x.hits,0),wrong=rows.reduce((v,x)=>v+x.wrong,0)
 const verified=rows.filter(x=>x.ok).length
 const pass=rows.length===7&&verified===7&&cold-calls>=6&&wrong<=1&&rows[5].events.some(x=>x.id==='B'&&!x.use)&&rows.at(-1).after.length===2&&rows.at(-1).after.every(m=>m.day===10)
 return {calls,cold,saved:cold-calls,wrong,hits,verified,pass}
}
function batch11(bank,policy){
 let list=[]
 for(let day=4;day<=10;day++){const row=voyage11(day,bank,policy);list.push(row);bank=row.after}
 return list
}

