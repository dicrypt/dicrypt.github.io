import re
from html import unescape
from html.parser import HTMLParser

FORMAT_VERSION = 3
SLOT = r'Head|Neck|Shoulders?|Chest|Wrist|Hands|Waist|Legs|Feet|Back|Ranged|Main Hand|Off[ -]Hand|One-Hand|Two-Hand|Held In Off-hand|Finger|Trinket|Shirt|Bag'
TYPE = r'Cloth|Leather|Mail|Plate|Wand|Sword|Dagger|Staff|Mace|Axe|Shield|Gun|Bow|Crossbow|Polearm|Fist Weapon|Enchanting Bag|Soul Bag|Bag'

class TooltipParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.skip=0
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style'): self.skip += 1
        if tag in ('br','div','p','tr','li','table'): self.parts.append('\n')
        if tag in ('td','th'): self.parts.append(' ')
    def handle_endtag(self, tag):
        if tag in ('script','style'): self.skip=max(0,self.skip-1)
        if tag in ('div','p','tr','li','table'): self.parts.append('\n')
        if tag in ('td','th'): self.parts.append(' ')
    def handle_data(self, data):
        if not self.skip: self.parts.append(data)

def plain(value):
    parser=TooltipParser(); parser.feed(value); parser.close()
    return '\n'.join(' '.join(line.split()) for line in ''.join(parser.parts).splitlines() if line.strip())

def clean_description(value, name, kind):
    value=unescape(value).strip()
    if kind=='spell': return ' '.join(value.split())
    value=re.sub(r'^'+re.escape(name)+r'\s*(?=Item Level|Binds|$)', '', value, flags=re.I)
    value=re.split(r'Lowest buyouts|Sell Price\s*:|WoW Forever\s*$',value,maxsplit=1,flags=re.I)[0]
    value=re.sub(r'\b('+SLOT+r')\s*('+TYPE+r')\b',r'\1 - \2',value,flags=re.I)
    value=value.replace('Bag - Bag','Bag')
    value=re.sub(r'Damage\s*Speed', 'Damage\nSpeed',value,flags=re.I)
    boundaries=r'Item Level\s+\d+|Binds (?:when|on)|Requires\b|Unique\b|Equip:|Use:|Chance on hit:|Durability\b|\d+\s*-\s*\d+\s+(?:\w+\s+)?Damage\b|\d+\s+Armor\b|\(\d+(?:\.\d+)? damage per second\)|[+-]\d+\s+|\d+\s+Slot\b|(?:'+SLOT+r')\s+-\s+'
    value=re.sub(r'[ \t]+(?='+boundaries+r')','\n',value,flags=re.I)
    return '\n'.join(' '.join(line.split()) for line in value.splitlines() if line.strip())
