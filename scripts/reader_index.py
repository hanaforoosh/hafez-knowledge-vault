"""Build public navigation and word index from the reader's six sections."""
import json
import re
import shutil
import sys
from pathlib import Path

SECTIONS = ('01-Ghazals', '02-Characters', '03-Themes', '04-Symbols', '05-Lexicon', '06-Style')


def plain(text):
    text = re.sub(r'^---\n.*?\n---\n|<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return re.sub(r'\[\[([^\]]+)\]\]', lambda m: m[1].split('|')[-1].split('/')[-1], text)


def build(out):
    catalog, words = [], []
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
    for key, data in [('catalog', catalog), ('words', words)]:
        (out / (key + '.json')).write_text(json.dumps(data, ensure_ascii=False), encoding='utf8')
    print('Reader entries:', len(catalog))


if __name__ == '__main__':
    build(Path(sys.argv[1]))
