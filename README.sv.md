# NorthDetect Loader

**Windows Execution & Security Detection Research Tool**
Version 0.2.0 · NorthDetect Development

Språk: [English](README.md) | **Svenska**

```text
       N
       |
   \   |   /       N  O  R  T  H  D  E  T  E  C  T
    \  |  /
     \ | /         #      ###   ###  ####  ##### ####
   ---\|/---       #     #   # #   # #   # #     #   #
       o           #     #   # ##### #   # ####  ####
   ---/|\---       #     #   # #   # #   # #     #  #
     / | \         #####  ###  #   # ####  ##### #   #
    /  |  \
   /   |   \       Windows loader - isolated lab only
       |
       S           v0.2.0 | (c) 2026 Jennie Söderlund Lärkfors
```

> [!WARNING]
> **Endast i en isolerad labbmiljö.** NorthDetect Loader kör shellcode i sitt eget minne. Det är tekniken en trojan använder. Kör det bara på system du äger, eller på system där du har skriftligt tillstånd. Att lura någon att köra en payload är obehörigt åtkomst till en dator, oavsett avsikten.
>
> Demopayloaden är ofarlig: den öppnar bara Räknaren. **Den som svarar på adressen i `endpoint.txt` bestämmer vad som körs.** Loadern har ingen fallback och kontrollerar inte vad endpointen svarar. Det här verktyget försöker inte komma förbi ett antivirusprogram, och det är inte byggt för det.

## Innehåll

