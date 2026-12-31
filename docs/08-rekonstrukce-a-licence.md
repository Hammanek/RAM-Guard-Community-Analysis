# Proč z toho není připravená veřejná rekonstrukce ani nová kompilace

## Pseudokód není zdrojový projekt

Ghidra vytvořila velmi užitečný analytický podklad, ale její pseudokód **není připravený ke kompilaci** funkčního celku. Cesty s koncovkou `.c` neznamenají kompletní standardní zdrojové C projekt.

V analyzovaném runtime jsou například:

- názvy funkcí odvozené z adres místo původních symbolů,
- parametry jako `undefined8` a nejisté datové typy,
- absolutní odkazy na kód a data,
- chybějící Rust struktury, moduly, traity, ownership a generika,
- odkazy na původní PDB, ale žádné dostupné původní ladící informace.

Chybí také původní `Cargo.toml`, `Cargo.lock`, nastavení feature flagů a úplný graf závislostí. Nalezený rustc fingerprint není náhrada build pravidel. Výsledkem přímého spojení pseudokódu by nebyl deklarovaný funkční Rust/C Cargo projekt.

Přesně stanovený rozsah přesto pomáhá: instalátor 1 107 zapsaných pseudokódů a runtime 1 780. `0 selhání` u instalátoru znamená vygenerování pseudokódu, nikoli validní sestavení. U runtime 14 dalších položek selhalo. **Rune UI s 30 418 432 B nebylo dekompilováno vůbec**, takže chybí podstatná část aplikace, ne jen pár detailů.

## Co by obnášela skutečná rekonstrukce

Jednotlivé algoritmy lze ručně přepsat. Funkční celek by ale vyžadoval:

1. doplnit typy, datové struktury, vazby a funkční signatury,
2. nahradit absolutní adresy stabilními symboly,
3. rekonstruovat UI runtime i build konfiguraci,
4. ověřit každou akci proti původnímu chování v izolovaném běhu,
5. řešit systémové akce a rizika po spuštění, ne jen úspěšný překlad.

To je nový vývoj a ověřovací projekt, nikoli jednoduchý příkaz `cargo build` nebo `cl *.c`. Prezentovat ho jako obnovený původní zdroj by bylo zavádějící.

## Licence a veřejná distribuce

Upstream při analýze neobsahoval obvyklé soubory `LICENSE`, `LICENCE`, `COPYING` ani `NOTICE`. Veřejně dostupná binárka ani zdroj doplňku sám o sobě neposkytuje jednoznačnou licenci na distribuci původního či dekompilovaného kódu.

Před publikací odvozeného kódu, upravené aplikace nebo původních assetů je nutné oslovit **autora projektu** a vyjasnit práva s držitelem práv. Nejlepší podklad pro funkční rekonstrukci by bylo poskytnutí původních zdrojů/build skriptů. Tato poznámka není individuální právní poradenství, ale záměrná hranice tohoto dokumentačního repo.

Repo proto neobsahuje:

- původní instalátor, runtime nebo UI,
- dekompilované funkce ani jejich úryvky,
- původní JavaScript, CSS, HTML nebo assety doplňku,
- cizí loga, snímky nebo původní distribuované balíčky.

## Licence tohoto dokumentačního projektu

Nové vlastní texty a validační skripty vytvořili **Přispěvatelé projektu RAM-Guard-Community-Analysis** a jsou licencovány pod **CC BY 4.0**.

Tato licence se vztahuje **pouze na nový vlastní obsah** tohoto dokumentačního repozitáře. Neposkytuje žádná práva k původnímu RAM Guardu, jeho kódu, jménu, binárkám nebo jiným materiálům třetích stran.

Možná samostatná cesta je clean-room reimplementation s vlastním názvem a od začátku otevřeným zdrojem. Ta by ale byla **jiná aplikace**, nikoli veřejná rekonstrukce RAM Guardu, a zasloužila by si vlastní návrh, bezpečnostní model a testy.
