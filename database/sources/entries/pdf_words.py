"""Words of a PDF with their position on the page, read by pdftotext (poppler)."""
import html
import re
import subprocess
from collections import namedtuple

Word = namedtuple('Word', 'text x y')

WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
SAME_ROW = 4   # points: words this close in height are in the same row of the table


def pages_of(pdf_path):
    """One list of words per page. x and y are the centre of the word, in points from the top left."""
    command = ['pdftotext', '-bbox', str(pdf_path), '-']
    text = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    return [words_of(page) for page in text.split('<page ')[1:]]


def words_of(page):
    words = []
    for left, top, right, bottom, text in WORD.findall(page):
        words.append(Word(html.unescape(text), (float(left) + float(right)) / 2, (float(top) + float(bottom)) / 2))
    return words


def row_at(words, y):
    """The words at this height, from left to right."""
    return sorted((word for word in words if abs(word.y - y) < SAME_ROW), key=lambda word: word.x)


def day_of(pdf_path):
    """The day the file was made, as 20261012. Empty when the file does not say."""
    text = subprocess.run(['pdfinfo', '-isodates', str(pdf_path)], capture_output=True, text=True, check=True).stdout
    found = re.search(r'CreationDate:\s*(\d{4})-(\d\d)-(\d\d)', text)
    return ''.join(found.groups()) if found else ''


def text_of(pdf_path):
    """The text of the whole file, keeping the columns apart."""
    command = ['pdftotext', '-layout', str(pdf_path), '-']
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout
