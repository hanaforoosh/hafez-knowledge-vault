"""Build the Persian release log from VERSION transitions and their actual diffs."""
from pathlib import Path
import json
import subprocess
import sys


def git(*args):
    return subprocess.check_output(['git', *args]).decode().strip()


def fa(value):
    return str(value).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))


def summary(old, new):
    lines = []
    names = ['فهرست‌ها','غزلیات','اشخاص','مضامین','نمادها','واژگان','سبک‌ها']
    changes = git('diff', '--no-renames', '--name-status', '-z', old, new).rstrip('\0').split('\0')
    for status, label in [('A','تازه'), ('M','به‌روزشده'), ('D','حذف‌شده')]:
        for i in [1,2,3,4,5,6,0]:
            items = [Path(p).stem for st,p in zip(changes[::2], changes[1::2])
                     if st==status and p.startswith(f'0{i}-') and p.endswith('.md') and p.count('/')==1]
            if not items:
                continue
            if i==1:
                items = [fa(n) for n in sorted(items,key=int)]
            text = f'سبک‌های {label}' if i==6 else f'{names[i]} {label}'
            if i==0:
                lines.append('فهرست‌های مجموعه به‌روز شدند.')
            elif status=='A' or i==1:
                lines.append(f'{text} ({fa(len(items))}): '+ '، '.join(items))
            else:
                lines.append(f'{text}: {fa(len(items))} مدخل، از جمله '+ '، '.join(items[:3]))
    return lines


def build():
    manual=json.loads(Path('release-notes.json').read_text())
    history=[]
    for row in git('log','--first-parent','--format=%H %s','--','VERSION').splitlines():
        rev,message=row.split(' ',1)
        version=git('show',rev+':VERSION')
        stamp=git('show','-s','--format=%cI',rev)
        notes=manual.get(version,[])
        if message.startswith('Hafez daily archive '):
            notes=summary(rev+'^',rev)
        if not notes or not all(isinstance(s,str) and s.strip() for s in notes):
            raise ValueError('Missing release notes: '+version)
        history.append([version,notes,stamp])
    # The first three releases predate VERSION; use the original Pages commits.
    for version,rev in [('2.1.0','d4defb1'),('2.0.0','d20f9bb'),('1.0.0','b187167')]:
        history.append([version,manual[version],git('show','-s','--format=%cI',rev)])
    if not history or history[0][0]!=Path('VERSION').read_text().strip():
        raise ValueError('Missing current version')
    return history


if __name__=='__main__':
    Path(sys.argv[1],'releases.json').write_text(json.dumps(build(),ensure_ascii=False),encoding='utf8')
