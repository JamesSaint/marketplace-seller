#!/usr/bin/env python3
"""Checks listings, prints paste-ready text and keeps the record of what is listed where.

Records live in data/ledger.json, or in the folder named by MARKETPLACE_SELLER_DATA.
This tool never contacts a website. A record says what was seen when it was made.
"""
import argparse, json, os, re, statistics, sys, tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITES = {"ebay": "eBay", "facebook": "Facebook Marketplace"}
CONDITIONS = ("New", "Used - Like New", "Used - Good", "Used - Fair", "For parts")
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
BLADES = re.compile(r"\b(axe|hatchet|maul|mattock|machete|knife|knives|sword|billhook|scythe|sickle|cleaver)s?\b", re.I)
POWERED = re.compile(r"\b(cordless|battery|batteries|charger|electric|mains|plug|motor|drill|lamp|laptop|phone|tablet|console|printer|speaker|headphones)\b", re.I)
TESTED = re.compile(r"\b(un)?tested\b|\bworking\b|\bworks\b|for parts|new in box|unopened|sealed", re.I)
PRIVATE = {
    "an email address": re.compile(r"[\w.+-]+@[\w-]+\.\w+"),
    "a phone number": re.compile(r"(?<!\w)(?:\+44\s?|0)(?:\d[\s-]?){9,10}(?!\w)"),
    "a full postcode": re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b", re.I),
}


class SellerError(Exception):
    pass


def money(value):
    return f"£{value:.0f}" if float(value).is_integer() else f"£{value:.2f}"


