# Data contract

The shape of the files in `site/data/`. A change of shape changes this page, the writer, the reader and the test in the same commit.

## photos.json

Photos of athletes. Written by `tools/photos/build.py` from `database/sources/photos.csv`.
Read by `site/assets/js/photos.js` (select screen, golden cards, legends) and `site/assets/js/eras/people.js` (eras story).

An object with one entry per athlete. The key is the World Gymnastics id (`wg_id`), as text.

| Key | What it is | When |
| --- | --- | --- |
| `portrait` | photo of the athlete on the ground: a picture and its `credit` | if there is one |
| `flight` | photo in the air: a picture with `turn` and `size`, and its `credit` | if there is one |
| `sequence` | one jump in real photos: `frames`, a list of pictures with `turn` and `size` in the order of the jump, and one `credit` | if there is one |
| `thumb` | small picture without dots, for lists | always |

- picture: `src` (address in the site), `width`, `height` in pixels.
- `turn`: how far the body is turned in the photo, in degrees. 0 is standing up, 180 is head down, negative turns to the left.
- `size`: height of the picture as a share of the height of the same athlete standing up.
- `credit`: `author`, `licence`, `licence_url` (empty for public domain) and `source`, the page of the original photo
  (empty for a photo sent by the athlete).

Only photos with a free licence (Creative Commons BY or BY-SA, or public domain) or sent by the athlete enter the list.
The edited versions of BY-SA photos keep that licence, and the credit is shown next to the photo.
