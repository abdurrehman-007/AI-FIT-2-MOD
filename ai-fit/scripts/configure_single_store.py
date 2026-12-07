"""Explicit local migration preserving the requested existing account/inventory."""
import argparse,json,sqlite3,hashlib
from pathlib import Path
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
def migrate(apply=False):
 path=ROOT/'instance/aifit.sqlite3';uid=hashlib.sha256(b'abdulrehmankhokhar401@gmail.com').hexdigest()
 with sqlite3.connect(path) as db:
  def rows(c):return [json.loads(r[0]) for r in db.execute('SELECT body FROM documents WHERE collection=?',(c,))]
  users=rows('users');stores=rows('stores');products=rows('products')
  master=next((u for u in users if u['id']==uid),None);assert master,'Existing master account is required'
  primary=next((s for s in stores if s['name']=='ABDUR REHMAN'),None);assert primary and primary['owner']==uid and master.get('store')==primary['id']
  extras=[s for s in stores if s['id']!=primary['id']]
  targets=[p for p in products if p['store']==primary['id']]
  def audience(p):
   if p.get('audience') in ('male','female','unisex'):return p['audience']
   name=p['name'].lower()
   if 'test female' in name or any(k in name for k in ('cornflower tassel','lavender mist','blush garden','wrap-waist')):return 'female'
   if 'test male' in name:return 'male'
   return 'unisex'
  from collections import Counter
  result={'primary_store':primary['name'],'existing_master_retained':True,'products_preserved':len(targets),'remove_stores':[s['name'] for s in extras],'clothing_audiences':dict(Counter(audience(p) for p in targets)),'neutral_items':'Items without explicit menswear/womenswear naming are Unisex; master can edit. No photo-based gender inference.'}
  if not apply:return result
  backup=ROOT/'instance/migrations'/datetime.now(timezone.utc).strftime('single-store-%Y%m%d-%H%M%S');backup.mkdir(parents=True,exist_ok=False)
  with sqlite3.connect(backup/'before.sqlite3') as destination:db.backup(destination)
  original_password=master['password'];original={p['id']:{k:v for k,v in p.items() if k!='audience'} for p in targets}
  with db:
   def put(c,r):db.execute('INSERT INTO documents(collection,id,body) VALUES(?,?,?) ON CONFLICT(collection,id) DO UPDATE SET body=excluded.body',(c,r['id'],json.dumps(r)))
   extra_ids={s['id'] for s in extras}
   for s in extras:db.execute('DELETE FROM documents WHERE collection=? AND id=?',('stores',s['id']))
   for p in products:
    if p['store'] in extra_ids:db.execute('DELETE FROM documents WHERE collection=? AND id=?',('products',p['id']))
    elif p['store']==primary['id']:put('products',{**p,'audience':audience(p)})
   for u in users:
    if u['id']==uid:put('users',{**u,'role':'master'})
    elif u.get('store') in extra_ids:put('users',{**u,'store':None,'role':'customer'})
   put('settings',{'id':'deployment','single_store_id':primary['id'],'master_uid':uid})
   after={p['id']:{k:v for k,v in p.items() if k!='audience'} for p in rows('products') if p['store']==primary['id']}
   assert after==original,'Inventory changed beyond audience metadata'
   assert next(u for u in rows('users') if u['id']==uid)['password']==original_password
   assert len(rows('stores'))==1
  result['backup']=str(backup);result['applied']=True
  (backup/'migration.json').write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');print(json.dumps(migrate(parser.parse_args().apply),indent=2))
