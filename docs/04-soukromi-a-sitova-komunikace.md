# Soukromí a síťová komunikace

Tato kapitola popisuje staticky zjištěné datové toky. Neobsahuje měření provozu ani důkaz, zda uživatel jednotlivé volby spustil. **Jméno citlivého souboru nebo nastavení není samo o sobě důkazem jeho čtení, změny nebo odeslání.**

## Cookies, přihlášení a obnovené relace

Runtime uvádí například `cookies.sqlite`, `logins.json`, `key4.db` a soubory obnovených relací. V analyzované cestě session shieldu jsou tyto soubory použity jako seznam prostředků Windows Restart Manageru:

1. Program sestaví seznam cest v profilech prohlížečů.
2. Přes `RmRegisterResources` je zaregistruje v relaci Restart Manageru.
3. Přes `RmGetList` získá informace o procesech/PID, které soubory drží otevřené.

Analyzovaná cesta tedy **neotevírá obsah databází přihlášení za účelem jeho čtení nebo odesílání**. Odpovídá detekci „kdo sáhl na relaci“, nikoli mechanismu „přečti a ukradni hesla“. Tento závěr je omezen popsanou cestou; neproměňuje se v garanci chování všech ostatních částí programu.

## Windows Defender a další bezpečnostní nastavení

Binárka obsahuje mimo jiné `DisableAntiSpyware`, `DisableRealtimeMonitoring`, Defender exclusions a `ExtensionInstallForcelist`. V relevantním pseudokódu byly hodnoty otevírány, čteny a enumerovány pro stav kontroly.

**Nebylo potvrzeno vypínání Windows Defenderu.** Přítomnost obecných registry-set rutin nebo položky v registru samo o sobě není důkazem jejich použití proti zabezpečení. Stejně tak by bylo nepřesné tvrdit, že program nikdy nemění žádné nastavení: instalace a vlastní konfigurace záznamy vytvářejí a jiné volby mohou mít samostatné chování.

## HOSTS, proxy a certifikační autorita

Kód obsahuje předpřipravený a uživatelsky rozšiřitelný HOSTS seznam, zálohu souboru a možnost blokovat domény přes `0.0.0.0`. Obsahuje také návrhy domén dodávané AI a ochranu řady kritických služeb.

V nastavení se dále objevuje:

- loopback `127.0.0.1:8877`,
- text `RAM Guard CA`,
- Chromium a Firefox proxy preference,
- zmínky o použití `certutil.exe`,

které naznačují pokročilejší režim blokování než pouhý zápis do HOSTS. Vrstva proxy s vlastní CA by měla být posuzována jako privilegovaná operace. **Její výchozí aktivace nebyla prokázána**, stejně jako výchozí stav všech dostupných režimů.

## GitHub updater

Updater používá `https://api.github.com/repos/…`, přečte metadata release, stáhne Setup i `SHA256SUMS.txt` a kontroluje velikost a PE hlavičku souboru. Přes BCrypt spočítá a porovná SHA-256 se získaným kontrolním součtem. Po úspěchu může spustit nový instalátor přes `runas --silent`.

Uznání integrity kontroly je důležité: program **se skutečně snaží** ověřit stažený soubor. Zároveň ale při této analýzy Setup, runtime ani UI neměly Authenticode podpis. Kontrola hashovaného obsahu a důvěra v identitu vydavatele jsou proto dvě oddělené otázky. Frekvence všech aktualizačních kontrol za skutečného běhu nebyla měřena.

## Kilo AI pro návrhy blokovaných domén

Funkce pro návrhy dalších adblock domén odesílá:

- na host `ai-gateway.kilo.ai`,
- `POST /api/v1/chat/completions`,
- s modelem `upstage/solar-mini-4-5-free`,
- s parametrem `temperature` **0,2**,
- s parametrem `max_tokens` **900**,
- s HTTP timeouty 10/15/45/30 sekund a omezením odpovědi.

Statická instrukce požaduje 10–12 reálných hostitelů reklam, trackerů a telemetrie. **Dynamická část promptu nebyla plně rekonstruována**, takže neříkáme, že se AI posílá vždy výhradně jeden fixní text. Nebyl zde nalezen důkaz, že by se touto cestou odesílal obsah ChatGPT chatů nebo uložená hesla.

## Doplněk a další komunikace

Doplněk nevyužívá v prohledaném zdroji přímé `fetch`, XHR, WebSocket nebo `sendBeacon` jako skrytý backend. Posílá však stav do EXE přes Native Messaging a může vytvářet `dns-prefetch`/`preconnect` pro externí a dříve navštívené originy. To je síťová aktivita, nikoli automatický důkaz přenosu obsahu chatu.

## Co lze říci bez přehánění

V analyzovaných cestách nebyl nalezen mechanismus odesílání uložených hesel, autentizačních cookies nebo obsahu ChatGPT na samostatný vzdálený server. **Toto je statický a rozsahem omezený negativní nález, nikoli všeobecný důkaz neškodnosti.** Runtime, GitHub, Kilo Gateway, prewarm, ChatGPT a schránka jsou zároveň důkazem, že program nelze popisovat jako absolutně vše řešící čistě lokálně.
