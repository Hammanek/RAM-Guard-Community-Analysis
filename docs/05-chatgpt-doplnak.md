# ChatGPT doplněk: co dělá nad rámec ChatGPT

Doplněk nebyl spuštěn. Tato kapitola vychází z přímého čtení zdrojových souborů obsažených v analyzované instalaci, nikoli z odhadu podle jeho názvu nebo popupu.

## Oprávnění nejsou omezená jen na ChatGPT

Manifest uděluje hostitelské oprávnění `https://*/*` a `http://*/*`. To poskytuje širokou autorizaci vůči HTTP/HTTPS webům, **ale samo o sobě neznamená vložení content scriptu nebo čtení DOM každé stránky**.

Deklarované content scripty jsou pro ChatGPT, **Twitch** a **YouTube**. Dynamické vkládání skriptů nalezené ve zdroji má navíc URL kontroly ChatGPT. Popup současně nabízí i Kick.

Zdroj obsahuje větší množství kódu pro Kick, ale **aktivní injekce** tohoto kódu nebyla nalezena v tomto konkrétním balíčku pro Kick. Přítomnost funkce v souboru tedy není důkaz její aktivace touto instalací.

## Globální karty, navigace a další privátní metadata

Background načítá **všechny karty** včetně URL a titulků. Z hlavních navigací napříč weby ukládá **originy navigací** pro statistiky načítání. Jde o skutečnou práci s historií procházení, nikoli jen o ChatGPT DOM.

Doplněk také:

- inventarizuje ostatní doplňky, názvy, verze a jejich oprávnění přes `management`,
- sleduje probíhající stahování a používá jejich stav k ochraně rozpracované práce,
- nastavuje pravidla **declarativeNetRequest** pro vestavěné a uživatelem zadané blokované domény,
- obsahuje handler umožňující deaktivaci dalšího doplňku; konkrétní odesílatel této akce nebyl v prohledaném balíčku nalezen.

## Automatické discard/freeze karet

Podle pravidel může doplněk neaktivní karty zmrazit nebo zahodit (discard/freeze). Kód obsahuje ochranu aktivních a připnutých karet, karet se zvukem, kamerou/mikrofonem, stahováním, streamem a řady důkazů rozpracované práce.

Posledních pět skutečně uvolněných karet ukládá s plnou URL do `storage.session` s TTL **20 minut**. Tyto mechanismy mají ochranná pravidla, ale mění stav karet i mimo ChatGPT. Uživatel by je proto neměl podceňovat podle názvu doplňku.

## Native Messaging s desktopovým EXE

Doplněk otevírá host `com.ramguard.bridge`, sdílí jeden port a po **90 sekund** nečinnosti jej zavírá. Port se otevírá při startu a pravidelných heartbeatcích.

Pozorované typy zpráv:

| Zpráva | Co zdroj skutečně posílá |
|---|---|
| `browser-controller` | **agregovaný stav** paměti/predikce, rychlost přepínání a načítání karet, stabilitu streamu, počet stahování, příznaky práce a agregované výsledky prewarm/freeze |
| `chrome-tuner-status` | samotný typ stavové zprávy; nalezená cesta výslovně odmítá spuštění `chrome-tuner-start` |
| `security-report` | stav blockeru, agregované počty rizikových doplňků a poslední události; u relevantní blokované navigace i hostname |

V `browser-controller` zprávě nebyly nalezeny plné URL, obsah chatu, cookies nebo tokeny. To nevylučuje další typy událostí ani práci EXE s přijatými údaji; zdroje doplňku samy o sobě nevypovídají o následném zpracování v desktopové komponentě.

## Automatické pokračování ChatGPT

Automatické pokračování je **opt-in pro konkrétní chat**, ale povolený stav se ukládá a background dříve povolené chaty pravidelně probouzí.

Doplněk umí:

- vložit „Pokračuj…“ do editoru a simulovat jedno kliknutí na Send,
- dodržet minimálně **45 sekund** mezi automatickými odesláními,
- klikat Continue/Retry a přepínat povolené chaty,
- při handoffu odeslat **shrnutí konverzace** do nové ChatGPT zprávy a uložit potvrzený souhrn lokálně.

Nastavení tak může způsobit, že doplněk opakovaně vkládá text do ChatGPT místo uživatele. Nejedná se o skrytou teorii: je to konkrétní automatizace přítomná ve zdroji.

## Lokální index a schránka

Opt-in lokální index ukládá titulek, cestu a až **22 000 znaků** posledních načtených zpráv z maximálně **32 chatů**. Index a experimentální režimy jsou ve **výchozím stavu** vypnuté.

Ruční nouzová záloha po kliknutí kopíruje posledních deset načtených zpráv, maximálně 16 000 znaků, do systémové **schránky**. Import čte schránku také jen po kliknutí a očekává text s očekávanou hlavičkou. Data systémové schránky už potenciálně sdílí prostor s ostatními desktopovými aplikacemi, nejen prohlížečem.

## Prewarm a formuláře

Prewarm je ve **výchozím stavu zapnutý**. Doplněk automaticky vytváří `dns-prefetch`/`preconnect` pro externí origin odkazu a dříve často navštívený origin. Jde o DNS/TCP/TLS přípravu síťového spojení; nebyl tam vložen obsah chatu, formulář nebo token.

U kontroly formulářů používá kód pouze neprázdnou délku. Do backgroundu posílá `formDirty`/`fileTransfer` jako **pouze boolean**, nikoli hodnotu citlivého inputu.

## Co v prohledaných zdrojích nebylo nalezeno

V přímém zdrojovém textu nebyly nalezeny `fetch`, XHR, WebSocket, `sendBeacon`, vzdáleně spouštěný kód, cookies API ani čtení autentizačních tokenů. Nebylo nalezeno ani skryté odesílání hesel na samostatný vzdálený server.

To je **negativní nález v prohledaných zdrojích**, nikoli absolutní garance všeho chování. Neznamená to zároveň, že doplněk zůstává bez datových toků: používá lokální storage a systémovou schránku, sdílí metadata s EXE a může odesílat pokyny a shrnutí přímo do ChatGPT. Dopady těchto konkrétních toků je potřeba posuzovat odděleně.
