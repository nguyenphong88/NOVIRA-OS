#!/usr/bin/python3
"""Render offline branding data; never alter a running system or upstream files."""
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent
PACKAGE_PATH = Path('usr/share/customos/branding')
COLORS = ('primary', 'accent', 'ink', 'paper')


def read_brand(path):
    brand = json.loads(Path(path).read_text(encoding='utf-8'))
    if set(brand) != {'schema_version', 'product_name', 'display_version', 'tagline', 'copyright_owner', 'palette'} or brand['schema_version'] != 1:
        raise ValueError('Unsupported branding schema or fields')
    for key in ('product_name', 'display_version', 'tagline', 'copyright_owner'):
        value = brand[key]
        if not isinstance(value, str) or not value.strip() or len(value) > 120 or any(ord(c) < 32 for c in value):
            raise ValueError('Invalid branding text: ' + key)
    if set(brand['palette']) != set(COLORS) or any(not re.fullmatch(r'#[0-9a-fA-F]{6}', brand['palette'][key]) for key in COLORS):
        raise ValueError('Palette requires four #RRGGBB colors')
    if '{' in brand['copyright_owner'].replace('{product_name}', '') or '}' in brand['copyright_owner'].replace('{product_name}', ''):
        raise ValueError('Only the product_name copyright placeholder is supported')
    return brand


def logo(brand):
    p = brand['palette']
    title = html.escape(brand['product_name'])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" role="img" aria-labelledby="title">
<title id="title">{title}</title>
<path fill="{p['primary']}" d="M64 4 116 34v60l-52 30L12 94V34Z"/>
<path fill="{p['accent']}" d="m64 4 52 30-52 30L12 34Z"/>
<path fill="white" d="M37 49h17v30h37v16H37Zm26-15h17v29H63Z"/>
</svg>'''


def wallpaper(brand):
    p = brand['palette']
    title = html.escape(brand['product_name'] + ' — ' + brand['tagline'])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080" role="img" aria-labelledby="title">
<title id="title">{title}</title><defs><linearGradient id="sky" x2="1" y2="1"><stop stop-color="{p['paper']}"/><stop offset="1" stop-color="#d9eafb"/></linearGradient><linearGradient id="ridge"><stop stop-color="{p['primary']}"/><stop offset="1" stop-color="{p['accent']}"/></linearGradient></defs>
<path fill="url(#sky)" d="M0 0h1920v1080H0Z"/><circle cx="1460" cy="280" r="180" fill="white" opacity=".5"/>
<path d="M0 800C400 530 700 950 1080 710s600-180 840-70v440H0Z" fill="url(#ridge)" opacity=".32"/>
<path d="M0 940c420-190 630 130 1080-70s600-120 840-30v240H0Z" fill="{p['primary']}" opacity=".5"/>
</svg>'''


SLIDES = (
    ('Chào mừng', '{name} trên máy của bạn', 'Giao diện quen thuộc với menu ứng dụng, thanh tác vụ và trình quản lý tệp. Bạn có thể chọn ứng dụng phù hợp với công việc của mình.'),
    ('Tiếng Việt', 'Unicode và cách gõ bạn quen dùng', 'Fcitx5 và Lotus cung cấp cách gõ Telex, VNI. Bạn có thể đổi cách gõ trong phần thiết lập bộ gõ. Khả năng nhập liệu cần được kiểm tra với từng ứng dụng.'),
    ('Ứng dụng', 'Quản lý ứng dụng qua App Center', 'Ưu tiên ứng dụng Linux từ nguồn chính thức. ArtCraft Launcher quản lý các Craft Apps khi được cài đặt; hãy kiểm tra tài liệu mẫu trước khi dùng cho công việc quan trọng.'),
    ('Tệp và tài liệu', 'Giữ bản gốc của bạn', 'Dùng trình quản lý tệp để mở thư mục và thiết bị lưu trữ. Khi thử định dạng tài liệu mới, làm việc trên bản sao và kiểm tra kết quả trước khi thay thế bản gốc.'),
    ('Cập nhật và khôi phục', 'Cập nhật có kiểm tra', 'Giữ các bản cập nhật bảo mật. Trước thay đổi hệ thống có rủi ro, kiểm tra điểm khôi phục và dung lượng trống. Snapshot cùng ổ đĩa không thay thế bản sao lưu trên thiết bị khác.'),
    ('Bước tiếp theo', 'Bắt đầu từ những việc quen thuộc', 'Sau khi cài đặt hoàn tất, kiểm tra mạng, âm thanh, bộ gõ và các ứng dụng bạn cần. Tài khoản cloud riêng không bắt buộc cho các tác vụ cơ bản trên máy.'),
)

