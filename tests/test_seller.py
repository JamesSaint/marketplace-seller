import importlib.util, io, json, os, tempfile, unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


seller = load("seller", "seller.py")
draft = load("draft_local", "draft-local.py")
EXAMPLE = ROOT / "stages/01-prepare/references/example-listing.json"


class Base(unittest.TestCase):
    def setUp(self):
        self.item = json.loads(EXAMPLE.read_text())

    def errors(self, **changes):
        return " | ".join(seller.check({**self.item, **changes})[0])


class CheckTests(Base):
    def test_example_passes(self):
        self.assertEqual(self.errors(), "")

    def test_title_limit(self):
        self.assertEqual(self.errors(ebay_title="x" * 80), "")
        self.assertIn("limit is 80", self.errors(ebay_title="x" * 81))

    def test_private_details(self):
        self.assertIn("email", self.errors(description="Write to a@example.com"))
        self.assertIn("phone", self.errors(description="Ring 07700 900123"))
        self.assertIn("postcode", self.errors(description="Collect from SW1A 1AA"))

    def test_sizes_are_not_private_details(self):
        self.assertEqual(self.errors(quantity=1, description="Bulbs 12V 60/55W H4, 22mm valve V4073, 600x900 tiles, A1314 keyboard"), "")

    def test_private_lowest(self):
        self.assertIn("gives away", self.errors(lowest_private=4, description="Would take £4"))
        self.assertEqual(self.errors(quantity=1, lowest_private=4, description="Cost £45 new"), "")
        self.assertIn("above the price", self.errors(lowest_private=99))

    def test_open_questions_and_cash_block(self):
        self.assertIn("open questions", self.errors(unsure=["Does it work?"]))
        self.assertIn("cash", self.errors(description="Cash please"))

    def test_bad_values(self):
        for change in ({"price": "£6"}, {"price": 0}, {"price": True}, {"quantity": 0}, {"sold_prices": ["£5"]}, {"sites": ["etsy"]},
                       {"sites": []}, {"condition": "Used"}, {"description": ""}, {"ebay_delivery": None}):
            self.assertTrue(self.errors(**change), change)

    def test_missing_photo(self):
        self.assertIn("photo not found", self.errors(photos=["inbox/none.jpg"]))

    def test_price_per_item_must_be_clear(self):
        self.assertIn("Price is for one", self.errors(description="Two brackets."))
        self.assertIn("says otherwise", self.errors(description="Two brackets. Price is for two."))
        self.assertEqual(self.errors(quantity=1, description="A bracket."), "")

    def test_stock_phrases_are_flagged(self):
        w = seller.check({**self.item, "description": "Lamp. Untested. Signs of wear. Price is for one."})[1]
        self.assertTrue(any("stock phrase" in x for x in w))

    def test_powered_items_must_say_if_they_work(self):
        def powered(text):
            return any("powered" in w for w in seller.check({**self.item, "description": text})[1])
        self.assertTrue(powered("Cordless drill with one battery."))
        self.assertFalse(powered("Cordless drill with one battery. Untested."))

    def test_blade_warning(self):
        w = seller.check({**self.item, "ebay_title": "Cutter Mattock"})[1]
        self.assertTrue(any("bladed" in x for x in w))


