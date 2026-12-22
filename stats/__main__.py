"""python3 -m stats : rebuild every file of site/data/ that has a module here."""
from stats import competition_preview, country_medals, feats, one_source, personal_bests, share_cards

MODULES = [share_cards, competition_preview, country_medals, feats, one_source, personal_bests]

for module in MODULES:
    print(module.__name__, module.build())
