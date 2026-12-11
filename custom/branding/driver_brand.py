"""Unprivileged Driver Check presentation adapter; upstream help attribution stays explicit."""
import json
from pathlib import Path
from caramos_ota.i18n import _ as upstream_translate

def product_name():
    try:
        data=json.loads(Path('/usr/share/customos/branding/brand.json').read_text(encoding='utf-8'))
        value=data.get('product_name')
        if data.get('schema_version') in (1,2) and isinstance(value,str) and 0<len(value)<=120 and all(ord(c)>=32 for c in value):
            return value
    except (OSError,ValueError,TypeError):
        pass
    return 'CustomOS'

def visible(text):
    # Help pages describe their actual upstream provider; never relabel that team.
    if 'VNLF' in text or 'Vietnam Linux Family' in text:
        return text
    return text.replace('CaramOS',product_name())

def _(message):
    return visible(upstream_translate(message))
