import json, re, time, argparse, urllib.request, urllib.parse
from categories import category as classify
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
BASE='https://thewowdb.com/api/v1/'
class Plain(HTMLParser):
    def __init__(self): super().__init__(); self.parts=[]
    def handle_data(self,s): self.parts.append(s)
    def handle_starttag(self,tag,attrs):
        if tag in ('br','tr','div','p'): self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ('tr','div','p'): self.parts.append('\n')
def plain(s):
    p=Plain(); p.feed(s); return ' '.join(''.join(p.parts).split())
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
        except Exception: pass
    if kind=='item':
        try:
            t=get(f'tooltip/forever/item/{id}')
            actual=t.get('name','')
            # Never attach an unrelated item to a recipe based solely on ID.
            normalized=re.sub(r'^(formula|recipe|pattern|plans|schematic):\s*','',actual,flags=re.I)
            if normalized.casefold()==name.casefold():
                desc=t.get('description')
                if not desc and t.get('html'): desc=plain(t['html'])
                if desc: return {'description':plain(desc),'source':t.get('links',{}).get('html','https://thewowdb.com/'),'kind':'item','id':id, **{k:t[k] for k in ('slot','inventoryType','inventory_type','inventorySlot') if k in t}}
        except Exception: pass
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
    for key,row in rows.items():
        lookup=f"{row['kind']}:{row['id']}"; entry=overrides.get(lookup) or cache.get(key)
        if not args.offline and lookup not in overrides and (args.refresh or not entry):
            try:
                found=resolve(row)
                if found: cache[key]=entry=found
            except Exception as e: print(key,e)
        row['category']=(entry or {}).get('category') or classify(row,entry or {}); row.update(entry or {}); row['url']=f"https://www.wowhead.com/forever/{row['kind']}={row['id']}"
    cachepath.write_text(json.dumps(cache,indent=2,ensure_ascii=False)+'\n'); (ROOT/'site/recipes.json').write_text(json.dumps({'updated':datetime.now(timezone.utc).isoformat(),'recipes':list(rows.values())},ensure_ascii=False,indent=2))
    print(f'{len(rows)} recipes, {len(members)} members, {sum(bool(r.get("description")) for r in rows.values())} descriptions')
if __name__=='__main__': main()
