---
name: overeni-cen
description: Fact-check cen z výstupu skillů recept-ingredience / nejlevnejsi-ingredience. Pro každý řádek tabulky znovu stáhne detail nabídky na kupi.cz a ověří cenu, obchod, velikost balení a platnost akce, přepočítá cenu za potřebné množství i součty a zkontroluje, že produkt odpovídá surovině z receptu a posoudí, jestli jde o skutečnou slevu, nebo jen marketingové „v akci“. Použij, když uživatel chce ověřit, zkontrolovat nebo "fact-checknout" ceny, nebo po sestavení nákupu před tím, než se na čísla spoléhá.
---

# Ověření cen (fact check)

Cíl: potvrdit, že každé číslo v tabulce s cenami je skutečně na kupi.cz a že je správně přepočítané. Neověřuje recept (to dělá skill `fact-checker`), jen ceny a nákup.

## Postup

1. Z tabulky v konverzaci sestav JSON, jeden objekt na surovinu:
   `{"name","shop","slug","price","pack","need","need_cost","until"}`
   - `slug` je část URL za `https://www.kupi.cz/sleva/`.
   - `price` je cena balení v Kč, `pack` velikost balení (`5000 g`, `20 ks`), `need` potřebné množství (`450 g`), `need_cost` uvedená cena za potřebné množství, `until` uvedená platnost (např. `neděle 20. 12.`).
2. Spusť skript (jedno volání, detaily se stahují paralelně):
   ```bash
   echo '<json>' | python3 -I scripts/overit.py
   ```
   Skript pro každou surovinu stáhne detail, hledá v něm uvedenou cenu, obchod a platnost, přepočítá `price / pack * need` a porovná s `need_cost`. Navíc porovná akční cenu s „běžně stojí“ z detailu kupi.cz (přepočteno na stejnou jednotku) a vypíše pásmo: `není sleva` (pod 5 %), `slabá sleva` (5–15 %), `reálná sleva` (15 % a více) nebo `nelze ověřit` (kupi.cz běžnou cenu neuvádí). Pokud kupi.cz u nabídky ukazuje vlastní procento slevy, vypíše ho k porovnání.
3. Přečti výstup a doplň, co skript nepozná:
   - **Shoda produktu**: odpovídá název produktu surovině z receptu (hladká mouka vs. obecná mouka, moučné vs. obecné brambory, velikost vajec)? Pokud ne, označ jako "ke kontrole", ne jako chybu ceny.
   - **Aktuálnost**: je akce k dnešnímu datu stále platná (`until` ≥ dnes)? Jinak "propadlá".
   - **Přepočet jednotek**: u surovin, kde recept uvádí jiné jednotky (libry, šálky, lžíce), ověř, že převod na g/ks je rozumný a že je v tabulce označen jako odhad.
   - **Skutečná sleva**: `není sleva` a `slabá sleva` označ jako `ke kontrole` a napiš, že jde spíš o marketing. U `nelze ověřit` zkus běžnou cenu zjistit jinde (jedno WebSearch na běžnou cenu produktu, např. na rohlik.cz nebo kosik.cz); když ji nenajdeš, napiš to, nevymýšlej ji. Pozor, „běžně stojí“ je údaj kupi.cz, ne nezávislý důkaz: graf vývoje ceny kupi.cz u většiny produktů hlásí „nedostatek dat“, takže historii cen ověřit nejde. Slevu ber jako orientační, ne jako jistotu. Pokud akční cena stojí hodně pod ostatními obchody na stránce (např. 12,90 vs. 15–17 Kč jinde), je to dobrý doplňkový signál.
   - **Součty**: přepočítej "Celkem za potřebné množství", "Celkem za celá balení" a "Nejlepší jeden obchod" z jednotlivých řádků.
4. Když skript hlásí `NEDOSTUPNÉ` (stránka se nenačetla), zkus to jednou znovu; pokud to selže, řekni to a nevymýšlej výsledek.

## Výstup

Jedna tabulka, bez surových dat:

```
| Surovina | Cena sedí | Obchod sedí | Platnost sedí | Přepočet sedí | Skutečná sleva | Shoda produktu | Verdikt |
```

Verdikt: `OK` / `ke kontrole` (např. nejasný typ produktu) / `CHYBA` (cena, obchod nebo přepočet nesedí; uveď správnou hodnotu a odkaz). Pod tabulkou řádek o součtech (sedí / nesedí, správná hodnota). Na konci jedna věta, že ceny na kupi.cz se mění a ověření platí k okamžiku kontroly.
