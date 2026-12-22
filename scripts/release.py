"""Bump a stable SemVer core for the reader: python3 scripts/release.py patch|minor|major."""
from pathlib import Path
import re
import sys


def bump(version, level):
    if not re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}', version):
        raise ValueError(version)
    fields = list(map(int,version.split('.')))
    i = ['major','minor','patch'].index(level)
    fields[i] += 1
    fields[i+1:] = [0]*(2-i)
    return '.'.join(map(str,fields))


if __name__ == '__main__':
    path = Path('VERSION')
    version = bump(path.read_text().strip(),sys.argv[1])
    path.write_text(version+'\n')
    print(version)
