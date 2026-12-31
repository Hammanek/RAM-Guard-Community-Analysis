# Metodika a meze analýzy

## Identita analyzované verze

Předmět je **RAM Guard v14.5.237**, získaný z veřejného GitHub release. Den analýzy je **31. 12. 2026**. Upstream dokumentační HEAD byl `98264ad`. Upstream strom i jeho dostupná zobrazená historie obsahovaly dokumentaci a obrázky, nikoli úplný zdrojový projekt desktopové aplikace.

Přesné názvy, velikosti a SHA-256 tří hlavních EXE artefaktů jsou v [release evidence](../evidence/release-v14.5.237.json). Hash Setup odpovídá `SHA256SUMS.txt` z release a hash runtime/UI hodnotám publikovaným v upstream `CHANGELOG.md`.

## Průběh

1. **Oficiální release** byl stažen odděleně od klonu upstream repozitáře a znovu zhashován.
2. **PE struktura a prostředky** byly čteny staticky. Vlastní prostředky `RGC1` mají v hlavičce verzi/algoritmus, velikost a CRC32; zbytek je komprimovaný proud **LZMS**.
3. **Obsah se rozbalil bez spuštění Setupu** přes systémové Windows Compression API. Výstupy prošly kontrolou CRC32 a SHA-256 podle očekávaných publikovaných hodnot.
4. **Importy, registry, soubory a řetězce** posloužily k výběru konkrétních cest v kódu. Text nebo import nebyl automaticky považován za provedenou operaci.
5. **Instalátor i Rust runtime** byly analyzovány pomocí REA/Ghidra. Závěry citují pouze identifikátory funkcí a chování, nikoli publikovaný pseudokód.
6. **ChatGPT doplněk** byl zkontrolován přímým čtením jeho zdrojových souborů. JavaScript nebyl spouštěn a dynamická analýza DOM nebyla provedena.
7. **Windows API** s nejasným významem bylo porovnáno s oficiální Microsoft dokumentací, zejména u `EmptyWorkingSet` a Restart Manageru.

## Skutečný rozsah dekompilace

| Cíl | Vybráno | Zapsaný pseudokód | Externí | Selhání |
|---|---:|---:|---:|---:|
| Instalátor | 1 341 | 1 107 | 234 | 0 selhání |
| Rust runtime | 2 081 | 1 780 | 287 | 14 selhání |

Toto je rozsah vygenerovaného pseudokódu, **není původní zdrojový kód ani automaticky rekonstruovatelný build**. Rune UI o velikosti 30 418 432 B nebylo dekompilováno. Runtime měl odkazy na PDB, ale původní ladící symboly a typy nebyly dostupné. Absence úplného dependency/build grafu je jedním z důvodů, proč nelze slíbit funkční rekompilaci.

## Co nebylo provedeno

- **Nebyl spuštěn žádný instalátor, runtime, UI ani doplněk** nebo jejich část.
- Nebyl zachycen skutečný síťový provoz, HTTP obsah závislý na volbách uživatele ani systémové změny v čase.
- Nebyla provedena A/B měření výkonu, RAM, page faultů, stability karet, instalace nebo odinstalace.
- Nebyl použit **žádný antivirový verdikt** a žádná cílová binárka **nebyla nahrána** na externí analytickou službu.
- Nebyl obnoven každý volající kontext `TerminateProcess`, celý dynamický obsah AI promptu, kompletní build/dependency graf nebo výchozí aktivace všech funkcí.
- Nebyl prokázán úplný úklid po odinstalaci. Ten se v textu vyskytuje pouze jako neprozkoumaná oblast.

## Jak vznikaly závěry

Obsah je označen podle typu důkazu:

- **Pozorování:** vidět v binárních tabulkách, zdrojových skriptech nebo analyzované funkci.
- **Odvozený závěr:** přímá kombinace více pozorovaných faktů, například dopad working-set trimu na interpretaci „uvolněno“.
- **Neznámé:** výchozí stav, runtime akce, dynamický obsah nebo nezmapovaná cesta.
- **Negativní nález:** něco nebylo nalezeno v prohledaných zdrojích nebo konkrétní cestě.

**Negativní nález není prokázaná absence.** Stejně tak přítomnost názvu citlivého nastavení není důkaz jeho zneužití a dekompilovaná funkce není důkaz jejího vykonání při používání.

## Kontrola tohoto veřejného repo

Repozitář má vlastní standard-library validátor v Pythonu. Kontroluje relativní Markdown odkazy a fragmenty, JSON syntaxi, nepovolené distribuované artefakty a lokální cesty. Integrační testy ověřují identitu release a důležité meze tvrzení uvedené v dokumentaci.

Pracovní SDD plány, lokální dekompilace a původní artefakty nejsou součástí veřejného stromu. Licence CC BY 4.0 se vztahuje jen na nový vlastní obsah tohoto dokumentačního projektu.
