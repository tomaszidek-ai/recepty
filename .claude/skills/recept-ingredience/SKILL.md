---
name: recept-ingredience
description: Najde na internetu recept na zadané jídlo, vypíše ingredience s množstvím a rovnou k nim dohledá, kde je koupit nejlevněji v aktuálních akcích (kupi.cz). Použij vždy, když uživatel napíše, že má chuť na nějaké jídlo, chce něco uvařit, hledá recept nebo se ptá "z čeho se dělá" / "jak se vaří" konkrétní pokrm (např. "mám chuť na svíčkovou", "jak uvařit guláš"), i když výslovně neřekne "najdi recept" ani nezmíní ceny.
---

# Chuť na jídlo: recept + nejlevnější nákup

Celý postup má stát málo tokenů, proto: jedno hledání, jedna načtená stránka, jeden běh skriptu na ceny a jeden na ověření cen. Neprocházej weby po částech, když to zvládne skript.

## 1. Recept

1. Vágní zadání ("něco z kuřete") zpřesni nabídkou 2–3 jídel; jasný název rovnou řeš.
2. Jedním WebSearch (česky, `<jídlo> recept`) vyber nejlepší výsledek (české zdroje: mojerecepty.cz, recepty.cz, apetitonline.cz, kucharka.cz).
3. Načti jedinou stránku s receptem (WebFetch) s požadavkem vrátit jen porce, čas, ingredience a postup v 5–8 krocích. Další recept načítej, jen když první selže.
4. Ingredience čti ze stránky, ne z paměti, a nepřepočítávej je.

## 2. Ceny

Sestav JSON ingrediencí a pošli ho skriptu ze skillu `nejlevnejsi-ingredience` (cesta `../nejlevnejsi-ingredience/scripts/kupi.py`, spouštěj `python3 -I`). Návod na tvar vstupu a pravidla pro výběr hledaných výrazů je v [../nejlevnejsi-ingredience/SKILL.md](../nejlevnejsi-ingredience/SKILL.md); přečti ho, až když skript poprvé používáš. Sůl, vodu, olej a základní koření vynech.

## 3. Ověření cen (automaticky, před výstupem)

Jakmile máš ceny ze skriptu, spusť skill `overeni-cen` (`../overeni-cen/SKILL.md`, skript `../overeni-cen/scripts/overit.py`) na řádky, které chceš ukázat. Opravuj podle něj: řádek s verdiktem `CHYBA` oprav správnou hodnotou (nebo ho vyřaď), `ke kontrole` nech v tabulce a označ. Součty přepočítej až po opravách. Do výstupu přidej jeden řádek: `Ověření cen: X z Y řádků OK, ...` (a co bylo opraveno nebo ke kontrole). Surový výstup ověření nepřepisuj.

## 4. Výstup (jedna tabulka, bez opakování surových dat)

```
# <Jídlo> (<porce> porce, <čas>) – zdroj: <web> <URL>

| Surovina | Množství | Nejlevnější nabídka | Obchod | Cena (potřeba / balení) | Akce do |
|---|---|---|---|---|---|

Ověření cen: <X z Y řádků OK; opravy/poznámky>
Celkem: <X> Kč za potřebné množství, <Y> Kč při koupi celých balení. Nejlepší jeden obchod: <obchod> (<Z> Kč).
Bez akce / nenalezeno: ...
## Postup
1. ...
```

Ceny jsou orientační (akce se mění po týdnech a liší se podle prodejny); řekni to jednou. Na konci nabídni přepočet porcí, export do CSV nebo prohledání akcniceny.cz a letakomat.cz pro chybějící suroviny.