SCRIPT = '''(function(){var slides=document.querySelectorAll('[data-slide]'),n=0;function show(i){n=(i+slides.length)%slides.length;for(var j=0;j<slides.length;j++){slides[j].hidden=j!==n;}document.getElementById('position').textContent=(n+1)+' / '+slides.length;}document.addEventListener('keydown',function(e){if(e.key==='ArrowRight'){show(n+1);}else if(e.key==='ArrowLeft'){show(n-1);}});show(0);window.setInterval(function(){show(n+1);},12000);}());'''


def slideshow(brand):
    p = brand['palette']
    name = html.escape(brand['product_name'])
    version = html.escape(brand['display_version'])
    tagline = html.escape(brand['tagline'])
    css = f'''*{{box-sizing:border-box}}html,body{{margin:0;width:100%;height:100%;overflow:hidden}}body{{font-family:"Noto Sans","DejaVu Sans",sans-serif;background:{p['paper']};color:{p['ink']};padding:28px 32px;display:flex;flex-direction:column}}header{{display:flex;gap:16px;align-items:center;border-bottom:1px solid #c7dbea;padding-bottom:18px}}header svg{{width:56px;height:56px;flex:none}}.brand{{font-size:23px;font-weight:700}}.version{{font-size:13px;margin-top:4px}}main{{flex:1;display:flex;align-items:center;min-height:0}}article{{width:100%}}article[hidden]{{display:none}}.eyebrow{{font-size:13px;font-weight:bold;color:{p['primary']};letter-spacing:.04em}}h1{{font-size:28px;line-height:1.3;margin:12px 0 18px;max-width:680px}}p{{font-size:17px;line-height:1.65;max-width:680px;margin:0}}footer{{font-size:11px;display:flex;justify-content:space-between;gap:16px;border-top:1px solid #c7dbea;padding-top:12px}}@media(max-width:600px){{body{{padding:20px}}h1{{font-size:24px}}p{{font-size:15px}}header svg{{width:44px;height:44px}}}}'''
    def digest(text):
        return base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()
    policy = "default-src 'none'; style-src 'sha256-" + digest(css) + "'; script-src 'sha256-" + digest(SCRIPT) + "'; base-uri 'none'; form-action 'none'"
    cards = []
    for number, (topic, title, body) in enumerate(SLIDES):
        cards.append(f'<article data-slide{ " hidden" if number else ""}><div class="eyebrow">{html.escape(topic)}</div><h1>{html.escape(title).replace("{name}", name)}</h1><p>{html.escape(body)}</p></article>')
    return f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{html.escape(policy, quote=True)}"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{name} — Cài đặt</title><style>{css}</style></head><body><header>{logo(brand)}<div><div class="brand">{name}</div><div class="version">{version} · {tagline}</div></div></header><main>{''.join(cards)}</main><footer><span>Dựa trên phần mềm nguồn mở · Xem thông tin giấy phép trong hệ thống</span><span id="position">1 / 6</span></footer><script>{SCRIPT}</script></body></html>'''


def render(brand, output):
    destination = Path(output) / PACKAGE_PATH
    (destination / 'slideshow/slides').mkdir(parents=True, exist_ok=True)
    owner = brand['copyright_owner'].replace('{product_name}', brand['product_name'])
    notice = f'''{brand['product_name']} {brand['display_version']}
Copyright {owner}.

This branding package contains original vector artwork and installer text, licensed GPL-3.0-or-later.
The distribution is derived from CaramOS (Vietnam Linux Family), Linux Mint and Ubuntu; Cinnamon, Nemo and Muffin retain their upstream copyrights and licenses.
No Microsoft artwork, logo or font is included by this package. No ArtCraft logo is included. ArtCraft and individual applications retain their own licenses and trademarks.
Preserve each installed package's notices under /usr/share/doc. This notice is attribution, not a complete distribution license inventory or compatibility certification.
'''
    for name, content in {'logo.svg': logo(brand), 'wallpaper.svg': wallpaper(brand), 'NOTICE.txt': notice, 'slideshow/slides/index.html': slideshow(brand)}.items():
        (destination / name).write_text(content + '\n', encoding='utf-8')
    (destination / 'brand.json').write_text(json.dumps(brand, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return destination


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--brand', type=Path, default=BASE / 'brand.json')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(render(read_brand(args.brand), args.output))
