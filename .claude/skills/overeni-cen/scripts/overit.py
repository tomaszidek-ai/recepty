#!/usr/bin/env python3
"""Ověří řádky nákupu proti detailu nabídky na kupi.cz.

Vstup (stdin, JSON): [{"name","shop","slug","price","pack":"5000 g","need":"450 g",
  "need_cost":6.29,"until":"neděle 20. 12."}]
Výstup: na surovinu jeden řádek s výsledky kontrol, včetně posouzení, zda jde o skutečnou slevu
(akční cena vs. "běžně stojí" z detailu kupi.cz, přepočteno na stejnou jednotku).
Pásma: <5 % = není sleva, 5-15 % = slabá, >=15 % = reálná; bez reference = nelze ověřit.
"""
import sys, json, re, html, unicodedata, urllib.request
from concurrent.futures import ThreadPoolExecutor

UNITS = {"g": 1, "kg": 1000, "ml": 1, "l": 1000, "dl": 100, "cl": 10, "ks": 1}

def plain(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

def qty(t):
    m = re.search(r"([\d.,]+)\s*(kg|g|ml|l|dl|cl|ks)\b", t)
    return float(m.group(1).replace(",", ".")) * UNITS[m.group(2)] if m else None

def clean(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()

def blocks(slug):
    """Vrátí nabídky na detailu: [(obchod, cena, text bloku)] nebo (None, chyba)."""
    req = urllib.request.Request("https://www.kupi.cz/sleva/" + slug, headers={"User-Agent": "Mozilla/5.0"})
    try:
        raw = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
    except Exception as e:
        return None, str(e)
    out = []
    ref = None
    m = re.search(r"([\d.,]+)\s*(kg|g|ml|l|dl|cl|ks)\s+běžně stojí\s*([\d\s,]+?)\s*Kč", clean(raw))
    if m:
        q = float(m.group(1).replace(",", ".")) * UNITS[m.group(2)]
        ref = float(m.group(3).replace(" ", "").replace(",", ".")) / q if q else None
    for blk in raw.split("discounts_shop_wrap")[1:]:
        shop = re.search(r'discounts_shop_name">(.*?)</span>\s*</a>', blk, re.S)
        price = re.search(r'discount_price_value">(.*?)</strong>', blk, re.S)
        if shop and price:
            pr = float(re.search(r"[\d,]+", clean(price.group(1)).replace(" ", "")).group().replace(",", "."))
            pc = re.search(r'discount_percentage">(.*?)</div>', blk, re.S)
            out.append((clean(shop.group(1)), pr, plain(clean(blk[:6000])), clean(pc.group(1)) if pc else ""))
    return (out, ref), ""

def check(it):
    res, err = blocks(it["slug"])
    if res is None:
        return f"{it['name']}: NEDOSTUPNÉ ({err})"
    offs, ref = res
    same = [o for o in offs if plain(o[0]) == plain(it["shop"])]
    shop_ok = bool(same)
    price_ok = any(abs(o[1] - float(it["price"])) < 0.005 for o in same)
    if it.get("until") and it["until"] != "?" and same:
        want = plain(re.sub(r"^\S+\s+", "", it["until"])).replace(" ", "")
        until_ok = any(want in o[2].replace(" ", "") for o in same)
    else:
        until_ok = None
    pack, need = qty(it["pack"]), qty(it["need"])
    calc = round(it["price"] / pack * need, 2) if pack and need else None
    calc_ok = calc is not None and abs(calc - float(it["need_cost"])) < 0.015
    f = lambda b: "ano" if b else ("?" if b is None else "NE")
    unit_price = it["price"] / pack if pack else None
    kupi_pct = next((o[3] for o in same if o[3]), "")
    if ref and unit_price:
        pct = (1 - unit_price / ref) * 100
        verdikt = "není sleva" if pct < 5 else ("slabá sleva" if pct < 15 else "reálná sleva")
        sleva = f"{verdikt} ({pct:.0f} % pod běžnou cenou, běžně {ref * (pack or 1):.2f} Kč za {it['pack']}" + (f", kupi uvádí {kupi_pct}" if kupi_pct else "") + ")"
    else:
        sleva = "nelze ověřit (kupi.cz neuvádí běžnou cenu)" + (f", kupi uvádí {kupi_pct}" if kupi_pct else "")
    seen = ", ".join(f"{o[0]} {o[1]:.2f}" for o in offs) or "žádná"
    return (f"{it['name']}: cena {f(price_ok)} | obchod {f(shop_ok)} | platnost {f(until_ok)} | "
            f"přepočet {f(calc_ok)} (správně {calc} Kč, uvedeno {it['need_cost']}) | sleva: {sleva} | na stránce: {seen} | "
            f"https://www.kupi.cz/sleva/{it['slug']}")

items = json.load(sys.stdin)
with ThreadPoolExecutor(8) as ex:
    for line in ex.map(check, items):
        print(line)
