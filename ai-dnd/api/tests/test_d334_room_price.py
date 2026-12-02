"""D-334: a quoted price is said once, and exact coin held out against an open counter offer prepares the sale."""
import re
from api.tests import test_counter_keep_change as keep


class PriceSaidOnce(keep.KeepChangeHttp):
    async def test_room_offer_says_the_price_once(self):
        out = await self.utter('bir oda istiyorum', 0, False, economic_intent='room')
        figures = re.findall(r'\b50\b', out['narration'])
        self.assertEqual(len(figures), 1, out['narration'])

    async def test_exact_coin_against_the_open_offer_prepares_the_one_sale(self):
        await self.utter('bir bira alayim')
        before = self.assets()
        out = await self.utter('barmene 4 bakir veriyorum', 4, False, economic_intent='gift', deal='tip')
        card = out['state']['economic_offer']
        self.assertIsNotNone(card, out['narration'])
        self.assertEqual((card['max_total_cp'], card['tender_cp']), (4, 4))
        self.assertEqual([x['line_id'] for x in card['lines']], ['goods:0'])
        self.assertEqual(self.assets(), before)
        done, _ = await self.confirm(card)
        self.assertEqual((self.purse(), len(self.beers())), (96, 1))
        self.assertEqual(done['economic_resolution']['net_debit_cp'], 4)


for _name in dir(keep.KeepChangeHttp):  # only this file's tests run, not the ones the fixture carries
    if _name.startswith('test') and _name not in PriceSaidOnce.__dict__:
        setattr(PriceSaidOnce, _name, None)
