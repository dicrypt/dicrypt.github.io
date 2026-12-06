import json, re, time, argparse, urllib.request, urllib.parse
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
BASE='https://thewowdb.com/api/v1/'
from descriptions import plain, clean_description, FORMAT_VERSION
from categories import category as classify
def get(path):
    time.sleep(.55)
    with urllib.request.urlopen(urllib.request.Request(BASE+path,headers={'User-Agent':'MementoProfessionDirectory/1.0','Accept':'application/json'}),timeout=12) as r: return json.load(r)
def resolve(row):
    kind,id,name=row['kind'],row['id'],row['name']
    # Enchant exports may contain spell IDs incorrectly labeled as item IDs.
    if kind in ('spell','item'):
        try:
            s=get(f'forever/spell/{id}')
            if s.get('name','').casefold()==name.casefold() and s.get('description'):
                return {'description':plain(s['description']),'source':s.get('links',{}).get('html','https://thewowdb.com/'),'kind':'spell','id':id}
        except Exception as e: print(f"[LOOKUP FAILED] {name}: {e}")
    if kind=='item':
        try:
            t=get(f'tooltip/forever/item/{id}')
            actual=t.get('name','')
            # Never attach an unrelated item to a recipe based solely on ID.
            normalized=re.sub(r'^(formula|recipe|pattern|plans|schematic):\s*','',actual,flags=re.I)
            if normalized.casefold()==name.casefold():
                desc=t.get('html') or t.get('description')
                if isinstance(desc,str) and desc.strip():
                    result={'description':plain(desc),'raw_description':desc,'source':t.get('links',{}).get('html','https://thewowdb.com/'),'kind':'item','id':id}
                    for field in ('slot','inventoryType','inventory_type','inventorySlot'):
                        if field in t: result[field]=t[field]
                    return result
        except Exception as e: print(f"[LOOKUP FAILED] {name}: {e}")
    return None
def main():
    p=argparse.ArgumentParser(); p.add_argument('--offline',action='store_true'); p.add_argument('--refresh',action='store_true'); args=p.parse_args()
    cachepath=ROOT/'data/cache.json'; cache=json.loads(cachepath.read_text()) if cachepath.exists() else {}
    overrides=json.loads((ROOT/'data/overrides.json').read_text()); rows={}; members=set()
    for f in sorted((ROOT/'data').glob('*/*.md')):
        content=f.read_text(encoding='utf-8-sig'); player=re.search(r'^\*\*Player:\*\*\s*([^,\n]+)',content,re.M); player=player.group(1).strip() if player else f.parent.name
        profession=f.stem.replace('-',' ').title(); members.add(player)
        for name,kind,id in re.findall(r'\[([^\]\n]+)\]\(https://www\.wowhead\.com/forever/(item|spell)=(\d+)[^)]*\)',content):
            key=f'{profession}:{kind}:{id}:{name}'; category=re.match(r'Enchant (.+?) - ',name)
            row=rows.setdefault(key,dict(name=name,kind=kind,id=int(id),profession=profession,category=category.group(1) if category else 'Other',crafters=[]))
            if player not in row['crafters']: row['crafters'].append(player)
    counts={'refreshed':0,'failed':0,'cached':0,'formatted':0}
    for key,row in rows.items():
        lookup=f"{row['kind']}:{row['id']}"
        override=overrides.get(lookup,{})
        entry=cache.get(key)
        if not args.offline and not override.get('description') and (args.refresh or not entry):
            try:
                found=resolve(row)
                if found and clean_description(found['description'],row['name'],found['kind']):
                    cache[key]=entry=found
                    counts['refreshed']+=1
                    print(f"[REFRESHED] {row['name']}")
                else:
                    counts['failed']+=1
                    print(f"[NO MATCH] {row['name']} (retaining cache if available)")
            except Exception as e:
                counts['failed']+=1; print(f"[FAILED] {key}: {e}")
        elif entry: counts['cached']+=1
        if entry and entry.get('description'):
            if entry.get('format_version')!=FORMAT_VERSION:
                entry.setdefault('raw_description',entry['description'])
                entry['description']=clean_description(plain(entry['raw_description']),row['name'],entry.get('kind',row['kind']))
                entry['format_version']=FORMAT_VERSION
                counts['formatted']+=1
            cache[key]=entry
        merged={**(entry or {}),**override}
        row.update({k:v for k,v in merged.items() if k not in ('raw_description','format_version')})
        row['category']=override.get('category') or classify(row,merged)
        row['url']=f"https://www.wowhead.com/forever/{row['kind']}={row['id']}"
    print('Build summary: '+', '.join(f'{k}={v}' for k,v in counts.items()))
    cachepath.write_text(json.dumps(cache,indent=2,ensure_ascii=False)+'\n'); (ROOT/'site/recipes.json').write_text(json.dumps({'updated':datetime.now(timezone.utc).isoformat(),'recipes':list(rows.values())},ensure_ascii=False,indent=2))
    print(f'{len(rows)} recipes, {len(members)} members, {sum(bool(r.get("description")) for r in rows.values())} descriptions')
if __name__=='__main__': main()
