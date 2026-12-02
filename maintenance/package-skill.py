#!/usr/bin/env python3
"""Package the latest public skill and user guides, excluding repository history."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
PARTS = ('SKILL.md', 'agents', 'assets', 'references', 'scripts',
         'README.md', 'INSTALL.md', 'PREREQUISITES.md')


def package(output):
    output = Path(output).resolve()
    if output.exists():
        raise ValueError('Choose a new ZIP path; existing files are not overwritten.')
    files = []
    for name in PARTS:
        source = ROOT / name
        if not source.exists():
            raise ValueError('Missing public content: ' + name)
        for path in ([source] if source.is_file() else source.rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
                files.append(path)
    with ZipFile(output, 'x', compression=ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, 'zoomcharts-powerbi/' + path.relative_to(ROOT).as_posix())
    return len(files)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(f'Packaged {package(args.output)} public files: {args.output.resolve()}')
    except (OSError, ValueError) as error:
        parser.error(str(error))
