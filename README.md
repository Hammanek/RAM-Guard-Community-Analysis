# RAM Guard Community Analysis

> **Neoficiální, nezávislá statická analýza RAM Guardu v14.5.237.** Cílem je veřejně a srozumitelně popsat, co program skutečně obsahuje a dělá. Nejsme autor ani distributor původní aplikace a toto není její fork.

## Stručně pro uživatele

RAM Guard není jen jednoduchý ukazatel paměti. Jde o privilegovanou systémovou sadu pro paměť, procesy, prohlížeče a automatizaci.

- **Paměť:** používá skutečný `EmptyWorkingSet`, měří pracovní sadu **před a po** a rozdíl vykazuje jako „uvolněno“. Není to důkaz trvalé dostupné RAM ani zrychlení systému.
- **Práva a běh:** instalátor má `requireAdministrator`, zapisuje autostart s `--backgroundshort` a spouští runtime na pozadí. Runtime má `asInvoker`.
- **Distribuce:** analyzovaný Setup, runtime i UI jsou **NotSigned**. SHA-256 odpovídá release, ale hash nepotvrzuje identitu vydavatele.
- **Síť:** GitHub updater, Kilo AI pro návrhy HOSTS domén a prewarm doplňku ukazují, že slogan „100 % lokálně“ není doslovně pravdivý.
- **Soukromí:** zmiňované cookies a login soubory jsou v analyzované ochraně použity přes Restart Manager k detekci držících procesů/PID. Nejde o důkaz čtení uložených hesel. Vypnutí Defenderu nebylo potvrzeno.
- **Doplněk:** nepracuje pouze s ChatGPT. Řeší karty a originy napříč weby, Twitch/YouTube, Native Messaging, inventář dalších doplňků, stahování, discard/freeze a automatické pokračování.
- **Automatizace:** opt-in ChatGPT pokračování může opakovaně odesílat text a shrnutí konverzace. Další lokální index a ruční záloha do schránky mohou obsahovat části zpráv.

**V analyzovaných cestách nebyl nalezen mechanismus odesílání uložených hesel, autentizačních cookies nebo obsahu ChatGPT na samostatný vzdálený server. Tento negativní nález platí pouze v omezeném statickém rozsahu a **není důkaz neškodnosti**.**

## Základní schéma datových toků

```text
GitHub release ──> admin instalátor ──> runtime + UI + doplněk + autostart
                                          │
UI <────────────── lokální HTTP IPC ──────┤
                                          │
Doplněk <───────── Native Messaging ──────┤
                                          │
        ┌─────────────────────────────────┼─────────────────────────┐
        │                                 │                         │
Windows procesy/registry/profilů    GitHub updater            Kilo AI – návrhy HOSTS domén; aktivace za běhu neověřena
working-set trim/detekce            stahování + SHA-256        návrhy HOSTS domén

Doplněk: karty/navigace/storage/ChatGPT/schránka/prewarm
```

Šipky ukazují strukturu **v kódu nalezené komunikace**, nikoli potvrzení, že se vše aktivovalo při naší analýze.

## Dokumentace

| Kapitola | Co se dočtete |
|---|---|
| [01 – Co program dělá](docs/01-co-program-dela.md) | Architektura, skutečné funkce a souvislosti |
| [02 – Instalace a běh na pozadí](docs/02-instalace-a-beh-na-pozadi.md) | Práva, autostart, podpisy a neprozkoumaná odinstalace |
| [03 – Paměť a procesy](docs/03-pamet-a-procesy.md) | Přesný reclaim mechanismus a jeho uživatelská omezení |
| [04 – Soukromí a síťová komunikace](docs/04-soukromi-a-sitova-komunikace.md) | Restart Manager, Defender, proxy/CA, updater a Kilo AI |
| [05 – ChatGPT doplněk](docs/05-chatgpt-doplnak.md) | Oprávnění, karty, Native Messaging, automatizace a data |
| [06 – Tvrzení versus pozorování](docs/06-tvrzeni-vs-pozorovani.md) | Tabulka marketingových zkracek, důkazů a mezí |
| [07 – Metodika a meze](docs/07-metodika-a-meze.md) | Postup, dekompilační rozsah a co nebylo ověřeno |
| [08 – Rekonstrukce a licence](docs/08-rekonstrukce-a-licence.md) | Proč výstup nelze přímo zkompilovat a proč repozitář neobsahuje cizí kód |

Verze, velikosti, SHA-256 a dekompilační počty jsou strukturovaně v [release evidence](evidence/release-v14.5.237.json).

## Co tento projekt obsahuje a neobsahuje

Obsahuje pouze novou vlastní dokumentaci, veřejnou identitu release a validační skripty. **Neobsahuje původní binárky, dekompilované zdroje, původní JS/CSS/HTML nebo assety.**

Nový vlastní obsah je pod **CC BY 4.0** a jeho atribuce zní **„Přispěvatelé projektu RAM-Guard-Community-Analysis“**. Práva třetích stran a další meze vysvětlují soubory [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) a kapitola o rekonstrukci.

## Ověření

Pokud máte lokálně Python 3.12, příkazy používají jen standardní knihovnu:

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.12 tools/validate_repo.py .
```

Kontrola zahrnuje relativní Markdown odkazy a fragmenty, JSON syntaxi, identitu release, klíčové meze důkazů a nepřítomnost zakázaných artefaktů a lokálních cest.
