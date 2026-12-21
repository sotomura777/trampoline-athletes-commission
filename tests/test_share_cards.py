"""Share cards against cases checked in the results books. Needs the database: python3 database/build_db.py"""
import unittest

from stats import common, share_cards
from stats.share_card_results import ordinal, person

GABRIEL_ALBUQUERQUE = 68540
PEDRO_FERREIRA = 30376
ZENKIN = 30235


class ShareCards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.athletes = share_cards.collect(common.database())['athletes']

    def moment(self, wg_id, moment_id):
        return next(moment for moment in self.athletes[wg_id]['moments'] if moment['id'] == moment_id)

    def test_confirmed_world_record_comes_first(self):
        first = self.athletes[GABRIEL_ALBUQUERQUE]['moments'][0]
        self.assertEqual((first['label'], first['value']), ('World record', '24.3'))
        self.assertEqual(first['event'], 'World Championships 2026, Nanjing')

    def test_world_record_only_when_confirmed(self):
        holders = {wg_id for wg_id, card in self.athletes.items()
                   if any(moment['kind'] == 'world_record' for moment in card['moments'])}
        self.assertEqual(holders, {int(row['wg_id']) for row in common.rule_rows('world_records.csv')})

    def test_world_cup_qualification_counts_for_the_best_score(self):
        self.assertEqual(self.moment(GABRIEL_ALBUQUERQUE, 'tra-score')['value'], '65.90')
        self.assertEqual(self.moment(PEDRO_FERREIRA, 'tra-score')['value'], '61.67')

    def test_time_of_flight(self):
        self.assertEqual(self.moment(PEDRO_FERREIRA, 'tra-time_of_flight')['value'], '18.01')

    def test_european_title(self):
        title = self.moment(PEDRO_FERREIRA, '17273-men-individual')
        self.assertEqual((title['label'], title['event']), ('European champion', 'European Championships 2024, Guimaraes'))

    def test_suspicious_value_is_left_out(self):
        values = {moment['value'] for moment in self.athletes.get(ZENKIN, {'moments': []})['moments']}
        self.assertNotIn('18.11', values)

    def test_only_european_federations(self):
        self.assertLessEqual({card['country'] for card in self.athletes.values()}, common.european_federations())

    def test_every_moment_can_be_drawn(self):
        for card in self.athletes.values():
            ids = [moment['id'] for moment in card['moments']]
            self.assertEqual(len(ids), len(set(ids)))
            for moment in card['moments']:
                self.assertTrue(all(moment[key] for key in ('label', 'value', 'caption', 'event')))

    def test_words(self):
        self.assertEqual([ordinal(place) for place in (1, 2, 3, 11, 22)], ['1st', '2nd', '3rd', '11th', '22nd'])
        self.assertEqual(person('ALBUQUERQUE Gabriel'), 'Gabriel Albuquerque')


if __name__ == '__main__':
    unittest.main()