class NewSiteTests(Base):
    def vinted(self, **changes):
        return {**self.item, "sites": ["vinted"], "quantity": 1, "vinted_parcel": "small",
                "description": "Green metal desk lamp. About 45 cm tall. Switched on and working today. Posted from Exampletown.", **changes}

    def test_gumtree_falls_back_to_short_title(self):
        self.assertEqual(seller.title_for(self.item, "gumtree"), self.item["facebook_title"])
        self.assertEqual(self.errors(sites=["ebay", "facebook", "gumtree"]), "")

    def test_vinted_is_postage_only(self):
        self.assertEqual(" | ".join(seller.check(self.vinted())[0]), "")
        self.assertIn("postage only", " | ".join(seller.check(self.vinted(description="Collection only from Exampletown."))[0]))
        self.assertIn("mentions cash", " | ".join(seller.check(self.vinted(description="Cash please. Posted."))[0]))
        self.assertIn("vinted_parcel", " | ".join(seller.check(self.vinted(vinted_parcel="huge"))[0]))

    def test_vinted_description_override(self):
        both = {**self.item, "sites": ["facebook", "vinted"], "vinted_parcel": "medium",
                "vinted_description": "Green metal desk lamp. Working. Price is for one. Posted."}
        self.assertEqual(" | ".join(seller.check(both)[0]), "")

    def test_vinted_conditions(self):
        self.assertEqual(seller.vinted_condition(self.item), "Good")
        self.assertIn("no condition", " | ".join(seller.check(self.vinted(condition="For parts"))[0]))
        self.assertEqual(" | ".join(seller.check(self.vinted(condition="For parts", vinted_condition="Satisfactory"))[0]), "")

    def test_pack_per_site(self):
        text = seller.pack({**self.item, "sites": ["ebay", "facebook", "gumtree", "vinted"], "vinted_parcel": "small",
                            "vinted_description": "Lamp. Working. Price is for one. Posted."})
        gumtree, vinted = text.split("## Gumtree")[1].split("## Vinted")
        self.assertIn("Cash on collection", gumtree)
        self.assertNotIn("Cash", vinted)
        self.assertIn("Parcel size:** Small", vinted)
        self.assertIn("Condition:** Good", vinted)
        self.assertIn("Make 2 listings", vinted)

    def test_table_names_every_site(self):
        text = seller.table([{**self.item, "sites": ["ebay", "facebook", "gumtree", "vinted"], "vinted_parcel": "small"}])
        self.assertIn("eBay, Facebook Marketplace, Gumtree and Vinted", text)
        self.assertIn("Collect; Vinted post", text)
        self.assertIn("Which sites?", text)

    def test_blades_warn_on_new_sites(self):
        w = seller.check({**self.item, "sites": ["gumtree"], "facebook_title": "Cutter Mattock"})[1]
        self.assertTrue(any("Gumtree's prohibited" in x for x in w))


class PackTests(Base):
    def test_cash_only_on_marketplace_and_lowest_hidden(self):
        text = seller.pack({**self.item, "lowest_private": 4.37})
        ebay, facebook = text.split("## Facebook Marketplace")
        self.assertNotIn("Cash", ebay)
        self.assertIn("Cash on collection", facebook)
        self.assertNotIn("4.37", text)


class TableTests(Base):
    def test_one_table_holds_everything(self):
        text = seller.table([{**self.item, "unsure": ["Is it steel?"], "agreed": False},
                             {**self.item, "facebook_title": "Splitting maul | big", "quantity": 1, "ebay_delivery": "both"}])
        self.assertIn("x 2 | £14 each", text)
        self.assertIn("4 sold, £11 to £16", text)
        self.assertIn("no sold prices", seller.table([{**self.item, "sold_prices": []}]))
        self.assertIn("Item 1: Is it steel?", text)
        self.assertIn("Splitting maul / big", text)
        self.assertIn("eBay post or collect", text)
        self.assertIn("Item 2: this may be a bladed", text)

    def test_unfinished_item_still_shows(self):
        self.assertIn("not set", seller.table([{"slug": "thing"}]))


class PriceTests(unittest.TestCase):
    def test_guide(self):
        r = seller.guide_price([20, 25, 30])
        self.assertEqual((r["middle"], r["guide"], r["confidence"]), (25, 30, "low"))
        self.assertEqual(seller.guide_price([0.5])["guide"], 1)

    def test_rejects_nothing(self):
        with self.assertRaises(seller.SellerError):
            seller.guide_price([])


