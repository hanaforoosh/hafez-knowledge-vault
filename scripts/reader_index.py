"""Build public navigation and word index from the reader's six sections."""
import json
import re
import shutil
import sys
from pathlib import Path

SECTIONS = ('01-Ghazals', '02-Characters', '03-Themes', '04-Symbols', '05-Lexicon', '06-Style')


from collections import defaultdict
from urllib.parse import unquote
import posixpath


def graph(catalog):
    paths = {name: i for i, (name, _) in enumerate(catalog)}
    stems = defaultdict(list)
    for name, i in paths.items():
        stems[Path(name).stem].append(i)
    pairs = set()
    for name, i in paths.items():
        text = Path(name).read_text(encoding='utf8')
        text = re.sub(r'^---\n.*?\n---\n|<!--.*?-->|```.*?```|`[^`\n]*`', '', text, flags=re.S)
        for wiki, md in re.findall(r'\[\[([^\]|\n]+)(?:\|[^\]\n]*)?\]\]|\[[^\]\n]*\]\(([^)\n]+)\)', text):
            target = unquote((wiki or md).strip('<>').split('#')[0])
            if not target or ':' in target:
                continue
            if not target.endswith('.md'):
                if not wiki:
                    continue
                target += '.md'
            target = re.sub('^01-ghazals/', '01-Ghazals/', target, flags=re.I)
            key = posixpath.normpath(posixpath.join(posixpath.dirname(name), target))
            j = paths.get(key, paths.get(target))
            if j is None and '/' not in target and (wiki or target[:-3].isdigit()):
                matches = stems.get(target[:-3], [])
                if len(matches) == 1:
                    j = matches[0]
            if j is not None and j != i:
                pairs.add((min(i,j),max(i,j)))
    print('Graph links:', len(pairs))
    return {'nodes':catalog, 'edges':sorted(pairs)}

def plain(text):
    text = re.sub(r'^---\n.*?\n---\n|<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return re.sub(r'\[\[([^\]]+)\]\]', lambda m: m[1].split('|')[-1].split('/')[-1], text)


def build(out):
    catalog, words = [], []
    out.mkdir(exist_ok=True, parents=True)
    version = Path('VERSION').read_text().strip()
    if not re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}', version):
        raise ValueError(version)
    (out / 'version.json').write_text(json.dumps(version))
    for section in SECTIONS:
        root = Path(section)
        if root.is_symlink() or not root.is_dir():
            raise ValueError(section)
        dest = out / section
        dest.mkdir(parents=True, exist_ok=True)
        for path in sorted(root.glob('*.md')):
            if path.is_symlink() or not path.is_file() or path.name.startswith('.'):
                continue
            poem = section == SECTIONS[0]
            if poem and not re.fullmatch('[0-9]+', path.stem):
                continue
            text = plain(path.read_text(encoding='utf8'))
            title = path.stem
            if poem:
                title = text.split('## متن غزل', 1)[1].strip().splitlines()[0]
            if out.resolve() != Path.cwd():
                shutil.copyfile(path, dest / path.name)
            catalog.append([path.as_posix(), title])
            words.append(' '.join(sorted(set(re.findall(r'[\w\u064b-\u065f\u200c]+', text)))))
    for key, data in [('catalog', catalog), ('words', words), ('graph', graph(catalog))]:
        (out / (key + '.json')).write_text(json.dumps(data, ensure_ascii=False), encoding='utf8')
    print('Reader entries:', len(catalog))


if __name__ == '__main__':
    build(Path(sys.argv[1]))
