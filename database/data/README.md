# Data collected on 19-20 Dec 2026

| File | What it is | Source |
|---|---|---|
| worldgymnastics_tra_athletes_index.csv | 9,420 trampoline-discipline athletes (TRA, DMT, TUM): id, name, country, gender, status, profile link | gymnastics.sport biographies search |
| worldgymnastics_tra_athletes_profiles.csv | 6,316 athletes (all from European federations, plus every retired athlete): year of birth, profile link | gymnastics.sport athlete profiles |
| worldgymnastics_tra_results.csv | 22,817 result rows for 3,357 of those athletes (the others have no results listed), 2000-2026: event, category, rank and score in qualification and final | gymnastics.sport athlete profiles |
| worldgymnastics_tra_athletes_profiles_outside_europe.csv | the 3,103 active athletes of the other federations, same columns, collected on 22 December 2026 | gymnastics.sport athlete pages |
| worldgymnastics_tra_results_outside_europe.csv | 12,287 result rows for 2,111 of those athletes, same columns | gymnastics.sport athlete pages |
| champions_2004-2026_from_worldgymnastics.csv | 157 first places in finals at Olympic Games, World and Continental Championships (individual and synchro), derived from the results file. Only covers the athletes downloaded, so non-European champions who are still active are missing | derived |
| acrobaticsports_champions_PARTIAL.csv | 352 rows of champions tables (Olympic, World, European) | acrobaticsports.com "The champions" pages |

Limits
- Results give rank and total score only. No D, E, ToF or HD, and no completed-routine flag.
- A few official rows need checking: the team scores of the Pan American Championships of 2024, for example.
- Continental Championships appear in the profiles mostly from 2016 on.
- The acrobaticsports tables show 12 rows per page; only the first page of each table was read, so they are incomplete. Not checked against official results.
- Personal biography text (hobbies, injuries, family) was deliberately not copied; use the profile link.
- Nothing here has been verified against official result books yet.

Scripts: collect_wg_profiles.py (downloads the profiles that are missing) and parse_wg_profiles.py (profiles to CSV).
