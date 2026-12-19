from pathlib import Path
import re,json
vault=Path('/home/mahrad/Obsidian/Hafez')
for folder in ['02-Characters','03-Themes','04-Symbols','05-Lexicon','06-Style']:
    for p in (vault/folder).iterdir():
        if p.is_file() and p.suffix!='.md':
            target=p.with_name(p.name+'.md')
            if target.exists():
                txt=p.read_text(encoding='utf-8', errors='replace')
                old=target.read_text(encoding='utf-8', errors='replace')
                if '[[279]]' in txt and '[[279]]' not in old:
                    line=next((line for line in txt.splitlines() if '[[279]]' in line),'')
                    if line:
                        old=old.rstrip()+'\n'+line+'\n'
                        target.write_text(old, encoding='utf-8')
                p.unlink()
            else:
                p.rename(target)
# recompute concept indexes after filename fix
def write(p,text):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding='utf-8')
def update_index(names, folder, title):
    files=sorted((vault/folder).glob('*.md'), key=lambda p:p.stem)
    body=f'# {title}\n\n' + ''.join(f'- [[{folder}/{p.stem}|{p.stem}]]\n' for p in files)
    for n in names:
        if (vault/'00-Index'/n).exists() or '‌' in n:
            write(vault/'00-Index'/n, body)
update_index(['شخصیت‌ها.md','شخصیتها.md'],'02-Characters','شخصیت‌ها')
update_index(['مضامین.md'],'03-Themes','مضامین')
update_index(['نمادها.md'],'04-Symbols','نمادها')
update_index(['واژه‌نامه.md','واژهنامه.md'],'05-Lexicon','واژه‌نامه')
update_index(['سبک‌شناسی.md','سبکشناسی.md'],'06-Style','سبک‌شناسی')
new=(vault/'01-Ghazals/279.md').read_text(encoding='utf-8')
links=re.findall(r'\[\[([^\]\n]+)\]\]', new)
broken=[]
for link in links:
    target=link.split('|',1)[0].split('#',1)[0]
    exists=(vault/'01-Ghazals'/f'{target}.md').exists() if target.isdigit() else (vault/(target+'.md')).exists()
    if not exists:
        broken.append(target)
report={'broken':broken,'nested':'[[[[' in new or ']]]]' in new,'multiline':bool(re.search(r'\[\[[^\]]*\n[^\]]*\]\]', new)),'links':len(links)}
write(vault/'.hermes/faal_279_audit.json', json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
