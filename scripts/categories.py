import re

# Prefer explicit inventory metadata; use conservative name-based fallbacks.
SLOTS = {1:'Head',2:'Neck',3:'Shoulder',4:'Shirt',5:'Chest',6:'Waist',7:'Legs',8:'Feet',9:'Wrist',10:'Hands',11:'Finger',12:'Trinket',13:'One-Hand',14:'Shield',15:'Ranged',16:'Back',17:'Two-Hand',18:'Bag',19:'Tabard',20:'Chest',21:'Main Hand',22:'Off-Hand',23:'Off-Hand',24:'Ammo',25:'Thrown',26:'Ranged',28:'Relic'}

def category(row, entry):
    name=row['name']; profession=row['profession'].lower()
    match=re.match(r'Enchant (.+?) - ',name,re.I)
    if match: return match[1]
    for field in ('slot','inventoryType','inventory_type','inventorySlot'):
        value=entry.get(field)
        if isinstance(value,dict): value=value.get('name') or value.get('id')
        if isinstance(value,str) and value.isdigit(): value=int(value)
        if isinstance(value,int) and value in SLOTS: return SLOTS[value]
        if isinstance(value,str) and value.lower() not in ('none','non-equip','non equip','0',''): return value
    tooltip=entry.get('description','')
    match=re.search(r'^(Head|Neck|Shoulders?|Chest|Wrist|Hands|Waist|Legs|Feet|Back|Ranged|Main Hand|Off[ -]Hand|One-Hand|Two-Hand|Finger|Trinket|Shirt|Bag)\s*(?:- |$)',tooltip,re.M|re.I)
    if match: return {'Shoulders':'Shoulder','Off Hand':'Off-Hand'}.get(match[1],match[1])
    patterns=[('Head',r'\b(helm|helmet|hood|circlet|crown|goggles|headband|hat|cap|coif)\b'),('Shoulder',r'\b(shoulders?|shoulderpads|pauldrons|mantle|spaulders)\b'),('Chest',r'\b(chestplate|breastplate|robe|robes|vest|tunic|hauberk|chestpiece)\b'),('Waist',r'\b(belt|girdle|sash)\b'),('Legs',r'\b(leggings|pants|trousers|legguards|legplates|kilt)\b'),('Feet',r'\b(boots|shoes|greaves|slippers|sandals)\b'),('Wrist',r'\b(bracers?|bindings|wristguards|cuffs)\b'),('Hands',r'\b(gloves|gauntlets|handguards|mitts)\b'),('Back',r'\b(cloak|cape)\b'),('Neck',r'\b(necklace|amulet|pendant|choker)\b'),('Finger',r'\b(ring|signet)\b'),('Shield',r'\bshield\b'),('Bag',r'\b(bag|pouch|satchel|quiver)\b'),('Wand',r'\bwand\b'),('Weapon',r'\b(sword|axe|mace|dagger|hammer|staff|blade|bow|rifle|gun|polearm)\b')]
    if profession=='alchemy': patterns=[('Potion',r'\bpotion\b'),('Elixir',r'\belixir\b'),('Flask',r'\bflask\b'),('Transmute',r'^transmute'),('Oil',r'\boil\b')]
    elif profession=='cooking': return 'Food / Drink'
    elif profession in ('first aid','firstaid'): patterns=[('Bandage',r'\bbandage\b'),('Anti-Venom',r'anti.venom')]
    else: patterns += [('Oil',r'\boil\b'),('Rod',r'\brod\b'),('Armor Kit',r'armor kit'),('Explosive',r'\b(bomb|grenade|dynamite)\b'),('Scope',r'\bscope\b'),('Ammunition',r'\b(bullet|shot|arrow|shells)\b'),('Material',r'\b(bar|bolt|cloth|leather|thread|powder|dust|tube|spring)\b')]
    for label,pattern in patterns:
        if re.search(pattern,name,re.I): return label
    return 'Other'