class LedgerTests(Base):
    def setUp(self):
        super().setUp()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        old = os.environ.get("MARKETPLACE_SELLER_DATA")
        os.environ["MARKETPLACE_SELLER_DATA"] = self.tmp.name
        self.addCleanup(lambda: os.environ.pop("MARKETPLACE_SELLER_DATA") if old is None
                        else os.environ.__setitem__("MARKETPLACE_SELLER_DATA", old))

    def run_cli(self, *args):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            self.code = seller.main(list(args))
        return out.getvalue()

    def test_two_brackets_sell_across_sites(self):
        self.run_cli("record", str(EXAMPLE), "--site", "ebay", "--id", "1")
        self.assertIn("not on Facebook", self.run_cli("gaps"))
        self.run_cli("record", str(EXAMPLE), "--site", "facebook")
        self.assertIn("0 to cross-list", self.run_cli("gaps"))
        first = self.run_cli("sold", self.item["slug"], "--site", "facebook")
        self.assertIn("check the quantity shows 1", first)
        last = self.run_cli("sold", self.item["slug"], "--site", "ebay")
        self.assertIn("Facebook Marketplace: take the listing down now", last)
        with self.assertRaises(seller.SellerError):
            self.run_cli("sold", self.item["slug"], "--site", "ebay")

    def test_recording_another_site_keeps_what_is_left(self):
        self.run_cli("record", str(EXAMPLE), "--site", "ebay", "--id", "1")
        self.run_cli("sold", self.item["slug"], "--site", "ebay")
        self.run_cli("record", str(EXAMPLE), "--site", "facebook")
        self.assertIn("left: 1", self.run_cli("list"))

    def test_unagreed_listing_is_not_recorded(self):
        path = Path(self.tmp.name) / "x.json"
        path.write_text(json.dumps({**self.item, "agreed": False}))
        with self.assertRaises(seller.SellerError):
            self.run_cli("record", str(path), "--site", "ebay")

    def test_price_mismatch_is_refused(self):
        self.run_cli("add", "hook", "--name", "Hook", "--price", "3", "--site", "ebay")
        with self.assertRaises(seller.SellerError):
            self.run_cli("add", "hook", "--name", "Hook", "--price", "4", "--site", "facebook")
        self.run_cli("reprice", "hook", "4")
        self.run_cli("add", "hook", "--name", "Hook", "--price", "4", "--site", "facebook")

    def test_gaps_follow_planned_sites(self):
        path = Path(self.tmp.name) / "x.json"
        path.write_text(json.dumps({**self.item, "sites": ["facebook", "gumtree"]}))
        self.run_cli("record", str(path), "--site", "facebook")
        self.assertIn("not on Gumtree\n1 to cross-list", self.run_cli("gaps"))
        self.run_cli("plan", self.item["slug"], "--sites", "facebook,gumtree,vinted")
        self.assertIn("not on Gumtree and Vinted", self.run_cli("gaps"))
        self.run_cli("record", str(path), "--site", "gumtree")
        self.run_cli("plan", self.item["slug"], "--sites", "facebook,gumtree")
        self.assertIn("0 to cross-list", self.run_cli("gaps"))
        sale = self.run_cli("sold", self.item["slug"], "--site", "facebook")
        self.assertIn("Gumtree: edit the ad to say 1 left", sale)

    def test_old_records_keep_ebay_and_marketplace(self):
        Path(self.tmp.name, "ledger.json").write_text(json.dumps(
            {"hook": {"name": "Hook", "price": 3, "quantity": 1, "sales": [], "sites": {"ebay": {"status": "live"}}}}))
        self.assertIn("hook: not on Facebook Marketplace", self.run_cli("gaps"))

    def test_kept_on_one_site_is_not_a_gap(self):
        self.run_cli("add", "maul", "--name", "Maul", "--price", "25", "--site", "facebook", "--only", "seller's choice")
        self.assertIn("0 to cross-list", self.run_cli("gaps"))


class LocalModelTests(unittest.TestCase):
    good = {"item": "Hook", "brand": "", "size": "", "included": [], "flaws": [], "readable_text": [], "unsure": []}

    def test_shape(self):
        self.assertEqual(draft.parse(json.dumps({**self.good, "price": "£9"})), self.good)
        for bad in ({**self.good, "flaws": "rust"}, {**self.good, "item": " "}, {"item": "Hook"}):
            with self.assertRaises(ValueError):
                draft.parse(json.dumps(bad))


if __name__ == "__main__":
    unittest.main()