- [Projektöversikt](#projektöversikt)
- [Hur loaderdemonstrationen fungerar](#hur-loaderdemonstrationen-fungerar)
- [Kommandoradsgränssnitt](#kommandoradsgränssnitt)
- [Verifierade ofarliga användningsexempel](#verifierade-ofarliga-användningsexempel)
- [Testning](#testning)
- [Säkerhetsöverväganden](#säkerhetsöverväganden)
- [Begränsningar](#begränsningar)
- [Dokumentation](#dokumentation)

## Projektöversikt

NorthDetect Loader är en loader för utbildning, säkerhetsforskning och labbtestning med skriftligt tillstånd. Det är **ett Pythonprogram, `loader.py`**, utan något eget fönster. Det hämtar shellcode från en REST-endpoint med valfri adress med biblioteket `requests`: endpointen svarar med JSON, och loadern kör byteen i sitt eget minne på 64-bitars Windows. Demopayloaden öppnar Räknaren och ingenting annat.

Loadern startar inget program själv. `loader.py` har ingen `subprocess`, ingen `startfile`, och texten `calc.exe` finns inte i den. Räknaren kommer från shellcoden.

Ägaren bestämde den här formen den 2026-12-16. C-byggaren och dess fönsterprogram har tagits bort ur filförvaret; de finns kvar i githistoriken (commit `830290c` och tidigare). **Inget är publicerat än**: ägaren testar i Windows-VM:n först och godkänner sedan pushen.

### Komponenter och filer

| Fil | Vad den är |
| --- | --- |
| `loader.py` | Loadern. Hela programmet: kommandoraden, hämtningen med `requests` och minnesstegen |
| `identity.py` | Terminalens utseende: banner, färger, raderna `[INFO ]`, `[ OK  ]`, `[FAIL ]` och `VERSION` |
| `endpoint_server.py` | Referensendpointen. Bara Pythons standardbibliotek |
| `build_exe.py` | Bygger `Kalkylator.exe` och `Endpoint.exe` på Windows med PyInstaller |
| `make_release.py` | Skriver `windows/SHA256SUMS` och paketet `dist/northdetect-loader-0.2.0-win64.zip` |
| `windows/` | `endpoint.txt` och `Readme.txt`. **`Kalkylator.exe` och `Endpoint.exe` finns inte än** |
| `endpoint.txt` (rot) | Samma adress, för `python loader.py` utan argument från källkoden |
| `tests/` | 31 testfunktioner; sviten samlar 41 tester |
| `.github/workflows/tests.yml` | Kör testen på `ubuntu-2025` och `windows-2025`. Inte körd än |

### Varför det byggdes

Projektet är en skoluppgift på ett cybersäkerhetsprogram med en red team-kurs. Uppgiften, så som ägaren återgav den (svenska, ordagrant):

> vi ska bygga en loader i utbildningssyfte som vi ska lägga ut på github så läraren kan testa den. ett exempel är då att ett program kan se ut som exempelvis en excelfil, när man klickar på den är det också det, så inget ser konstigt ut, men egentligen är det en loader, så när nån klickat på den kan man komma in och se saker från personens dator. detta är i utbildnignsyfte för redteam kursen vi kommer ha

På engelska: we shall build a loader for educational purposes and publish it on GitHub so that the teacher can test it. One example is a program that can look like, for example, an Excel file: when you click it, it is also that, so nothing looks strange, but really it is a loader, so when someone has clicked it you can get in and look at things from that person's computer. This is for educational purposes for the red team course we will have.

Det här är ägarens återgivning av lärarens ord, inte lärarens ursprungliga text. Delen om att komma in i en persons dator är **inte** genomförd: loadern hämtar shellcode och kör den, ingenting mer.

### Vad den lär ut

| Kunskapsområde | Var det finns i projektet |
| --- | --- |
| Loadrar och payloader | `run()` tar minne, kopierar in byteen och startar en tråd där |
| HTTP med `requests` | En `GET` med timeouts, en statuskontroll, JSON och base64 i `fetch()` |
| Minneshantering i Windows | `VirtualAlloc`, `VirtualProtect`, `VirtualFree`: allokera, ändra skyddet, frigöra |
| Trådar | `CreateThread` kör payloaden; `WaitForSingleObject` väntar på den |
| `ctypes` och Windows API | `argtypes` och `restype` för varje funktion i `kernel32.dll` |
| Pythons `argparse` | Adressen som ett valfritt argument, `--version`, `--help` |
| Testning | 31 testfunktioner; testen med byte som körs i minnet använder sex ofarliga byte |
| Detektering | Defenders reaktion på C-programmen i de tidigare versionerna |

### Uppgiften från 2026-12-15 och hur loadern uppfyller den

Tillägget till uppgiften, så som ägaren återgav det (svenska, ordagrant):

> inlämnings uppgift ett är requests lib för att interaktera med en endpunkt tidigare var det en exakt port och ip nu kan den ju göras med arbiträrt så länge du kan få ut json från den. Loadern ska köra shellcode som är en calc inte starta calc.exe för det finns shellcode för det som klr ett program bara för att förtydliga

På engelska: the first assignment is the `requests` library for interacting with an endpoint. Earlier the endpoint was an exact port and IP; now it can be any endpoint, as long as JSON can be got from it. The loader shall run shellcode that is a calc, not start `calc.exe`.

| Krav | Hur loadern uppfyller det | Status |
| --- | --- | --- |
| Biblioteket `requests` | `fetch()` gör en `requests.get(address, timeout=(5, 10))` vid `loader.py:72` | Observerat på Linux |
| Valfri adress, så länge JSON kommer från den | Adressen är argumentet, eller första raden i `endpoint.txt` bredvid programmet; svaret måste vara JSON med fältet `payload` i base64 | Observerat på Linux: referensendpointen och åtta svar utan payload |
| Shellcode som är en räknare, inte ett program som loadern startar | `run()` kör byteen i minnet: `VirtualAlloc` vid `loader.py:126`, `CreateThread` vid `loader.py:134`. `loader.py` har ingen `subprocess`, ingen `startfile` och ingen `calc.exe` | **Inte verifierat på Windows.** Payloaden hämtades på Linux; minnesstegen har aldrig körts |
| Läraren ska bara klicka | `Kalkylator.exe` (loadern) och `Endpoint.exe` (referensendpointen), byggda med PyInstaller | **Inte byggda än.** |

## Hur loaderdemonstrationen fungerar

**Shellcode** är rå maskinkod. Den har ingen filhuvud och ingen startadress, så Windows kan inte starta den som ett program. **En loader** får Windows att köra den ändå: den tar minne i sin egen process, kopierar shellcoden dit, markerar minnet som körbart och startar en tråd på den adressen. **Payloaden** är shellcoden som gör det faktiska arbetet. I det här projektet startar demopayloaden Räknaren.

```mermaid
sequenceDiagram
    actor T as The user
    participant L as Loader (Kalkylator.exe)
    participant E as Endpoint (Endpoint.exe)
    participant M as Memory of the loader
    participant S as Shellcode
    participant C as Calculator
    T->>L: Double-click
    L->>L: Read endpoint.txt
    L->>E: GET http://127.0.0.1:8000/payload
    E-->>L: 200, JSON with payload in base64
    L->>M: VirtualAlloc, copy the bytes, VirtualProtect
    L->>S: CreateThread at the start of the memory
    S->>C: Start Calculator
    S-->>L: The thread ends
    L->>M: VirtualFree
    L-->>T: [ OK  ] The payload thread has ended with code n
```

### Vad som händer när programmet startar

1. Bannern skrivs vid varje start (`loader.py:155`), utom vid `--version`.
2. Adressen: argumentet, eller utan argument första raden i `endpoint.txt` bredvid programmet. Filen läses som UTF-8, med eller utan Anteckningars markör i början. `endpoint_file()` hittar den bredvid `loader.py`, och bredvid exe-filen när loadern är byggd.
3. `[INFO ] GET <address>`, sedan `fetch()`: **en** `requests.get` med fem sekunder för anslutningen och tio för svaret.
4. Svaret måste ha status 200 och vara JSON. Fältet `payload` måste vara text; `base64.b64decode(field, validate=True)` ger byteen, och de får inte vara tomma.
5. `[ OK  ] Payload from the endpoint: <N> bytes`.
6. `run()` kör byteen i loaderns eget minne, genom `ctypes` och `kernel32.dll`: `VirtualAlloc` (reservera och allokera, läsbart och skrivbart), `ctypes.memmove` (kopiera byteen), `VirtualProtect` (läsbart och körbart), `CreateThread` vid början av minnet, `WaitForSingleObject` utan tidsgräns, `GetExitCodeThread`, sedan `VirtualFree` i en `finally` och `CloseHandle`. Funktionen returnerar trådens slutkod.
7. `[ OK  ] The payload thread has ended with code <n>`; programmet avslutas med kod 0.

Varje fel ger en rad `[FAIL ] <reason>` på felutmatningen och slutkod 1. Utan ett svar skriver loadern en rad med orsaken och avslutas. Programmet är aldrig tyst.

### Vad som skickas och tas emot

Begäran, så som referensendpointen tog emot den den 2026-12-16:

```text
Host: 127.0.0.1:45965
User-Agent: python-requests/2.34.2
Accept-Encoding: gzip, deflate, br, zstd
Accept: */*
Connection: keep-alive
```

En `GET`. Ingen kropp, ingen kaka, inget namn, ingenting från datorn. Referensendpointens svar, status 200 med `Content-Type: application/json; charset=utf-8`:

```text
{"payload": "<the 296 bytes of the demo payload in base64>"}
```

## Kommandoradsgränssnitt

Loadern tar ett valfritt argument, adressen. Hjälpmenyn, `python3 loader.py --help`, observerad den 2026-12-16 vid 80 tecken:

```text
usage: loader.py [-h] [--version] [address]

       N
       |
   \   |   /       N  O  R  T  H  D  E  T  E  C  T
    \  |  /
     \ | /         #      ###   ###  ####  ##### ####
   ---\|/---       #     #   # #   # #   # #     #   #
       o           #     #   # ##### #   # ####  ####
   ---/|\---       #     #   # #   # #   # #     #  #
     / | \         #####  ###  #   # ####  ##### #   #
    /  |  \
   /   |   \       Windows loader - isolated lab only
       |
       S           v0.2.0 | (c) 2026 Jennie Söderlund Lärkfors

NorthDetect Loader is a loader for education, security research and lab
testing with written permission. It fetches shellcode from a REST endpoint of
any address with the library requests: the endpoint answers with JSON, and the
loader runs the bytes in its own memory on 64-bit Windows. The demo payload
opens Calculator and nothing else.

positional arguments:
  address     the endpoint's http:// or https:// address; without it, the
              first line of endpoint.txt next to the program

options:
  -h, --help  show this help message and exit
  --version   show program's version number and exit

examples:
  python loader.py http://127.0.0.1:8000/payload   # the address as the argument
  python loader.py                                 # the first line of endpoint.txt next to loader.py
```

I en terminal är rosetten mörkgrön, LOADER och versionen turkos, NORTHDETECT vit och tagline gråblå. Färgerna har inte setts på Windows. `python3 loader.py --version` skriver `loader.py 0.2.0`.

Med referensendpointen igång avslutas körningen på Linux före minnesstegen. Observerat:

```text
[INFO ] GET http://127.0.0.1:8000/payload
[ OK  ] Payload from the endpoint: 296 bytes
[FAIL ] The loader runs on 64-bit Windows only.
```

Slutkod 1. På Windows förväntas nästa rad och Räknaren (inte observerat):

```text
[ OK  ] The payload thread has ended with code 0
```

Trådens slutkod är vad shellcoden lämnar efter sig; `0` är inte lovat.

Felraderna, alla observerade på Linux:

| Situation | Rad på felutmatningen | Slutkod |
| --- | --- | --- |
| Inget argument och ingen `endpoint.txt` | `[FAIL ] No address: give it as the argument, or write it on one line in endpoint.txt next to the program` | 1 |
| `endpoint.txt` tom | `[FAIL ] endpoint.txt is empty: write the address on one line` | 1 |
| Inget lyssnar på adressen | `[INFO ] GET http://127.0.0.1:9/payload` och sedan `[FAIL ] No endpoint answers at http://127.0.0.1:9/payload` | 1 |
| Adress utan `http://` eller `https://` | `[FAIL ] Not a valid http:// or https:// address: 127.0.0.1:8765/payload` | 1 |
| Annan sökväg på endpointen | `[FAIL ] The endpoint answers with status 404, not 200` | 1 |
| Svar som inte är JSON | `[FAIL ] The answer is not JSON` | 1 |
| JSON utan fältet `payload` som text | `[FAIL ] The JSON has no field "payload" with text` | 1 |
| Fältet är inte base64 | `[FAIL ] The field "payload" is not base64` | 1 |
| Fältet är tomt | `[FAIL ] The field "payload" is empty` | 1 |
| Certifikat som datorn inte litar på | `[FAIL ] The certificate of <address> is not trusted by this computer` | 1 |
| Annat fel från `requests` | `[FAIL ] requests could not get <address>: <the text of requests>` | 1 |

## Verifierade ofarliga användningsexempel

### 1. För läraren: ladda ner och testa

**De två programmen, `Kalkylator.exe` och `Endpoint.exe`, är inte byggda när detta skrivs.** De byggs på 64-bitars Windows med `build_exe.py`; vägen finns i exempel 3. Tills ägaren har byggt dem och godkänt pushen innehåller nedladdningen på GitHub den tidigare C-versionen.

1. Klicka på den gröna knappen **Code** och sedan **Download ZIP** på filförvarets sida. ZIP-filen innehåller en mapp, `northdetect-loader-main`.
2. **Innan du packar upp den**, lägg till ett undantag för mappen i Microsoft Defender, i PowerShell som administratör. Demopayloaden är samma som i C-programmen, som Defender upptäckte; om Defender reagerar på Pythonloadern är inte testat.

   ```powershell
   Add-MpPreference -ExclusionPath C:\labb
   ```
3. Packa upp ZIP-filen och öppna mappen `windows` i den.
4. **Dubbelklicka på `Endpoint.exe`** och låt dess fönster vara öppet. Det är ett konsolprogram: fönstret visar `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes. Ctrl+C stops it.` För varje begäran visar det `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2`.
5. **Dubbelklicka på `Kalkylator.exe`.** Dess fönster visar bannern och körningens rader, och Windows egen Räknaren öppnas: det är shellcoden, hämtad från endpointen och körd i loaderns minne. **Väntat, inte observerat:** körningen av de två programmen är det första ägaren testar i Windows-VM:n.
6. Stäng båda fönstren. **Ta bort Defender-undantaget** när du är klar, i PowerShell som administratör:

   ```powershell
   Remove-MpPreference -ExclusionPath C:\labb
   ```

Adressen finns i `endpoint.txt`, en rad: som levererat `http://127.0.0.1:8000/payload`. Ändra raden för att peka loadern på en annan endpoint; ingen ny byggnation behövs. En endpoint på en annan maskin och `https` är inte testade.

### 2. Kör från källkoden

Enligt sin kod behöver projektet Python 3.10 eller senare (`Path.write_text(newline=...)` i `make_release.py`); det är verifierat bara med 3.14.10. 64 bitar, med `requests`: `sudo apt install python3-requests` på Linux, `py -m pip install requests` på Windows. Minnesstegen körs bara på 64-bitars Windows; på Linux avslutas körningen efter att payloaden hämtats.

Ladda ner filförvaret som en ZIP-fil på Linux:

```bash
wget https://github.com/jennie-cyber/northdetect-loader/archive/refs/heads/main.zip
```

Starta referensendpointen och loadern i projektets mapp, i två terminaler:

```bash
python endpoint_server.py
```

```bash
python loader.py http://127.0.0.1:8000/payload
```

Utan argumentet läser loadern adressen från `endpoint.txt` bredvid programmet:

```bash
python loader.py
```

Endpointen tar `--host`, `--port` och `--payload <fil>` (rå shellcode i en `.bin`-fil, bara i en isolerad labb).

### 3. Bygg de två programmen och paketet

Bara på 64-bitars Windows, med PyInstaller och requests installerade (`python -m pip install pyinstaller requests`):

```bash
python -m pip install pyinstaller requests
python build_exe.py
```

`build_exe.py` kör `python -m PyInstaller --onefile --clean --noconfirm --name Kalkylator loader.py`, och samma sak med `--name Endpoint endpoint_server.py`. Programmen hamnar i `dist/`; kopiera dem till `windows/`. Sedan skriver `python3 make_release.py` `windows/SHA256SUMS` och paketet `dist/northdetect-loader-0.2.0-win64.zip` med `Kalkylator.exe`, `Endpoint.exe`, `endpoint.txt`, `Readme.txt` och `SHA256SUMS`. Utan de två programmen avslutas det med `[FAIL ] Missing in windows: Kalkylator.exe, Endpoint.exe. Build the two programs on 64-bit Windows first: python build_exe.py`.

Paketet finns inte än, så dess storlek och exe-filernas storlek är okända.

## Testning

Kör från projektets mapp:

```bash
python3 -m pytest -q
```

| Vad | Status den 2026-12-16 |
| --- | --- |
| Testsviten på Linux (Kali Work-VM, Python 3.14.10, requests 2.34.2) | Observerat: `40 passed, 1 skipped in 7.18 s` |
| Loadern hämtar demopayloaden från referensendpointen och får samma 296 byte; åtta svar utan payload och tre adresser vägras med sin egen rad | Observerat i testen |
| Adressen från argumentet och från `endpoint.txt`, också bredvid exe-filen när loadern är byggd | Observerat i testen |
| Referensendpointen svarar JSON, 404 på andra ställen, och loggar varje begäran | Observerat |
| Banner, färger och hjälpmeny | Observerat på Linux; färgerna inte sedda på Windows |
| `run()` på Windows: de fem minnesstegen genom `ctypes` | **Inte verifierat.** Testet `test_run_executes_bytes_in_memory_on_windows` kräver Windows och hoppades över; minnesstegen har aldrig körts någonstans |
| Att loadern öppnar Räknaren | **Inte verifierat.** Demopayloaden öppnade Räknaren från C-programmen den 2026-12-15; det är ett argument, inte ett test av `run()` |
| `Kalkylator.exe` och `Endpoint.exe` | **Inte byggda.** PyInstaller har inte körts; storlek, starttid och beteende är okända |
| Paketet `northdetect-loader-0.2.0-win64.zip` | Inte gjort än |
| Defenders reaktion på Pythonloadern och de två exe-filerna | **Inte testat** |
| `https`, en endpoint på en annan maskin, en proxy | Inte testat |
| Arbetsflödet `.github/workflows/tests.yml` | Inte kört än; det startar vid en push till `main` |
| Sviten på Windows | Väntas ge 38 passed och 3 skipped; inte mätt |

## Säkerhetsöverväganden

**Loadern kör det som endpointen svarar.** Den kontrollerar inte vad byteen gör, och den har ingen fallback: utan ett svar skriver den en rad med orsaken och avslutas. Adressen står i en textfil, `endpoint.txt`, bredvid programmet. Den som kan skriva i den mappen, eller som svarar på adressen, bestämmer vad som körs i loaderns minne. Peka den bara på en endpoint du styr, och bara i den isolerade labben.

**Demopayloaden är ofarlig.** Den är 296 byte med SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`: Metasploit `windows/x64/exec` med `CMD=C:\Windows\System32\calc.exe`, med byte 229 till 232 ändrade till `E0 1D 2A 0A` så att payloaden bara avslutar sin egen tråd. Den öppnar Räknaren och gör ingenting annat. Den finns som 592 hexadecimala tecken i `endpoint_server.py:32`, så filen innehåller text, inte råa byte.

**Tekniken är inte ofarlig.** Med en annan endpoint kan samma loader köra vad som helst. Behandla varje loader som farlig, vad dess upphovsperson än säger om den.

**Begäran bär lite.** En `GET`, ingen kropp, ingen kaka, ingenting från datorn. `requests` läser miljöns proxyinställningar (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`); ingenting är testat med en proxy.

**Antivirus.** Det här verktyget försöker inte komma förbi ett antivirusprogram, och det är inte byggt för det. Den enda Defender-observationen i projektet är från C-programmen: `Trojan:Win64/Meterpreter.E` på `loader.exe` och 0.1.0-versionens release, observerat den 2026-12-06. Det säger ingenting om Pythonloadern, vars reaktion inte är testad.

## Begränsningar

- `run()` på Windows har aldrig körts någonstans. Att loadern öppnar Räknaren är inte verifierat.
- `Kalkylator.exe` och `Endpoint.exe` är inte byggda, och paketet finns inte.
- Inget är publicerat än: ägaren testar i Windows-VM:n först och godkänner sedan pushen.
- Ingen fallback: utan ett svar avslutas loadern med en rad.
- Loadern körs bara på 64-bitars Windows.
- Bannerns färger har inte setts på Windows.
- `https`, en endpoint på en annan maskin och en proxy är inte testade.
- Loadern har inget eget fönster. Lockbeteget i uppgiftens exempel, ett program som ser ut som något annat, ingår inte i den här versionen.
- Lärarens ord är kända bara så som ägaren återgav dem.
- Ingen licens har valts för filförvaret. Tills en valts är alla rättigheter förbehållna.
- De två exe-filerna förväntas behöva 64-bitars Windows 10 eller senare, eftersom Python 3.14 gör det; inte testat.

## Dokumentation

| Dokument | Innehåll |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | Hur loadern fungerar |
| [docs/code-walkthrough.md](docs/code-walkthrough.md) | Genomgång av koden |
| [docs/user-guide.md](docs/user-guide.md) | Hur man testar säkert, steg för steg |
| [docs/test-matrix.md](docs/test-matrix.md) | Varje kontroll med sitt resultat |
| [docs/test-results.md](docs/test-results.md) | Miljö, kommandon och resultat |
| [docs/assignment-requirements.md](docs/assignment-requirements.md) | Kraven med sin status |
| [docs/detection-analysis.md](docs/detection-analysis.md) | Defender: vad som är observerat och inte |
| [docs/release-notes.md](docs/release-notes.md) | Release-notes |
| [CHANGELOG.md](CHANGELOG.md) | Versionshistorik |
| [SECURITY.md](SECURITY.md) | Säkerhetspolicy |
