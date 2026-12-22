"""Downloads the official profile of the athletes who do not have one here yet, and adds them to two files of this folder.

    python3 database/data/collect_wg_profiles.py <folder for the pages>

The profiles of 19 December 2026 were only of the European federations and of the retired athletes. The others go to
worldgymnastics_tra_athletes_profiles_outside_europe.csv and worldgymnastics_tra_results_outside_europe.csv, with the same columns.
Pages already in the folder are not downloaded again. Only sport data is kept.
"""
import csv
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADDRESS = 'https://www.gymnastics.sport/site/athletes/bio_detail.php?id='
AT_ONCE, TRIES, PAUSE_SECONDS = 5, 4, 3


def known_profiles():
    with (HERE / 'worldgymnastics_tra_athletes_profiles.csv').open(encoding='utf-8', newline='') as file:
        return {row['wg_id'] for row in csv.DictReader(file)}


def missing_athletes():
    known = known_profiles()
    with (HERE / 'worldgymnastics_tra_athletes_index.csv').open(encoding='utf-8', newline='') as file:
        return [row['wg_id'] for row in csv.DictReader(file) if row['wg_id'] not in known]


def download(wg_id, folder):
    """True when the page is in the folder."""
    page = folder / f'{wg_id}.html'
    for attempt in range(TRIES):
        if page.exists():
            return True
        answer = subprocess.run(['curl', '-sf', '--compressed', '--max-time', '60', ADDRESS + wg_id], capture_output=True, check=False)
        text = answer.stdout.decode('utf-8', 'replace')
        if answer.returncode == 0 and 'id="tab2"' in text:
            page.write_text(re.sub(r'<(script|style|svg).*?</\1>', '', text, flags=re.S), encoding='utf-8')
        else:
            time.sleep(PAUSE_SECONDS * (attempt + 1))
    return page.exists()


def main():
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    athletes = missing_athletes()
    with ThreadPoolExecutor(AT_ONCE) as pool:
        failed = [wg_id for wg_id, done in zip(athletes, pool.map(lambda wg_id: download(wg_id, folder), athletes)) if not done]
    print(len(athletes), 'athletes, not downloaded:', failed)
    subprocess.run([sys.executable, str(HERE / 'parse_wg_profiles.py'), str(folder), '_outside_europe'], check=True)


if __name__ == '__main__':
    main()
