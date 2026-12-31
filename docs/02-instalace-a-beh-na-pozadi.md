# Instalace a běh na pozadí

Administrátorská instalace, autostart a registrace prohlížečového mostu patří mezi skutečně pozorované funkce instalátoru. Tato kapitola odděluje prokázané operace od těch, které jsme neprověřovali za běhu.

## Vyžadovaná práva a podpisy

Instalátor má v manifestu `requireAdministrator`. Runtime má odlišný manifest `asInvoker`; instalace tedy sama o sobě neimplikuje, že každá operace runtime trvale běží se stejným typem tokenu.

Instalátor, runtime i UI z verze `v14.5.237` vrací při kontrole Authenticode stav **NotSigned**. Shoda SHA-256 s release potvrzuje integritu stažené kopie, ale neidentitu vydavatele ani bezpečnost programu.

## Kam se instalace zapisuje

Pozorované cesty a názvy odpovídají `%ProgramFiles%\RAM Guard` (systémová složka **Program Files**) a podadresářům:

- `Runtime`
- `ChromeExtension`
- `FirefoxExtension`

Instalátor obsahuje podporu pro verzování runtime, předchozí verze, dočasné odinstalační žurnály a odstraňování starých souborů. Samotné názvy těchto mechanismů nejsou důkazem jejich úspěšného výsledku v každé instalaci.

## Automatické spouštění

Staticky analyzovaný kód vytvoří hodnotu `RAM Guard` v uživatelské větvi:

`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`

Příkaz obsahuje argument `--backgroundshort`. Po instalaci volí kód také spuštění runtime se skrytým oknem. Program tedy není navržen pouze jako aplikace, kterou uživatel pokaždé spustí ručně. Skutečný průběh konkrétní instalace nebyl měřen.

## Native Messaging

Instalace vytváří konfigurace a uživatelské registry záznamy pro Native Messaging hosta `com.ramguard.bridge`, konkrétně cesty pod:

- `Software\Mozilla\NativeMessagingHosts`
- `Software\Google\Chrome\NativeMessagingHosts`

Tento most umožňuje podporovaným rozšířením vyměňovat si zprávy s lokálním procesem. Neznamená to, že instalátor sám o sobě vynutí instalaci všech doplňků do prohlížeče.

## Odinstalace: neprozkoumaná oblast

Instalátor zapisuje informace potřebné k odinstalaci, včetně příkazu a souvisejících metadat. **Samotný průběh ani úplnost odinstalace nebyly prozkoumány.** Proto zde netvrdíme, že po odinstalaci bude nutně:

- ukončen runtime a zastaven démon,
- odstraněn autostart,
- zrušena Native Messaging registrace,
- obnoven HOSTS, proxy nebo konfigurace s `RAM Guard CA`,
- vymazáno uživatelské nastavení, doplňky a všechna data.

Tyto body je nutné testovat odděleně v izolovaném systému. Případná absence takového testu nesmí být čtena ani jako důkaz nepořádku po odinstalaci.
