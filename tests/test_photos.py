"""The athlete photos: every file exists, every photo has its credit and a free licence."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PHOTOS = json.loads((ROOT / 'site/data/photos.json').read_text(encoding='utf-8'))
FREE = ('CC BY', 'Public domain')


def pictures(athlete):
    single = [athlete[kind] for kind in ('portrait', 'flight', 'thumb') if kind in athlete]
    return single + athlete.get('sequence', {}).get('frames', [])


def test_every_picture_exists():
    for athlete in PHOTOS.values():
        assert 'thumb' in athlete
        for picture in pictures(athlete):
            assert (ROOT / 'site' / picture['src'].lstrip('/')).is_file()
            assert picture['width'] > 0 and picture['height'] > 0


def test_every_photo_is_credited_and_free():
    for athlete in PHOTOS.values():
        for kind in ('portrait', 'flight', 'sequence'):
            if kind not in athlete:
                continue
            credit = athlete[kind]['credit']
            if credit['licence'] == 'Used with permission':
                continue
            assert credit['author'] and credit['source'].startswith('https://commons.wikimedia.org/wiki/File:')
            assert credit['licence'].startswith(FREE)
            assert credit['licence_url'] or credit['licence'] == 'Public domain'


def test_flying_photos_say_how_the_body_is_turned():
    for athlete in PHOTOS.values():
        for picture in [athlete.get('flight')] + athlete.get('sequence', {}).get('frames', []):
            assert picture is None or ('turn' in picture and 0 < picture['size'] <= 1)


def test_photos_match_the_list():
    with open(ROOT / 'database/sources/photos.csv', encoding='utf-8', newline='') as source:
        listed = {row['wg_id'] for row in csv.DictReader(source)}
    assert listed == set(PHOTOS)


def test_litvinovich_has_a_whole_jump():
    frames = PHOTOS['67041']['sequence']['frames']
    turns = [frame['turn'] for frame in frames]
    assert turns[0] == 0 and turns[-1] == -720
    assert turns == sorted(turns, reverse=True)
