"""Packs each theme of the modern view: its folder becomes a .poncho file, next to its theme.toml.

    python3 modern/build.py

The pictures of Llamelody are drawn in the .svg files. After a change, write the .png ones again, four times larger:

    inkscape modern/llamelody/band.svg --export-type=png --export-dpi=384
"""

import zipfile
from pathlib import Path


def main():
    for description in sorted(Path(__file__).resolve().parent.glob('*/theme.toml')):
        folder = description.parent
        package = folder / f'{folder.name}.poncho'
        with zipfile.ZipFile(package, 'w', zipfile.ZIP_DEFLATED) as archive:
            for file in [description, *sorted(folder.glob('*.png'))]:
                if file.name == 'screenshot.png':
                    continue
                # The same file each time.
                entry = zipfile.ZipInfo(file.name, (2027, 1, 1, 0, 0, 0))
                entry.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(entry, file.read_bytes())
        print(package.name)


if __name__ == '__main__':
    main()
