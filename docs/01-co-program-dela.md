# Co RAM Guard skutečně dělá

## Rozsah přehledu

Tato kapitola vychází z **statické analýzy verze v14.5.237**. Nebyl spuštěn instalátor, runtime, grafické rozhraní ani doplněk. Přítomnost funkce v kódu neznamená, že byla při naší analýze také sledována za běhu nebo že je ve výchozím nastavení aktivní.

## Hlavní části

- **Instalátor** obsahuje vlastní zabalené PE prostředky `RGC1`. Ty jsou podle ověřeného formátu komprimované algoritmem LZMS.
- **Rust runtime** hlídá procesy, pracovní sadu paměti a nastavení aplikace. Ukazuje to, že jde o skutečný systémový démon, nikoli jen kosmetický přehled.
- **Rune UI** je samostatná nativní aplikace pro ovládání démona. Komunikace používá lokální HTTP IPC.
- **Doplněk** spojuje prohlížeč s runtime přes Native Messaging. Doplněk doprovázející ChatGPT má navíc vlastní rozsáhlé úpravy stránek a karet.

## Práce s pamětí a procesy

Runtime volá `EmptyWorkingSet` a měří pracovní sadu před a po této operaci. Díky tomu technicky dokáže snížit množství stránek aktuálně přiřazených k pracovní sadě procesu. Pro marketingové „uvolnění RAM“ je to důležitý rozdíl: working set není totéž jako trvalé vymazání všech dat a operace nezaručuje vyšší výkon. Podrobnosti řeší kapitola **03 – Paměť a procesy**.

Kromě měření existuje kód pro výběr procesů, jejich otevírání s potřebnými právy, spouštění procesů a `TerminateProcess`. Samotný import nebo přítomnost obecné funkce ale nedokazuje, že během běžné optimalizace zabíjí prohlížeče.

## Ochrana profilů a relací

Runtime obsahuje cesty k souborům cookies, přihlášení a obnoveným relacím. V analyzované ochraně se tyto cesty registrují přes Windows **Restart Manager** a následně se zjišťuje, které procesy soubory drží otevřené. To slouží k detekci podezřelého přístupu jiného procesu; nejde o důkaz čtení obsahu databází hesel.

Podobně je potřeba oddělovat kontrolu stavu od změny nastavení. Názvy Defenderských politik a vynucených doplňků v binárce samy o sobě nepotvrzují jejich přepisování. Podrobnosti a meze důkazů jsou v kapitole **04 – Soukromí a síťová komunikace**.

## Blokování a úpravy

Kód obsahuje předpřipravený HOSTS seznam, vlastní pravidla, zálohu a podporu proxy na loopbacku s označením `RAM Guard CA`. Nacházejí se tam i Firefox a Chromium preference týkající se telemetrie, doplňků, proxy a dalších nastavení. Funkce **adblock** a proxy mají větší dopad než pouhá správa paměti; jejich výchozí aktivace tímto statickým průchodem nebyla prokázána.

## Aktualizace a AI

Updater používá GitHub API, stahuje nový instalátor a kontrolní součet, porovnává SHA-256 a po úspěchu umí spustit nový Setup přes `runas --silent`. Samostatná AI funkce pro návrhy dalších HOSTS domén používá **Kilo Gateway** (`ai-gateway.kilo.ai`) a endpoint `/api/v1/chat/completions`. Program proto není striktně „100 % lokální“, pokud se tím rozumí absence veškeré externí komunikace.

## Doplněk není jen ChatGPT panel

Doplněk obsahuje automatické pokračování a optimalizace ChatGPT, ale také čte karty a titulky napříč prohlížečem, sleduje navigace, pracuje s Twitch/YouTube a komunikuje s EXE. Detaily včetně uložených URL a automatického discard/freeze režimu jsou v kapitole **05 – ChatGPT doplněk**.

## Pro hlavní systém je to nástroj s vysokou důvěrou

Administrátorská instalace, autostart, proxy/CA schopnosti, ukončování a spouštění procesů, updater a široká oprávnění doplňku znamenají, že bezpečnost závisí i na důvěře v distribuci a nastavení. Zjištěná funkčnost není důkaz škodlivosti, ale ani důvod považovat program za jednoduchého pasivního čističe.
