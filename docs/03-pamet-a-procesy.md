# Paměť a procesy

## Co program mění jako „uvolnění RAM“

Analyzovaná reclaim cesta používá skutečný Windows mechanismus. Nejde jen o změnu čísla v grafickém rozhraní bez systémové operace, ale ani o důkaz trvale většího množství použitelné paměti.

Pozorovaný postup:

1. Runtime otevře vybraný proces přes `OpenProcess(0x1100)`, tedy s právy `PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_SET_QUOTA`.
2. Před akcí načte stav přes `GetProcessMemoryInfo`.
3. Pro daný proces zavolá `EmptyWorkingSet`.
4. Znovu změří pracovní sadu před a po operaci a kladný rozdíl přičte do statistiky jako **„uvolněno“**.
5. Po dokončení dávky volá `EmptyWorkingSet` také na `GetCurrentProcess`, tedy na vlastní proces. To odpovídá deklarované sebe-optimalizaci.

Další reclaim větev zkouší před akcí ochranné podmínky a stav procesu, včetně vztahu k oknu v popředí. Kompletní živý důkaz chování všech těchto podmínek není součástí statické analýzy. Tato kapitola se omezuje na to, co je v analyzované cestě skutečně naprogramováno.

## Proč „uvolněno“ není totéž jako zrychlení

Podle [dokumentace Microsoftu k `EmptyWorkingSet`](https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-emptyworkingset) funkce odstraní co nejvíce stránek z pracovní sady vybraného procesu. Working set je soubor stránek, které jsou aktuálně residentní v fyzické paměti procesu.

Z toho plyne několik důležitých rozdílů:

- operace může snížit zobrazenou working-set spotřebu,
- neznamená, že všechna data přestala existovat,
- nepřidává procesor ani neoptimalizuje zdrojový kód prohlížeče,
- budou-li stránky znovu potřeba, může jejich návrat způsobit **page fault** a další diskovou či paměťovou aktivitu,
- sdílené stránky se řídí pravidly Windows správce paměti, nikoli jednoduchým „smaž vše“ tlačítkem.

**Skutečný přínos nebyl měřen.** Nemáme izolovaný A/B test page faultů, odezvy, plýtvání ani skutečného času běhu. Prezentovaný rozdíl před a po operaci proto není důkazem zrychlení systému a nezaručuje zrychlení prohlížeče.

## Spouštění a ukončování procesů

Runtime také obsahuje cestu `OpenProcess` s právem `PROCESS_TERMINATE` a volání `TerminateProcess` podle PID. To potvrzuje schopnost programu cíleně ukončit proces. Nalezené volání samo o sobě ale neříká, že se to děje během běžného reclaimu nebo že jsou cílem prohlížeče.

Kontext volajících všech použití **nebyl plně zmapován**. Proto by bylo nesprávné tvrdit jak „reclaim zabíjí prohlížeče“, tak „runtime nikdy nic neukončí“. Pro rozhodování o konkrétní akci je potřeba sledovat podmínky v izolovaném běhu.

## Co je prokázáno a co ne

| Otázka | Odpověď z analýzy |
|---|---|
| Používá program skutečnou paměťovou operaci? | Ano, `EmptyWorkingSet` a související Windows API. |
| Počítá se změna working setu před a po? | Ano. |
| Trimuje runtime také vlastní proces? | Ano, v analyzované dávkové cestě. |
| Znamená to zaručené trvalé uvolnění RAM? | Ne. |
| Bylo prokázáno zrychlení? | Ne. |
| Umí program ukončit proces podle PID? | Ano, kód tuto cestu obsahuje; všechny podmínky použití nejsou zmapovány. |
