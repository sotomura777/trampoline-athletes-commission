"""python3 -m stats : rebuild every file of site/data/ that has a module here."""
from stats import (apparatus, competition_preview, country_medals, feats, leaders, legends, one_source, personal_bests, power_ranking,
                   record_book, rule_changes, share_cards, sport_numbers, world_athletes)

MODULES = [share_cards, competition_preview, country_medals, feats, one_source, personal_bests, power_ranking, world_athletes, legends,
           record_book, apparatus, leaders, rule_changes, sport_numbers]

for module in MODULES:
    print(module.__name__, module.build())
