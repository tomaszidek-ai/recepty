---
name: nejlevnejsi-ingredience
description: K seznamu ingrediencí (z receptu nebo od uživatele) najde na kupi.cz aktuální akční ceny a sestaví nejlevnější nákup – obchod, cena, cena za kg/l, platnost akce a celkový odhad. Použij, když uživatel chce vědět, kde nakoupit suroviny levně, kolik bude stát uvaření jídla nebo hledá slevy na konkrétní potraviny, i když zdroje cen nezmíní.
---

# Nejlevnější ingredience

Ceny hledá skript `scripts/kupi.py` (stahuje kupi.cz, filtruje, přepočítá na potřebné množství a vypíše jen pár řádků). Nenačítej stránky kupi.cz přes WebFetch: jsou to stovky kB HTML a skript z nich vrátí pár řádků.

## Použití

```bash
echo '[{"name":"špagety","queries":["spagety","testoviny spagety"],"include":"spagety","exclude":"koreni|bolon|ready|omack","need":"400 g"}]' \
  | python3 -I scripts/kupi.py --top 3
```

Pole položky: `name` (název), `queries` (1–3 podoby hledaného výrazu, bez diakritiky stačí), `include` / `exclude` (regexy nad názvem produktu, které vyřadí nepříbuzné výsledky jako koření a hotová jídla), `need` (potřebné množství: `400 g`, `0.5 l`, `4 ks`). Všechny suroviny pošli v jednom volání, dotazy běží paralelně.

Výstup: na surovinu pár řádků seřazených podle ceny za potřebné množství, s obchodem, cenou za balení, cenou za 100 g/ks, počtem balení, platností a odkazem. Značka `do ?` znamená neznámou platnost; poznámky typu "jen s aplikací" přenes do výsledku.

## Vyhodnocení

- Z každé suroviny vyber řádek s nejnižší cenou za potřebné množství; uveď i cenu za celá balení (větší balení bývá levnější za kus, ale zbude).
- Spočítej celkem pro nejlevnější mix obchodů a pro jediný obchod, který pokryje nejvíc surovin.
- Suroviny bez nálezu ("bez akce / nenalezeno") rovnou nevymýšlej; zkus jinou podobu dotazu nebo `exclude` zmírnit. Až potom je označ jako bez akce.
- Nahlas rozdíly oproti receptu (grana padano místo parmezánu, jiný druh slaniny).

## Druhotné zdroje (jen když kupi.cz nestačí)

akcniceny.cz a letakomat.cz nemají přímé vyhledávání (běží přes JavaScript, URL s dotazem vrací 404). Sahej po nich jen pro suroviny, které kupi.cz nenašlo: WebSearch `site:akcniceny.cz <surovina> akce`, případně totéž pro letakomat.cz. Jsou to dražší kroky, proto ne jako výchozí.
