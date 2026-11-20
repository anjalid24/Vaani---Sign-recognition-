export const prompts = [
 {id:'hello',word:'Hello',category:'Connection',hint:'Start with a greeting.',symbol:'01',color:'peach'},
 {id:'thanks',word:'Thank you',category:'Connection',hint:'A little appreciation goes a long way.',symbol:'02',color:'sage'},
 {id:'name',word:'Name',category:'Connection',hint:'Make your first introduction.',symbol:'03',color:'blue'},
 {id:'friend',word:'Friend',category:'People',hint:'Make room for a new connection.',symbol:'04',color:'yellow'},
 {id:'family',word:'Family',category:'People',hint:'Talk about the people close to you.',symbol:'05',color:'peach'},
 {id:'teacher',word:'Teacher',category:'People',hint:'A person who helps you learn.',symbol:'06',color:'sage'},
 {id:'water',word:'Water',category:'Everyday',hint:'Begin with an everyday essential.',symbol:'07',color:'blue'},
 {id:'food',word:'Food',category:'Everyday',hint:'Bring learning to the table.',symbol:'08',color:'yellow'},
 {id:'home',word:'Home',category:'Everyday',hint:'A familiar place to begin.',symbol:'09',color:'sage'},
 {id:'help',word:'Help',category:'Everyday',hint:'A useful word to look up and practise.',symbol:'10',color:'peach'},
 {id:'learn',word:'Learn',category:'Learning',hint:'There is always a next step.',symbol:'11',color:'yellow'},
 {id:'school',word:'School',category:'Learning',hint:'Keep your curiosity close.',symbol:'12',color:'blue'}
];
export const KEY='vaani-learning-v1';
export function cleanState(value){
 const allowed=new Set(prompts.map(p=>p.id));
 const ids=v=>Array.isArray(v)?[...new Set(v.filter(x=>allowed.has(x)))]:[];
 return {saved:ids(value?.saved),reviewed:ids(value?.reviewed)};
}
export function selectPrompts({query='',category='All',savedOnly=false,state={saved:[]}}={}){
 const term=query.trim().toLocaleLowerCase();
 return prompts.filter(p=>(category==='All'||p.category===category)&&(!savedOnly||state.saved.includes(p.id))&&`${p.word} ${p.category}`.toLocaleLowerCase().includes(term));
}
export function toggleSaved(state,id){
 if(!prompts.some(p=>p.id===id))return cleanState(state);
 return cleanState({...state,saved:state.saved.includes(id)?state.saved.filter(x=>x!==id):[...state.saved,id]});
}
export function markReviewed(state,id){return cleanState({...state,reviewed:[...state.reviewed,id]});}