def is_price(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0 < value < 1e6


def load(path):
    try:
        item = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as e:
        raise SellerError(f"Cannot read {path}: {e.strerror}")
    except ValueError as e:
        raise SellerError(f"{path} is not valid JSON: {e}")
    if not isinstance(item, dict):
        raise SellerError(f"{path} must hold one JSON object")
    return item


def title_for(item, site):
    return item.get(f"{site}_title") or item.get("title") or ""


def check(item):
    """Return (errors, warnings) for one listing."""
    errors, warnings = [], []
    if not SLUG.fullmatch(str(item.get("slug", ""))):
        errors.append("slug must be lowercase-with-hyphens")
    sites = item.get("sites")
    if not isinstance(sites, list) or not sites or any(s not in SITES for s in sites):
        errors.append('sites must list "ebay", "facebook" or both')
        sites = []
    if not is_price(item.get("price")):
        errors.append("price must be a number above zero, without a pound sign")
    if item.get("condition") not in CONDITIONS:
        errors.append("condition must be one of: " + ", ".join(CONDITIONS))
    description = item.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append("description is empty")
        description = ""
    quantity = item.get("quantity", 1)
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1:
        errors.append("quantity must be a whole number, 1 or more")
    elif quantity > 1 and not re.search(r"price is for one\b|\beach\b(?! sticks?)", description, re.I):
        errors.append('several for sale: the description must say "Price is for one"')
    if isinstance(quantity, int) and quantity > 1 and re.search(r"price is for (?!one\b)", description, re.I):
        errors.append("the price is per item, but the description says otherwise")
    if "ebay" in sites and item.get("ebay_delivery") not in ("collection", "post", "both"):
        errors.append("ebay_delivery must be collection, post or both")

    for site in sites:
        title = title_for(item, site)
        if not isinstance(title, str) or not title.strip():
            errors.append(f"{SITES[site]} title is empty")
            continue
        if site == "ebay" and len(title) > 80:
            errors.append(f"eBay title is {len(title)} characters; the limit is 80")
        if site == "facebook" and len(title) > 65:
            warnings.append(f"Marketplace title is {len(title)} characters; about 65 reads best on a phone")
        if re.search(r"[£$€]\s?\d", title):
            errors.append(f"{SITES[site]} title contains a price")

    public = "\n".join([str(title_for(item, s)) for s in SITES] + [description, str(item.get("payment") or "")])
    for name, pattern in PRIVATE.items():
        if pattern.search(public):
            errors.append(f"text contains {name}")
    if "\u2014" in public:
        errors.append("text contains an em dash")
    lowest = item.get("lowest_private")
    if lowest is not None:
        if not is_price(lowest):
            errors.append("lowest_private must be a number above zero")
        else:
            if is_price(item.get("price")) and lowest > item["price"]:
                errors.append("lowest_private is above the price")
            if lowest != item.get("price") and re.search(rf"£\s?{re.escape(money(lowest)[1:])}(?![\d.]*\d)", public):
                errors.append("text gives away the private lowest price")
    if "ebay" in sites and re.search(r"\bcash\b", description, re.I):
        errors.append("description mentions cash; put it in payment, which goes on Marketplace only")

    unsure = item.get("unsure") or []
    if unsure:
        errors.append("open questions remain: " + "; ".join(map(str, unsure)))
    vague = re.search(r"signs of wear|light marks|good condition|works perfectly|barely used", description, re.I)
    if vague:
        warnings.append(f'"{vague.group()}" is a stock phrase: name what the photo shows, or delete it')
    if item.get("agreed") is not True:
        warnings.append("the seller has not agreed this yet")
    sales = item.get("sold_prices", [])
    if not isinstance(sales, list) or any(not is_price(s) for s in sales):
        errors.append("sold_prices must be a list of numbers, or [] if none were found")
    if item.get("condition") != "New" and POWERED.search(public) and not TESTED.search(description):
        warnings.append("this looks powered: say whether it works or is untested")
    photos = item.get("photos")
    if not photos:
        warnings.append("no photos listed")
    else:
        for photo in photos:
            if not (ROOT / os.path.expanduser(str(photo))).is_file():
                errors.append(f"photo not found: {photo}")
    if "ebay" in sites and (item.get("bladed") or BLADES.search(public)):
        if item.get("ebay_delivery") != "post":
            warnings.append("this may be a bladed item: eBay refuses collection and wants postage with an age check")
    return errors, warnings


def basis(item):
    sales = item.get("sold_prices")
    if not isinstance(sales, list) or not sales or any(not is_price(s) for s in sales):
        return "My judgement, no sold prices"
    spread = money(min(sales)) if min(sales) == max(sales) else f"{money(min(sales))} to {money(max(sales))}"
    return f"{len(sales)} sold, {spread}"


def table(items):
    """One message for the seller: every item, price and open question."""
    def cell(v):
        return str(v).replace("|", "/").replace("\n", " ")
    out = ["| # | Item | Price | Based on | Where | Handover |", "|---|---|---|---|---|---|"]
    questions, notes = [], []
    for n, item in enumerate(items, 1):
        sites = [s for s in item.get("sites") or [] if s in SITES]
        name = title_for(item, "facebook") or title_for(item, "ebay") or item.get("slug", "?")
        quantity = item.get("quantity", 1)
        price = money(item["price"]) if is_price(item.get("price")) else "not set"
        if quantity != 1:
            name, price = f"{name} x {quantity}", price + " each"
        posted = "ebay" in sites and item.get("ebay_delivery") in ("post", "both")
        handover = {"post": "eBay post", "both": "eBay post or collect"}[item["ebay_delivery"]] if posted else "Collect"
        out.append(f"| {n} | {cell(name)} | {price} | {basis(item)} | "
                   f"{' and '.join(SITES[s] for s in sites) or 'not set'} | {handover} |")
        questions += [f"- Item {n}: {q}" for q in item.get("unsure") or []]
        notes += [f"- Item {n}: {w}" for w in check(item)[1] if "bladed" in w or "powered" in w]
    if notes:
        out += ["", "Likely problems:"] + notes
    if questions:
        out += ["", "Questions:"] + questions
    out += ["", "Happy with these prices and sites?"]
    return "\n".join(out)


def pack(item):
    out = [f"# {item['slug']}", "", "Not live until someone publishes it and sees it live.", ""]
    quantity = item.get("quantity", 1)
    delivery = {"collection": "Local collection only", "post": "Postage only", "both": "Postage and local collection"}
    for site in item["sites"]:
        rows = [("Title", title_for(item, site)),
                ("Price", money(item["price"]) + (' in "Buyer will pay"' if site == "ebay" else "")),
                ("Condition", item["condition"])]
        text = item["description"].strip()
        if site == "ebay":
            rows += [("Quantity", str(quantity)), ("Delivery", delivery[item["ebay_delivery"]]),
                     ("Offers", "Off, unless the seller wants them")]
        else:
            if quantity > 1:
                rows.append(("Copies", f"Make {quantity} listings, titled (1 of {quantity}) and so on"))
            if item.get("payment"):
                text += " " + item["payment"].strip()
        rows.append(("Paid promotion", "Off"))
        out += [f"## {SITES[site]}", ""] + [f"- **{k}:** {v}" for k, v in rows] + ["", text, ""]
    if item.get("photos"):
        out += ["## Photos, in order", ""] + [f"{n}. `{p}`" for n, p in enumerate(item["photos"], 1)] + [""]
    return "\n".join(out)


def guide_price(sold):
    if not sold or any(not is_price(p) for p in sold):
        raise SellerError("Give one or more sold prices above zero")
    middle = statistics.median(sold)
    target = middle * 1.1
    step = 1 if target < 20 else 5
    guide = max(step, int(target / step + 0.5) * step)
    level = "high" if len(sold) >= 8 else "medium" if len(sold) >= 4 else "low"
    return {"sales": len(sold), "low": min(sold), "middle": middle, "high": max(sold), "guide": guide, "confidence": level}


def ledger_path():
    return Path(os.path.expanduser(os.environ.get("MARKETPLACE_SELLER_DATA") or str(ROOT / "data"))) / "ledger.json"


def read_ledger():
    path = ledger_path()
    if not path.exists():
        return {}
    data = load(path)
    return data


def write_ledger(data):
    path = ledger_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".ledger-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, sort_keys=True)
            f.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def find(data, slug):
    if slug not in data:
        raise SellerError(f"No record called {slug}. Run: python3 scripts/seller.py list")
    return data[slug]


def record(data, slug, name, price, quantity, site, ref=None, only=None):
    if not SLUG.fullmatch(slug):
        raise SellerError("slug must be lowercase-with-hyphens")
    if not is_price(price) or quantity < 1:
        raise SellerError("price must be above zero and quantity 1 or more")
    item = data.setdefault(slug, {"name": name, "price": price, "quantity": quantity, "sites": {}, "sales": []})
    if item["sites"] and item["price"] != price:
        raise SellerError(f"{slug} is recorded at {money(item['price'])}. Use reprice first, so both sites match")
    item.update(name=name, price=price, quantity=quantity)
    entry = {"status": "live", "seen": date.today().isoformat()}
    if ref:
        entry["id"] = ref
    item["sites"][site] = entry
    if only:
        item["one_site_only"] = only
    return item


def live_sites(item):
    return [s for s in SITES if item["sites"].get(s, {}).get("status") == "live"]


def sell(item, site, count=1, price=None):
    """Record a sale and return the follow-up actions for both sites."""
    if count < 1 or count > item["quantity"]:
        raise SellerError(f"Only {item['quantity']} left in the records")
    item["sales"].append({"site": site, "count": count, "price": price if price is not None else item["price"],
                          "date": date.today().isoformat()})
    item["quantity"] -= count
    actions = []
    for s in live_sites(item):
        if item["quantity"] == 0:
            item["sites"][s]["status"] = "check it is down"
            actions.append(f"{SITES[s]}: " + ("check it shows as sold" if s == site else "take the listing down now"))
        elif s == "ebay":
            actions.append(f"eBay: check the quantity shows {item['quantity']}")
        else:
            actions.append(f"Facebook Marketplace: leave {item['quantity']} listing(s) up, take the rest down")
    return actions


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, text in (("check", "check listing files"), ("table", "one approval table for the seller"), ("pack", "print paste-ready text")):
        s = sub.add_parser(name, help=text)
        s.add_argument("files", nargs="+")
    s = sub.add_parser("price", help="guide price from real sold prices")
    s.add_argument("sold", nargs="+", type=float)
    s = sub.add_parser("record", help="record a listing you have seen live")
    s.add_argument("file")
    s.add_argument("--site", choices=SITES, required=True)
    s.add_argument("--id")
    s.add_argument("--only", help="why this item stays on one site")
    s = sub.add_parser("add", help="record a live listing that has no listing file")
    s.add_argument("slug")
    s.add_argument("--name", required=True)
    s.add_argument("--price", type=float, required=True)
    s.add_argument("--quantity", type=int, default=1)
    s.add_argument("--site", choices=SITES, required=True)
    s.add_argument("--id")
    s.add_argument("--only", help="why this item stays on one site")
    sub.add_parser("list", help="show the records")
    sub.add_parser("gaps", help="items on one site only")
    s = sub.add_parser("reprice", help="record a price already changed on every site")
    s.add_argument("slug")
    s.add_argument("price", type=float)
    s = sub.add_parser("sold", help="record a sale and list what to take down")
    s.add_argument("slug")
    s.add_argument("--site", choices=SITES, required=True)
    s.add_argument("--count", type=int, default=1)
    s.add_argument("--price", type=float)
    s = sub.add_parser("down", help="record that a listing has gone from a site")
    s.add_argument("slug")
    s.add_argument("--site", choices=SITES, required=True)
    a = p.parse_args(argv)

    if a.cmd == "table":
        print(table([load(f) for f in a.files]))
        return 0
    if a.cmd in ("check", "pack"):
        failed = False
        for f in a.files:
            item = load(f)
            errors, warnings = check(item)
            failed |= bool(errors)
            stream = sys.stdout if a.cmd == "check" else sys.stderr
            for e in errors:
                print(f"ERROR {f}: {e}", file=stream)
            for w in warnings:
                print(f"WARNING {f}: {w}", file=stream)
            if a.cmd == "check" and not errors:
                print(f"OK {f}")
            if a.cmd == "pack" and not errors:
                print(pack(item))
        return 1 if failed else 0
    if a.cmd == "price":
        r = guide_price(a.sold)
        print(f"Sales: {r['sales']} ({r['confidence']} confidence)\nRange: {money(r['low'])} to {money(r['high'])}\n"
              f"Middle: {money(r['middle'])}\nGuide price: {money(r['guide'])}")
        return 0

    data = read_ledger()
    if a.cmd == "record":
        listing = load(a.file)
        errors, _ = check(listing)
        if errors:
            raise SellerError("Listing has errors. Run check first")
        if listing.get("agreed") is not True:
            raise SellerError("The seller has not agreed this listing. Nothing recorded")
        if a.site not in listing["sites"]:
            raise SellerError(f"{a.site} is not in this listing's sites")
        record(data, listing["slug"], title_for(listing, a.site), listing["price"], listing.get("quantity", 1), a.site, a.id, a.only)
        write_ledger(data)
        print(f"Recorded {listing['slug']} on {SITES[a.site]}")
    elif a.cmd == "add":
        record(data, a.slug, a.name, a.price, a.quantity, a.site, a.id, a.only)
        write_ledger(data)
        print(f"Recorded {a.slug} on {SITES[a.site]}")
    elif a.cmd == "list":
        for slug, i in sorted(data.items()):
            where = ", ".join(f"{s}: {e['status']}" + (f" ({e['id']})" if e.get("id") else "") for s, e in i["sites"].items())
            print(f"{slug} | {money(i['price'])} | left: {i['quantity']} | {where}")
        print(f"{len(data)} item(s). Records only: check the sites for what is live now.")
    elif a.cmd == "gaps":
        found = 0
        for slug, i in sorted(data.items()):
            live = live_sites(i)
            if len(live) == 1:
                missing = next(s for s in SITES if s not in live)
                note = f" (kept on one site: {i['one_site_only']})" if i.get("one_site_only") else ""
                print(f"{slug}: not on {SITES[missing]}{note}")
                found += not note
        print(f"{found} to cross-list")
    elif a.cmd == "reprice":
        if not is_price(a.price):
            raise SellerError("price must be above zero")
        item = find(data, a.slug)
        old, item["price"] = item["price"], a.price
        write_ledger(data)
        print(f"{a.slug}: {money(old)} to {money(a.price)} in the records. Change it on: "
              + (", ".join(SITES[s] for s in live_sites(item)) or "nowhere live"))
    elif a.cmd == "sold":
        if a.price is not None and not is_price(a.price):
            raise SellerError("price must be above zero")
        item = find(data, a.slug)
        actions = sell(item, a.site, a.count, a.price)
        write_ledger(data)
        print(f"Recorded. Left: {item['quantity']}")
        for x in actions:
            print("- " + x)
    elif a.cmd == "down":
        item = find(data, a.slug)
        if a.site not in item["sites"]:
            raise SellerError(f"{a.slug} was never recorded on {SITES[a.site]}")
        item["sites"][a.site].update(status="down", seen=date.today().isoformat())
        write_ledger(data)
        print(f"{a.slug} is down on {SITES[a.site]}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SellerError as e:
        print(f"ERROR {e}", file=sys.stderr)
        sys.exit(1)
