// Removes report cards that reached the mailbox in a given time window (for test reports sent by mistake).
//   node clean.mjs FROM_MS TO_MS      (needs CLOUDFLARE_API_TOKEN; prints the times of what it removed)
import {execFileSync} from "node:child_process";
const T=process.env.CLOUDFLARE_API_TOKEN,BASE=process.env.CF_API||"https://api.cloudflare.com/client/v4",[from,to]=process.argv.slice(2).map(Number);
if(!T||!(from>0)||!(to>from)||to-from>36e5)throw new Error("usage: FROM_MS TO_MS (at most one hour apart)");
const run=a=>execFileSync("node",["cf.mjs",...a],{cwd:new URL(".",import.meta.url).pathname,encoding:"utf8"}).trim();
const id=run(["account"]),ns=run(["kv","ARABIBAZI"]),H={authorization:"Bearer "+T};
const keys=[];let cur="";
do{const r=await (await fetch(`${BASE}/accounts/${id}/storage/kv/namespaces/${ns}/keys?prefix=r:&limit=1000${cur?"&cursor="+cur:""}`,{headers:H})).json();
 if(!r.success)throw new Error("list: "+JSON.stringify(r.errors));keys.push(...r.result);cur=r.result_info&&r.result_info.cursor||""}while(cur);
const hit=keys.filter(k=>k.metadata&&k.metadata.at>=from&&k.metadata.at<=to);
console.log(`reports in the mailbox: ${keys.length}; in the window: ${hit.length}`);
for(const k of hit){const r=await (await fetch(`${BASE}/accounts/${id}/storage/kv/namespaces/${ns}/values/${encodeURIComponent(k.name)}`,{method:"DELETE",headers:H})).json();
 console.log((r.success?"removed ":"FAILED ")+new Date(k.metadata.at).toISOString())}
