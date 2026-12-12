#!/usr/bin/env python3
"""Produce local NOVIRA review files from pinned package data and a saved VNLF index."""
import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path
import runpy
from datetime import date

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / 'custom/app-center'
SOURCE = ROOT / 'packages/caramos-app-center/usr/share/caramos-app-center/catalog.json'
OUT = ROOT / 'artifacts/qa/catalog-review'
FIELDS = ['Lựa chọn', 'Ứng dụng', 'NOVIRA', 'Nhóm gợi ý', 'ID nhóm', 'ID ứng dụng',
          'Danh mục gói', 'Kênh trong gói', 'Tìm kiếm VNLF', 'Slug VNLF',
          'Tên trên VNLF', 'Flatpak trên VNLF', 'Cách đối chiếu', 'Mô tả', 'Ghi chú giấy phép gốc']


def policy_value(name):
    tree = ast.parse((UI / 'src/customos_policy.py').read_text(encoding='utf8'))
    value, = [n.value for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == name]
    return ast.literal_eval(value.args[0] if isinstance(value, ast.Call) else value)


def review(index):
    build = runpy.run_path(str(UI / 'build.py'))
    data = json.loads(SOURCE.read_text(encoding='utf8'))
    payload = build['catalog_payload'](SOURCE)
    if hashlib.sha256(payload.encode()).hexdigest() != policy_value('PACKAGED_SHA256'):
        raise ValueError('Review the packaged catalog pin')
    updated = json.loads(payload)
    hidden = set(policy_value('HIDDEN_BROWSE'))
    apps = {a['id']: a for a in updated['apps']}
    cats = {c['id']: c['title']['vi'] for c in updated['categories']}
    original = {a['id'] for a in data['apps']}
    visible = {key for step in updated['steps'] for key in step['apps']}
    if visible != apps.keys() - hidden or any(step['default'] for step in updated['steps']):
        raise ValueError('Recheck visibility or preselection rules')
    rows, by_id, flatpaks = [], {}, {}
    methods = dict(flatpak='Flatpak', apt='APT', recipe='Quy trình riêng',
                   web='Ứng dụng web', preinstalled='Có sẵn theo gói gốc')
    for source in (data, updated):
        for group in source['steps']:
            for key in group['apps']:
                if key in by_id:
                    continue
                a = apps[key]
                flat = a['install'].get('flatpak') or a.get('flathub')
                if flat:
                    flatpaks[flat] = key
                status = 'Ẩn' if key in hidden else 'Hiện' if key in original else 'Bổ sung'
                row = ['', a['name'], status, group['title']['vi'], group['id'], key,
                       cats[a['category']], methods[next(iter(a['install']))], '', '', '', '', '',
                       a['summary']['vi'], a.get('licence', {}).get('note', {}).get('vi', '')]
                rows.append(row)
                by_id[key] = row
    if by_id.keys() != apps.keys() or len(original) != 51:
        raise ValueError('Unexpected packaged inventory')
    if index.get('version') != 1 or not index['apps']:
        raise ValueError('Unexpected site index')
    categories = {c['slug']: c['name_vi'] for c in index['categories']}
    for item in index['apps']:
        slug = item['slug']
        flat = item.get('flatpak_id', '')
        # Mirror app_for_site for Flatpak/slug and separately mark explicit site links.
        key = flatpaks.get(flat) if flat else slug
        why = 'Flatpak / bí danh' if flat else 'Slug'
        if key not in original and item.get('app_center_id') in original:
            key, why = item['app_center_id'], 'app_center_id trên VNLF'
        if key in original:
            row = by_id[key]
            if row[9]:
                raise ValueError('More than one site record per packaged ID')
        else:
            row = ['', item['name'], 'Ngoài gói', '', '', '', '', '', '', '', '', '', '',
                   item.get('short_desc') or item.get('short_desc_en') or '', '']
            rows.append(row)
            why = ''
        row[8:13] = [categories[item['category_slug']], slug, item['name'], flat, why]
    slugs = [r[9] for r in rows if r[9]]
    if len(set(slugs)) != len(index['apps']) or len(slugs) != len(index['apps']):
        raise ValueError('Site entries missing or duplicated')
    return rows


