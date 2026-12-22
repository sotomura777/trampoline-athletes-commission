"""python3 -m stats : rebuild every file of site/data/ that has a module here."""
from stats import competition_preview, country_medals, feats, one_source, personal_bests, power_ranking, share_cards, world_athletes

MODULES = [share_cards, competition_preview, country_medals, feats, one_source, personal_bests, power_ranking, world_athletes]

for module in MODULES:
    print(module.__name__, module.build())
