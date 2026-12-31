# Tvrzení versus pozorované chování

Cílem není hledat za každou cenu rozpor. Cílem je oddělit marketingové zkratky od toho, co lze dokázat z verze `v14.5.237`, a uvést meze každého závěru.

## Přehled

| Téma/tvrzení | Pozorování v analyzovaných cestách | Meze a výklad |
|---|---|---|
| **„100 % lokálně“** | GitHub updater, Kilo AI návrhy HOSTS a prewarm externích originů jsou skutečné síťové aktivity. | Doslovná absence síťové komunikace neplatí. Nebyla nalezena skrytá exfiltrace citlivých dat, ale program nebyl spuštěn ani sledován v síti. |
| **„Jen lokální správa RAM“** | Program má autostart, monitor procesů a profilů, HOSTS/proxy, doplňky, Native Messaging a aktualizace. | Jde o širší systémovou sadu, nikoli jen paměťový ukazatel. To samo o sobě není důkaz škodlivosti. |
| **„Pouze ChatGPT“** | Doplněk pracuje s kartami a navigacemi napříč weby, obsahuje Twitch/YouTube, inventář doplňků, DNR a stahování. | Hostitelské oprávnění všech webů navíc není totéž jako čtení DOM všech webů; aktivní cesty je nutné rozlišovat. |
| **„Žádné zásahy do profilů“** | Kód zná profilové cesty, relace, preference, proxy/CA a rozšíření. | Řada operací je čtení nebo detekce stavu. Statika neprokazuje výchozí aktivaci všech změn, ale tvrzení je příliš obecné. |
| **„Optimalizace RAM“** | Existují volání `EmptyWorkingSet`, měření před a po a sčítání rozdílu. | Technická operace je reálná. Trvalé uvolnění dat nebo zrychlení systému prokázáno není. |
| **„Session shield čte citlivé soubory“** | Restart Manager mapuje procesy/PID držící cookies, logins a session soubory. | V analyzované cestě nejde o čtení obsahu login databází. Jiné cesty se touto kontrolou automaticky nevylučují. |
| **„RAM Guard vypíná Defender“** | Relevantní cesta čte a enumeruje Defender stav a exclusions. | Vypnutí Defenderu nebylo potvrzeno. Obecná přítomnost názvů v binárce není důkaz změny hodnot. |
| **„Doplněk nic neposílá pryč“** | Stav odchází do EXE přes Native Messaging, souhrny/výstupy do ChatGPT, ruční záloha do schránky a prewarm externích originů. | Přímý skrytý backend v JavaScriptu nebyl nalezen. Datové toky ale nejsou omezené pouze na režijní vypočty v prohlížeči. |
| **„Po aktualizaci proběhne bezpečný podpisový upgrade“** | Updater kontroluje PE a SHA-256 před `runas --silent`. | Kontrola hash je reálná. Authenticode podpis však u tří analyzovaných EXE není; identita vydavatele není touto analýzou potvrzena. |

## Jak číst negativní nálezy

Ve zvoleném rozsahu statické analýzy nebyl nalezen mechanismus odesílání uložených hesel, autentizačních cookies nebo obsahu ChatGPT na samostatný vzdálený server. To **není všeobecný závěr o neškodnosti**.

Stejně tak:

- pokud něco v analyzovaných cestách chybí, znamená to „nenalezeno v tomto rozsahu“, ne „neexistuje to“,
- řetězec jako `cookie`, `Defender` nebo `token` není důkaz škodlivého použití,
- úspěšná dekompilace funkcí není důkaz jejich skutečného vykonání při používání,
- „nebyl spuštěn“ žádný instalátor, runtime, UI ani doplněk, takže nebyl sledován skutečný provoz a výchozí volby,
- chybějící dynamická evidence je neznámá, ne automaticky pozitivní ani negativní hodnocení.

## Praktická interpretace

Nejpřesnější je popsat RAM Guard jako **privilegovanou systémovou utilitu správy paměti, prohlížečů a automatizace**, nikoli jako jednoznačně jen „paměťový čistič“. Uživatel by před instalací měl posuzovat přístup k systému, význam autostartu, podpis distribuce, budoucí aktualizace, nastavení proxy/CA a rozsah doplňku — nikoli pouze vzhled ovládacího panelu.
