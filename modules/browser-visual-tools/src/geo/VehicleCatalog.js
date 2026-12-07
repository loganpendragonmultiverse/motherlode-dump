export const VEHICLES=[
 {id:'compact',name:'Coast Compact',price:100,color:'#d2b967',length:3.55,cabin:1.8,height:1.42,type:'hatch'},
 {id:'touring',name:'Island Touring',price:400,color:'#32768b',length:4.25,cabin:2.05,height:1.46,type:'sedan'},
 {id:'wagon',name:'Coastal Wagon',price:100,color:'#57766c',length:4.25,cabin:2.8,height:1.48,type:'wagon'},
 {id:'suv',name:'Ridge SUV',price:150,color:'#bcc2b6',length:4.2,cabin:2.55,height:1.68,type:'suv'},
 {id:'sport',name:'Reef Coupe',price:150,color:'#ab4b3d',length:4.15,cabin:1.7,height:1.25,type:'coupe'},
 {id:'pickup',name:'Trail Pickup',price:100,color:'#837b68',length:4.25,cabin:1.65,height:1.58,type:'pickup'}
];
export const vehicleById=id=>VEHICLES.find(v=>v.id===id)||VEHICLES[1];
export function readCitySave(raw){let s;try{s=JSON.parse(raw);}catch{}const garage=[...new Set((Array.isArray(s?.garage)?s.garage:s?.owned?['touring']:[]).filter(id=>VEHICLES.some(v=>v.id===id)))];return {credits:Number.isFinite(s?.credits)?Math.max(0,Math.min(1000,s.credits)):1000,owned:garage.length>0,garage,selected:garage.includes(s?.selected)?s.selected:garage[0]||'touring'};}
export function purchaseCar(save,id='touring'){const v=VEHICLES.find(v=>v.id===id);save.garage??=save.owned?['touring']:[];if(!v||save.garage.includes(id)||save.credits<v.price)return false;save.credits-=v.price;save.garage.push(id);save.owned=true;save.selected=id;return true;}
