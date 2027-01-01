"""python3 -m stats : rebuild every file of site/data/ that has a module here."""
from stats import (about_data, all_europe, apparatus, body_facts, calendar, competition_posts, competition_preview,
                   country_medals, feats, leaders, legends, one_source, open_questions, personal_bests, power_ranking, record_book,
                   rule_changes, senior_seasons, share_cards, sport_numbers, vision, world_athletes)

MODULES = [body_facts, share_cards, competition_preview, competition_posts, country_medals, feats, one_source,
           personal_bests, power_ranking, world_athletes, legends, record_book, apparatus, leaders, rule_changes,
           senior_seasons, sport_numbers, calendar, about_data, open_questions, vision, all_europe]

for module in MODULES:
    print(module.__name__, module.build())
