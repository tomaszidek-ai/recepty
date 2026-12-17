#!/usr/bin/env python3
"""Najde nejlevnější akční nabídky na kupi.cz a vypíše je jako malou tabulku.

Vstup (stdin, JSON): [{"name": "špagety", "queries": ["spagety", "testoviny spagety"],
  "include": "spagety", "exclude": "koreni|bolon|ready", "need": "400 g"}]
  include/exclude jsou regexy nad názvem produktu (volitelné), need je potřebné množství.
Použití: echo '<json>' | python3 -I kupi.py [--top 3]
Výstup: na surovinu max --top řádků seřazených podle ceny za potřebné množství.
"""
import sys, json, re, html, math, argparse, unicodedata, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

UNITS = {"g": ("g", 1), "kg": ("g", 1000), "ml": ("ml", 1), "l": ("ml", 1000),
         "dl": ("ml", 100), "cl": ("ml", 10), "ks": ("ks", 1)}

def plain(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

def clean(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()

def qty(text):
    m = re.search(r"([\d.,]+)\s*(kg|g|ml|l|dl|cl|ks)\b", text.replace("\xa0", " "))
    if not m:
        return None
    unit, mult = UNITS[m.group(2)]
    return float(m.group(1).replace(",", ".")) * mult, unit

def fetch(q):
    url = "https://www.kupi.cz/hledej?f=" + urllib.parse.quote(plain(q))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        return urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
    except Exception as e:
        print(f"! {q}: {e}", file=sys.stderr)
        return ""

def offers(page):
    for blk in page.split("discounts_shop_wrap")[1:]:
        shop = re.search(r'discounts_shop_name">(.*?)</span>\s*</a>', blk, re.S)
        slug = re.search(r'data-product="([^"]+)"', blk)
        price = re.search(r'discount_price_value">(.*?)</strong>', blk, re.S)
        amt = re.search(r'discount_amount">(.*?)</div>', blk, re.S)
        if not (shop and slug and price and amt):
            continue
        txt = clean(blk[:6000])
        until = re.search(r"\bdo\s+\S+\s+\d+\.\s?\d+\.", txt)
        note = re.search(r"platí (?:pouze|jen) [^.]{0,40}?(?=\d|$| do )", txt)
        p = float(re.search(r"[\d,]+", clean(price.group(1)).replace(" ", "")).group().replace(",", "."))
        yield dict(shop=clean(shop.group(1)), slug=slug.group(1), price=p,
                   pack=qty(clean(amt.group(1))), until=until.group(0)[3:] if until else "?",
                   note=note.group(0).strip() if note else "")

def solve(item, top):
    pages = [fetch(q) for q in item["queries"]]
    inc, exc = item.get("include"), item.get("exclude")
    need = qty(item["need"]) if item.get("need") else None
    seen, rows = set(), []
    for pg in pages:
        for o in offers(pg):
            key = (o["shop"], o["slug"], o["price"])
            if key in seen or not o["pack"]:
                continue
            seen.add(key)
            name = plain(o["slug"])
            if (inc and not re.search(plain(inc), name)) or (exc and re.search(plain(exc), name)):
                continue
            size, unit = o["pack"]
            if need and need[1] != unit:
                continue
            per_unit = o["price"] / size
            cost_need = per_unit * need[0] if need else per_unit
            packs = math.ceil(need[0] / size) if need else 1
            o.update(unit=unit, per_unit=per_unit, cost_need=cost_need, cost_packs=packs * o["price"], packs=packs)
            rows.append(o)
    rows.sort(key=lambda o: o["cost_need"])
    out = [f"## {item['name']} (potřeba {item.get('need', '-')})"]
    if not rows:
        out.append("bez akce / nenalezeno")
    for o in rows[:top]:
        base = 100 if o["unit"] != "ks" else 1
        out.append(f"{o['shop']} | {o['slug']} | {o['price']:.2f} Kč za {o['pack'][0]:g} {o['unit']} | "
              f"{o['per_unit'] * base:.2f} Kč/{base:g} {o['unit']} | potřeba: {o['cost_need']:.2f} Kč, "
              f"balení: {o['packs']}x = {o['cost_packs']:.2f} Kč | do {o['until']}"
              + (f" | {o['note']}" if o["note"] else "") + f" | https://www.kupi.cz/sleva/{o['slug']}")
    return "\n".join(out) + "\n"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=3)
    a = ap.parse_args()
    items = json.load(sys.stdin)
    with ThreadPoolExecutor(max_workers=len(items) or 1) as ex:
        for out in ex.map(lambda it: solve(it, a.top), items):
            print(out, end="")
