/* Public catalog fallback. No account, token or private media is cached here. */
const PublicCatalog=(()=>{
 let snapshot, offline=false, checking;
 const message='The GPU / laptop backend is offline. You can browse garments; image generation will be available when it is running again.';
 async function load(){
  if(!snapshot){const r=await fetch('/public-catalog/catalog.json',{cache:'no-store'});if(!r.ok)throw Error('Public catalog is not available. Please retry.');snapshot=await r.json();if(snapshot.version!==1)throw Error('Invalid public catalog.');}
  return snapshot;
 }
 async function activate(){await load();offline=true;}
 function data(path){
  if(!snapshot)return null;
  if(path==='/bootstrap')return {csrf:'',user:null,stores:snapshot.stores,default_store:snapshot.default_store,tryon_ready:false,model_ready:false,auth_backend:'offline',public_url:location.origin,share_url:location.origin};
  if(path.startsWith('/products?')){const id=new URLSearchParams(path.split('?')[1]).get('store');return snapshot.catalogs[id]||{products:[],store:null};}
  if(path.startsWith('/store-access/')){const s=snapshot.catalogs[decodeURIComponent(path.split('/').pop())]?.store;return s?{allowed:s.customer_access_allowed,enabled:s.in_store_access_enabled,owner:false}:null;}
  return null;
 }
 async function ping(){
  if(checking)return checking;
  checking=(async()=>{const c=new AbortController(),timer=setTimeout(()=>c.abort(),5000);try{
   const r=await fetch('/api/bootstrap',{cache:'no-store',signal:c.signal});if(!r.ok)return null;
   const b=await r.json();if(!Array.isArray(b.stores)||!('csrf' in b))return null;return b;
  }catch{return null}finally{clearTimeout(timer);checking=null}})();return checking;
 }
 function image(product){return snapshot?.catalogs[product.store]?.products.find(p=>p.id===product.id)?.catalog_image;}
 return {load,activate,data,ping,image,message,get offline(){return offline},get published(){return snapshot?.published_at},online(){offline=false}};
})();
