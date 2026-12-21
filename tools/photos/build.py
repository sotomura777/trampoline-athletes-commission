#!/usr/bin/env python3
"""Build the athlete photos of the site from database/sources/photos.csv.

    python3 tools/photos/build.py ORIGINALS_FOLDER MODEL_FILE

ORIGINALS_FOLDER holds the files named in the list, downloaded from Wikimedia Commons (about 960 pixels wide).
Writes site/assets/img/athletes/*.webp and site/data/photos.json (shape: docs/data-contract.md).
Every photo in the list has a free licence, whose terms the edited version keeps, or was sent by the athlete.
"""
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

from PIL import Image

from cutout import Cutter
from screen_print import duotone, screen_print

ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / 'database/sources/photos.csv'
IMAGES = ROOT / 'site/assets/img/athletes'
OUTPUT = ROOT / 'site/data/photos.json'
HEIGHT = {'portrait': 1000, 'flight': 1000, 'sequence': 640}
DOTS = {'portrait': 8.0, 'flight': 8.0, 'sequence': 5.5}
THUMB = 240
OWN = 'Used with permission'


def numbers(text):
    return [float(value) for value in text.split()]


def polygon(text):
    values = numbers(text)
    return [list(zip(values[::2], values[1::2]))] if values else []


def safe_name(title):
    """Name of a downloaded file on disk."""
    return re.sub(r'[^\w.-]', '_', title)


def credit(row):
    """Who to thank. A photo sent by the athlete has no public page."""
    if row['licence'] == OWN:
        return {'author': row['author'], 'licence': row['licence'], 'licence_url': '', 'source': ''}
    return {
        'author': row['author'],
        'licence': row['licence'],
        'licence_url': row['licence_url'],
        'source': 'https://commons.wikimedia.org/wiki/File:' + quote(row['file'].replace(' ', '_')),
    }


def write(picture, name):
    picture.save(IMAGES / name, quality=80, method=6)
    return {'src': '/assets/img/athletes/' + name, 'width': picture.width, 'height': picture.height}


def picture_entry(row, person, name):
    size = float(row['size'] or 1)
    height = round(HEIGHT[row['kind']] * size)
    entry = write(screen_print(person, height, DOTS[row['kind']]), name + '.webp')
    if row['turn']:
        entry.update(turn=float(row['turn']), size=size)
    return entry


def cut_person(cutter, originals, row):
    """The cut-out of one line of the list, kept next to the originals so that a second run is quick."""
    kept = Path(originals) / 'cut' / f"{safe_name(row['file'])}.png"
    if not kept.exists():
        kept.parent.mkdir(exist_ok=True)
        crop = numbers(row['crop']) or None
        cutter.cut(Path(originals) / safe_name(row['file']), crop, polygon(row['erase'])).save(kept, compress_level=1)
    return Image.open(kept)


def sequence_frame(row, person, frames, used):
    """One frame of a jump. A photo used twice in the same jump is stored once."""
    if row['file'] in used:
        return {**used[row['file']], 'turn': float(row['turn'])}
    used[row['file']] = picture_entry(row, person, f"{row['wg_id']}-sequence-{len(frames) + 1:02d}")
    return used[row['file']]


def main(originals, model):
    cutter = Cutter(model)
    used = {}
    IMAGES.mkdir(parents=True, exist_ok=True)
    athletes = {}
    with open(LIST, encoding='utf-8', newline='') as source:
        rows = list(csv.DictReader(source))
    for row in rows:
        person = cut_person(cutter, originals, row)
        athlete = athletes.setdefault(row['wg_id'], {})
        kind = row['kind']
        if kind == 'sequence':
            frames = athlete.setdefault('sequence', {'frames': [], 'credit': credit(row)})['frames']
            frames.append(sequence_frame(row, person, frames, used))
            continue
        athlete[kind] = {**picture_entry(row, person, f"{row['wg_id']}-{kind}"), 'credit': credit(row)}
        if kind == 'portrait' or 'thumb' not in athlete:
            athlete['thumb'] = write(duotone(person, THUMB), f"{row['wg_id']}-thumb.webp")
        print(row['wg_id'], kind, flush=True)
    OUTPUT.write_text(json.dumps(athletes, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(*sys.argv[1:])