def safe(value):
    return "'" + value if value.lstrip().startswith(('=', '+', '-', '@')) else value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', type=Path, default=OUT / 'index.json')
    parser.add_argument('--date', type=date.fromisoformat, required=True)
    args = parser.parse_args()
    if args.index.stat().st_size > 16 * 1024 * 1024:
        raise ValueError('Index exceeds upstream limit')
    raw = args.index.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    rows = review(json.loads(raw))
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / 'novira-apps.csv').open('w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f).writerows([FIELDS] + [[safe(c) for c in row] for row in rows])
    data = json.dumps([FIELDS, rows], ensure_ascii=False).replace('<', r'\u003c')
    page = PAGE.replace('@@DATE@@', args.date.strftime('%d/%m/%Y')).replace('@@SHA@@', sha)
    (OUT / 'novira-apps.html').write_text(page.replace('@@DATA@@', data), encoding='utf8')
    print('index', sha, 'rows', len(rows), 'site', sum(bool(r[9]) for r in rows),
          'linked', sum(bool(r[5] and r[9]) for r in rows))


PAGE = r"""<!DOCTYPE html>
<html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'">
<title>NOVIRA · Chọn ứng dụng</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#132946;font:15px/1.5 system-ui;background:#f3f7fa}
header{background:#041938;color:white;border-bottom:3px solid #12c4da}
main,header div{max-width:1240px;margin:auto;padding:22px 4%}header b{color:#fbc65b;letter-spacing:.18em}
h1{margin:.3em 0;font-size:clamp(24px,4vw,34px)}p{margin:.4em 0}header p{color:#d1e6f7}
nav,.tools,footer{display:flex;gap:9px;flex-wrap:wrap;align-items:center;margin:14px 0}
button,input,select{color:inherit;background:white;border:1px solid #adc1d0;border-radius:8px;padding:10px;font:inherit}
button,select{cursor:pointer}button:hover{border-color:#00869b}button[aria-pressed=true],#save{background:#075e70;color:white}
button:disabled{opacity:.5}input{flex:1;min-width:190px}.tools select{max-width:100%}
article{display:grid;grid-template-columns:1fr 145px;gap:12px;padding:16px 18px;background:white;border-bottom:1px solid #dae5ec}
article select{align-self:center}article b{font-size:17px}article span{margin-left:10px;color:#075e70;font-size:13px}
small{display:block;color:#50647d;overflow-wrap:anywhere}article p{color:#3c506b;font-size:14px}
article[data-choice="Hiện"]{border-left:4px solid #138057}article[data-choice="Ẩn"]{border-left:4px solid #bb4a26}
summary{cursor:pointer;color:#365d70;font-size:13px}#save{margin-left:auto}#stats{font-weight:600}
@media(max-width:630px){article{grid-template-columns:1fr}#save{margin:0}nav button{flex:auto}input{width:100%}}
</style>
<header><div><b>NOVIRA</b>　APP CENTER　/　@@DATE@@
<h1>Chọn ứng dụng hiển thị trong kho</h1>
<p>Duyệt gói gốc CaramOS v1.2.0, danh sách tìm kiếm của Vietnam Linux Family và hai mục NOVIRA bổ sung.</p>
<p>Chọn Hiện hoặc Ẩn để đề xuất. Không cài hay gỡ ứng dụng. Các mục ngoài gói cần được kiểm tra trước khi tích hợp.</p>
</div></header>
<main>
<nav id="tabs"></nav>
<div class="tools"><input id="query" aria-label="Tìm ứng dụng" placeholder="Tìm theo tên, mô tả hoặc mã…">
<select id="group" aria-label="Nhóm"></select>
<select id="choice" aria-label="Lựa chọn"><option value="all">Mọi lựa chọn</option><option>Hiện</option><option>Ẩn</option><option value="">Chưa chọn</option></select>
</div>
<div class="tools"><span id="stats" aria-live="polite"></span><button id="save">Xuất toàn bộ CSV</button></div>
<p id="hint"></p><p><small>Chọn theo từng dòng. Các dòng trùng mã được ghép giữa hai nguồn. Xuất CSV trước khi đóng để giữ kết quả.</small></p>
<section id="list"></section>
<footer><button id="prev">← Trước</button><span id="page"></span><button id="next">Sau →</button></footer>
<small>Dữ liệu từ CaramOS App Center và chỉ mục VNLF. Ghi chú giấy phép do nguồn cung cấp, chưa thẩm định độc lập. SHA-256 chỉ mục @@SHA@@</small>
</main>
<script>
const [fields,rows]=@@DATA@@;
const el=id=>document.getElementById(id),add=(p,t,s)=>{const n=document.createElement(t);n.textContent=s;p.append(n);return n};
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d');
const key='novira-@@SHA@@', choices=['','Hiện','Ẩn'];
const uid=r=>r[5]?'app/'+r[5]:'site/'+r[9];
try{const old=JSON.parse(localStorage.getItem(key)||'{}');for(const r of rows)if(choices.includes(old[uid(r)]))r[0]=old[uid(r)]}catch{}
const tabs=[['Gói gốc',r=>r[5]&&r[2]!=='Bổ sung',3],['Tìm kiếm VNLF',r=>r[9],8],['NOVIRA thêm',r=>r[2]==='Bổ sung',3],['Tất cả',()=>true,6]];
let mode=0,page=0,limit=30,filtered=[];
const group=r=>r[tabs[mode][2]]||r[8], query=el('query'),pick=el('group'),choice=el('choice');
function stats(){
 const counts=choices.map(c=>rows.filter(r=>r[0]===c).length);
 el('stats').textContent=filtered.length+' kết quả　·　Toàn bảng　'+counts[1]+' hiện　'+counts[2]+' ẩn　'+counts[0]+' chưa chọn';
}
function select(i){
 mode=i;query.value='';choice.value='all';pick.replaceChildren(new Option('Mọi nhóm',''));
 const subset=rows.filter(tabs[i][1]);
 for(const g of new Set(subset.map(group)))pick.add(new Option(g,g));
 [...el('tabs').children].forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
 el('hint').textContent=['Nhóm gợi ý trong gói gốc. Nhãn NOVIRA cho biết lựa chọn trong mã nguồn khi tạo phiếu.',
 'Bản chụp tìm kiếm trực tuyến. Các ứng dụng ngoài gói chưa có trong NOVIRA.',
 'Hai ứng dụng tùy chọn, không cài sẵn.','Gộp theo mã Flatpak, bí danh, slug hoặc app_center_id do nguồn khai báo. Tên giống nhau vẫn có thể là hai gói khác nhau.'][i];
 reset();
}
function reset(){page=0;render()}
function render(){
 const q=norm(query.value.trim());
 filtered=rows.filter(r=>tabs[mode][1](r)&&(!pick.value||pick.value===group(r))&&(choice.value==='all'||choice.value===r[0])&&norm(r.slice(1).join(' ')).includes(q));
 const pages=Math.max(1,Math.ceil(filtered.length/limit));page=Math.min(page,pages-1);
 el('prev').disabled=!page;el('next').disabled=page+1>=pages;el('page').textContent='Trang '+(page+1)+' / '+pages;
 const list=el('list');list.replaceChildren();
 if(!filtered.length)add(list,'p','Không có kết quả phù hợp.');
 for(const r of filtered.slice(page*limit,(page+1)*limit)){
  const a=add(list,'article',''),box=add(a,'div','');a.dataset.choice=r[0];
  const title=mode===1?r[10]:r[1];add(box,'b',title);add(box,'span','NOVIRA · '+r[2]);
  add(box,'small',[group(r),r[7],r[5],r[9]&&'VNLF / '+r[9]].filter(Boolean).join('　·　'));
  add(box,'p',r[13]);
  const detail=add(box,'details','');add(detail,'summary','Thông tin nguồn');
  for(const i of [3,4,5,6,8,10,11,12,14])if(r[i])add(detail,'small',fields[i]+' — '+r[i]);
  const s=add(a,'select','');s.setAttribute('aria-label','Lựa chọn cho '+title);
  choices.forEach(c=>s.add(new Option(c||'Chưa chọn',c)));s.value=r[0];
  s.onchange=()=>{r[0]=s.value;a.dataset.choice=r[0];try{localStorage.setItem(key,JSON.stringify(Object.fromEntries(rows.map(x=>[uid(x),x[0]]))))}catch{}
   if(choice.value==='all')stats();else render()};
 }stats();
}
tabs.forEach(([name,match],i)=>add(el('tabs'),'button',name+' · '+rows.filter(match).length).onclick=()=>select(i));
query.oninput=pick.onchange=choice.onchange=reset;
for(const [id,step] of [['prev',-1],['next',1]])el(id).onclick=()=>{page+=step;render();el('tabs').scrollIntoView()};
el('save').onclick=()=>{
 const quote=s=>'"'+(/^[\s]*[=+@-]/.test(s)?"'":'')+s.replaceAll('"','""')+'"';
 const csv=[fields,...rows].map(r=>r.map(quote).join(',')).join('\r\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}));
 a.download='NOVIRA-lua-chon.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
};select(0);
</script></html>"""


if __name__ == '__main__':
    main()
