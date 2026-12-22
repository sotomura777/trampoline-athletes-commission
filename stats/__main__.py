"""python3 -m stats : rebuild every file of site/data/ that has a module here."""
from stats import share_cards

MODULES = [share_cards]

for module in MODULES:
    print(module.__name__, module.build())
