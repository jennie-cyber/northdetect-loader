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
   /   |   \       Windows-loader - endast isolerad labb
       |
       S           v0.2.0 | (c) 2026 Jennie Söderlund Lärkfors
```

> [!WARNING]
> **Endast för isolerad labbmiljö.** NorthDetect Loader bygger ett program som visar ett vanligt fönster medan dold kod körs i bakgrunden. Det är tekniken en trojan använder. Kör det bara på system du äger, eller där du har skriftligt tillstånd. Att lura någon att köra en dold last är olovlig åtkomst till en dator, oavsett avsikten.
>
> Demolasten som följer med är ofarlig: den öppnar bara Kalkylatorn. Microsoft Defender känner ändå igen den som `Trojan:Win64/Meterpreter.E`. Verktyget försöker inte smita förbi antivirus, och det är inte byggt för det.

## Innehåll

- [Projektöversikt](#projektöversikt)
- [Arkitektur](#arkitektur)
- [Projektstruktur](#projektstruktur)
- [Systemkrav](#systemkrav)
- [Installation](#installation)
- [Hur loader-demonstrationen fungerar](#hur-loader-demonstrationen-fungerar)
- [Kommandoradsgränssnitt](#kommandoradsgränssnitt)
- [Python argparse](#python-argparse)
- [Verifierade ofarliga användningsexempel](#verifierade-ofarliga-användningsexempel)
- [Testning](#testning)
- [Säkerhetsöverväganden](#säkerhetsöverväganden)
- [Begränsningar](#begränsningar)
- [Licensiering](#licensiering)

## Projektöversikt

NorthDetect Loader är en byggare för utbildning. Från en C-källfil skapar den ett 64-bitars Windows-program som ser ut och fungerar som ett vanligt program: ett anteckningsblock eller ett kalkylark. Fönstret fungerar. Man kan skriva i det och använda dess menyer.

Samtidigt kör programmet en last (shellcode) i en egen tråd, som användaren inte ser. Utan `--payload` är det projektets demolast: Kalkylatorn öppnas och mer händer inte. I ett isolerat labb kan `--payload` ge en egen lastfil, och `--endpoint` kan hämta lasten från en REST-endpoint: verktyget frågar den med Pythons bibliotek `requests` och läser shellcoden ur JSON-fältet `payload`.

Programmen har utseendet hos ett aktuellt Windows-program: Windows tema, systemteckensnittet, en egen ikon, en menyrad vars kommandon fungerar och en statusrad.

Projektet hette tidigare **Decoy Loader Lab**. Version 0.1.0 ändrade namnet, dokumentationen och paketnamnet till NorthDetect Loader. Version 0.2.0 ändrade fönstrens utseende och tog bort textredigeraren som en tredje programtyp. Lasten och sättet den startas på ändrades inte i någon av versionerna.

### Komponenter och operativsystem

Projektet har flera delar som är lätta att blanda ihop:

| Del | Vad den är | Var den körs |
| --- | --- | --- |
| **Byggaren** (`build_loader.py`) | Ett Pythonprogram som kompilerar Windows-program från en C-fil | På maskinen där du bygger, med Python och MinGW-w64 |
| **Byggarens fönster** | Samma byggare med ett litet fönster där du väljer skal, filnamn, last och ikon. Det öppnas när `build_loader.py` startas utan argument | På samma maskiner. Det behöver Tkinter |
| **Referensendpointen** (`endpoint_server.py`) | En liten HTTP-server på Pythons standardbibliotek som svarar med demolasten som JSON. Den är endpointen som `--endpoint` talar med i exemplen | På byggmaskinen eller i labbet. Den behöver bara Python |
| **Windows-programmen** (`Anteckningar.exe`, `Kalkylark.exe`) | Det byggaren skapar: 64-bitars Windows-program. De två i releasen ligger i mappen `windows` i repot | Bara på Windows |
| **Referensprogram** (`--reference`) | Samma två fönster, byggda utan last: ingen shellcode och ingen lasttråd. De används i exemplen och för att testa gränssnittet | Byggs var som helst, körs på Windows |
| **Gränssnittstestet** (`ui_probe.exe`) | Ett litet program som startar ett referensprogram och kontrollerar dess fönster: titel, menyer, snabbtangenter, statusrad, ikon, layout och skala | På Windows, tillsammans med referensprogrammen |
| **Windows-arbetsflödet** (`.github/workflows/windows-reference.yml`) | Ett arbetsflöde för GitHub Actions: på en Windows-runner kör det testerna utan last, referenspaketet med sina kontrollsummor och gränssnittstestet | På en Windows-runner hos GitHub. **Kördes 2026-12-15: alla steg godkända.** Det startar bara för hand |

Vad som stöds, och vad som är verifierat:

| Del | Linux | Windows | macOS |
| --- | --- | --- | --- |
| Byggaren, kommandorad | Testat och stöds | Kommandoraden: testad på en Windows-runner hos GitHub (Windows Server 2025). Fönstret: förväntas fungera, inte testat | Okänt |
| Last från en REST-endpoint (`--endpoint`) och referensendpointen | Testat och stöds: 13 tester med endpointar på loopbackadressen | Samma 13 tester godkända på en Windows-runner hos GitHub. Inte testat på ett Windows 10- eller 11-skrivbord | Ej kört |
| Byggarens fönster | Testat på Linux, på virtuell display | Förväntas fungera, inte testat | Okänt |
| Bannern, färgerna och hjälpmenyn på kommandoraden | Testat: texten, bredderna 40, 60 och 80, färgkoderna i en pseudoterminal | Texten och färgläget: testat på en Windows-runner hos GitHub. **Färgerna i sig är inte verifierade:** Windows Terminal, PowerShell och cmd har inte setts | Ej kört |
| Automatiserade tester (`pytest`) | 41 godkända, 2 hoppade över. De två är gränssnittstesten: de kräver Windows | 34 godkända på en Windows-runner hos GitHub, de två gränssnittstesten bland dem. De 9 testerna med last kördes inte | Ej kört |
| Bygga releasepaketen | Testat och stöds | Referenspaketet: testat på en Windows-runner hos GitHub. Det vanliga paketet: inte testat | Ej kört |
| Windows-programmen och referensprogrammen | Kan inte köras: det är Windows-program | Referensprogrammen kördes på en Windows-runner hos GitHub (Windows Server 2025): fönster, menyer, statusrad, ikon, layout och Om-rutan. Ägaren startade demonstrationsprogrammen med lasten på en Windows-maskin 2026-12-15: **båda öppnar Kalkylatorn.** Inget annat från den körningen är rapporterat | Kan inte köras |
| Gränssnittstestet | Inte aktuellt | **Godkänt** på en Windows-runner hos GitHub: 24 och 21 kontroller, 0 misslyckade, vid 96 DPI | Inte aktuellt |
| Windows-tester på en Windows-runner hos GitHub | Inte aktuellt | **Kördes fyra gånger 2026-12-15.** Den tredje körningen godkände alla steg med 21 tester; den fjärde, efter att `--endpoint` lades till, med 34 tester. Referenspaketets kontrollsummor stämde och gränssnittstestet godkändes för båda referensprogrammen. Arbetsflödet startar bara för hand | Inte aktuellt |

Verifierad kompatibilitet är exakt vad tabellerna säger: Linux (Kali) med Python 3.14.10, MinGW-w64 GCC 16 och GNU windres 2.47, och en Windows-runner hos GitHub (Windows Server 2025) med Python 3.14.10, MinGW-w64 GCC 15.2.0 och GNU windres 2.46.0, för allt utom de nio testerna med last och demonstrationsprogrammen. Beroenden och versioner finns under [systemkrav](#systemkrav), gränserna under [begränsningar](#begränsningar), och varje enskild kontroll med sitt resultat i [docs/test-matrix.md](docs/test-matrix.md).

### Referensprogram utan last

Exemplen i den här README och i användarguiden börjar med referensversionen. Den har samma fönster, menyer, snabbtangenter, statusrad, ikon och skalning som demonstrationsprogrammen. Den har ingen shellcode och startar ingen lasttråd, och dess filegenskaper säger `Reference build: no payload`.

```bash
python3 build_loader.py --skin notes --reference --out dist/Anteckningar-reference.exe
python3 make_release.py --reference
```

Det andra kommandot gör ett paket med de två referensprogrammen, gränssnittstestet `ui_probe.exe`, en `Readme.txt` och `SHA256SUMS`. Gränssnittstestet körs på Windows och vägrar starta ett program som innehåller en last:

```text
ui_probe.exe Anteckningar-reference.exe notes
ui_probe.exe Kalkylark-reference.exe sheet
```

### Varför det byggdes

Projektet är en skoluppgift på en cybersäkerhetsutbildning med en red team-kurs. Uppgiften efterfrågar en loader byggd i utbildningssyfte och publicerad på GitHub, så att läraren kan testa den. Exemplet i uppgiften beskriver ett program som ser ut som något annat när man klickar på det, så att inget ser konstigt ut, medan det egentligen är en loader.

Syftet med projektet är att göra idén möjlig att studera på ett säkert sätt:

- varje steg går att läsa i en C-fil på cirka 630 rader och en Pythonfil på cirka 630 rader;
- demolasten är ofarlig, så labben visar mekanismen utan att skada något;
- gränssnittet kan studeras och testas med referensprogram som inte innehåller någon shellcode alls;
- dokumentationen förklarar båda sidorna: hur tekniken fungerar, och hur en analytiker eller ett säkerhetsprogram känner igen den.

En del av uppgiftens exempel är **inte** implementerad: att komma in i datorn hos den som klickade och titta på dess filer. Det skulle göra verktyget till en fungerande trojan. Det ligger utanför projektet. [docs/assignment-requirements.md](docs/assignment-requirements.md) jämför varje krav med det som finns.

### Vad det lär ut

| Kunskapsområde | Var det finns i projektet |
| --- | --- |
| Loaders, decoys och laster | `src/decoy_loader.c`: lasttråden och de två skalen |
| Minneshantering i Windows | `VirtualAlloc`, `VirtualProtect`, `VirtualFree`: allokera, kopiera, ändra skydd, köra |
| Trådar och processer | `CreateThread` kör lasten medan huvudtråden kör fönstret |
| Windows API för grafiska program | Fönsterklasser, meddelandeloop, menyer, snabbtangenter, statusrad, common controls, rich edit-kontroll |
| Skärmar med hög DPI | Applikationsmanifest och en skalfaktor från skärmens DPI |
| Filformatet PE | Byggaren kompilerar en resursfil och länkar ett PE32+-program med versionsinformation, ikon och manifest |
| Statisk analys | Hasher, strängar, sektioner och importtabell i ett byggt program |
| Dynamisk analys | Vilka processer, trådar och minnesområden ett körande program skapar |
| Detektionsmetoder | Signaturbaserad, heuristisk och beteendebaserad detektion, med Defenders egna observation |
| Testning | Indatavalidering, byggtester, kontrollsummor och ett gränssnittstest som styr ett Windows-program utifrån |
| Bygge och release | Versionsnummer på ett ställe, releasepaket, kontrollsummor |

### Funktioner

**Byggaren** (`build_loader.py`, fönster och kommandorad):

- Välj ett av två skal och ett filnamn. Namnet måste sluta med `.exe`, vara 1 till 40 tecken och inte vara ett reserverat Windows-enhetsnamn som `CON` eller `NUL`.
- Använd demolasten `src/payload_demo.h`, eller en egen rå lastfil (`.bin`) i labbet. Filens bytes bäddas in oförändrade.
- Bygg en referensversion med `--reference`: samma fönster utan någon last.
- Lägg till en egen ikon (`.ico`). Utan egen ikon används skalets egen.
- Ger varje program applikationsmanifestet och versionsinformationen.
- Kompilerar med MinGW-w64: resursfilen med `windres`, programmet med `gcc -O2 -Wall -Wextra -s -mwindows`.
- Fel som användaren kan rätta rapporteras med tydliga ord, utan en traceback.
- Skriver ut en banner med en kompassros, i färg när terminalen tillåter det, och har en hjälpmeny på engelska, eller på svenska med `--lang sv`.

**Byggt program** (`src/decoy_loader.c`):

- Ett riktigt fönster med fungerande kontroller, kompilerat som fönsterprogram, så att inget konsolfönster visas.
- Windows tema: knappar, rullistor och tabellen ser ut som i andra Windows-program. Ett applikationsmanifest slår på det.
- Skarpt vid varje skärmskala: storlekarna följer skärmens DPI.
- En ikon för varje skal, i fönstret, i Aktivitetsfältet och i Utforskaren.
- En menyrad vars kommandon fungerar, med snabbtangenter.
- En statusrad med sanna uppgifter: rad, kolumn och antal tecken, eller den valda raden.
- Windows eget teckensnitt för texten i fönstret.
- Lasten körs i en egen tråd och startar före fönstret.
- Programmet skriver inga filer, ändrar ingen registerinställning, öppnar ingen nätverksanslutning, installerar inget som överlever en omstart och ber inte om administratörsrättigheter.

**Releasepaket** (`make_release.py`):

- `python3 make_release.py`: en ZIP med de två demonstrationsprogrammen, en `Readme.txt` och `SHA256SUMS`.
- `python3 make_release.py --reference`: en ZIP med de två referensprogrammen, gränssnittstestet `ui_probe.exe`, en `Readme.txt` och `SHA256SUMS`.

### NorthDetect Toolkit

NorthDetect Loader är ett fristående projekt. Det är inte en del av NorthDetect Toolkit: Toolkit installerar det inte, laddar inte ner det och kör det inte. Ägaren har beslutat att det senare ska listas under **Built-in Tools** i Toolkit, i kategorin *Security Research & Lab Tools*. Det arbetet är pausat. Filerna i `handover/` är ett tidigare förslag till Toolkits katalog *External Tools*. De är ersatta, sparade som historik, och får inte tillämpas.

### Dokumentation

| Dokument | Innehåll |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | Byggpipelinen, PE-filformatet, minne och trådar, fönster, menyer, Windows API, demolasten |
| [docs/code-walkthrough.md](docs/code-walkthrough.md) | Varje funktion i `build_loader.py` och `src/decoy_loader.c`, och vad som är säkerhetsrelevant i den |
| [docs/detection-analysis.md](docs/detection-analysis.md) | Defenders detektion: vad som är observerat, bekräftat och overifierat |
| [docs/user-guide.md](docs/user-guide.md) | Bygge, labbanvändning, analyssteg, Windows-checklista, releaseprocess |
| [docs/test-matrix.md](docs/test-matrix.md) | Varje kontroll för Linux och Windows, med resultat och hur den körs |
| [docs/test-results.md](docs/test-results.md) | Miljö, kommandon och resultat för varje test som körts |
| [docs/assignment-requirements.md](docs/assignment-requirements.md) | Uppgiftens krav med status och verifiering |
| [docs/release-notes.md](docs/release-notes.md) | Repository-beskrivning och release-noter på engelska |
| [CHANGELOG.md](CHANGELOG.md) | Versionshistorik |
| [SECURITY.md](SECURITY.md) | Säkerhetspolicy, förtroendegränser, kända detektioner |

## Arkitektur

```mermaid
flowchart LR
    skin["Skal, namn, last, ikon"] --> builder["build_loader.py"]
    builder --> rc["resource.rc: versionsinformation, ikon, manifest"]
    rc --> windres["windres"]
    builder --> payload["payload.h: demolasten eller dina egna bytes"]
    payload --> gcc["gcc -mwindows"]
    windres --> gcc
    gcc --> exe["PE32+-program, GUI-subsystem"]
    exe --> release["make_release.py: ZIP med Readme.txt och SHA256SUMS"]
```

Byggaren skriver fyra filer i en tillfällig mapp: `payload.h`, en kopia av `src/payload_demo.h` eller din lastfil som en C-array; `app.ico`; `app.manifest`; och `resource.rc`. `windres` kompilerar resursfilen, `gcc` kompilerar C-filen och länkar programmet. Med `--reference` utelämnar byggaren `payload.h` och kompilerar samma C-fil med `-DDECOY_NO_PAYLOAD`.

Inuti det byggda programmet körs lasttråden och fönstret parallellt från den första raden i `WinMain`. Detaljer, PE-filformatet och Windows API-anropen: [docs/architecture.md](docs/architecture.md). En genomgång av koden: [docs/code-walkthrough.md](docs/code-walkthrough.md).

## Projektstruktur

```text
northdetect-loader/
├── build_loader.py            # Byggaren: fönster och kommandorad
├── make_release.py            # Bygger release-ZIP:erna med SHA256SUMS
├── endpoint_server.py         # Referensendpointen: en last som JSON för --endpoint
├── pytest.ini                 # Testinställningar: en start utan argument letar i mappen `tests`
├── src/
│   ├── decoy_loader.c         # Det byggda programmet: fönster, menyer, skal och lasttråd
│   ├── payload_demo.h         # Demolasten som öppnar Kalkylatorn, används utan --payload
│   └── icons/                 # En standardikon per skal (.ico)
├── loader.c, payload.h        # Steg 1: den enkla konsolloadern utan fönster
├── tests/
│   ├── test_build_loader.py   # De automatiserade testerna
│   ├── conftest.py            # Registrerar pytest-markeringen `payload`
│   └── ui_probe.c             # Gränssnittstestet, byggt som ui_probe.exe
├── handover/                  # Ett tidigare förslag till NorthDetect Toolkit: ersatt, sparat som historik
├── docs/                      # Dokumentationen i tabellen ovan
├── windows/                   # De två färdiga programmen med Readme.txt och SHA256SUMS: samma fyra filer som i releasepaketet
├── README.md                  # Engelska
├── README.sv.md               # Svenska (den här sidan)
├── CHANGELOG.md
├── SECURITY.md
├── .gitignore
└── .github/workflows/windows-reference.yml  # Windows-tester på en GitHub-runner; startar bara för hand
```

Filer du bygger själv (`*.exe`, `dist/`) följer inte med i versionshanteringen. De två färdiga programmen gör det: de ligger i `windows/`, så att ZIP-filen under **Code** innehåller allt, se [Installation](#installation).

## Systemkrav

| System | Uppgift | Status | Behövs |
| --- | --- | --- | --- |
| Linux (Debian, Ubuntu, Kali) | Bygga | Testat och stöds | `python3`, `gcc-mingw-w64-x86-64` och `python3-tk` för fönstret, samt `python3-requests` för `--endpoint` |
| Windows | Köra ett byggt program | Referensprogrammen kördes på Windows Server 2025. Demonstrationsprogrammen: startade av ägaren på en Windows-maskin 2026-12-15, båda öppnar Kalkylatorn | Inget. 64-bitars Windows 10 eller senare |
| Windows | Bygga och köra de automatiserade testerna | Testat på en Windows-runner hos GitHub: 34 av de 43 testerna. Inte testat på ett Windows 10- eller 11-skrivbord | Python 3.11 eller senare med Tk och `requests`, samt MinGW-w64, till exempel w64devkit eller MSYS2 |
| macOS | Bygga | Okänt | MinGW-w64 måste installeras separat |

Verifierat på Linux med Python 3.14.10, MinGW-w64 GCC 16 och GNU windres 2.47. Att bygga är testat på en Windows-runner hos GitHub (Windows Server 2025) med de 34 testerna som inte behöver last; på ett Windows-skrivbord och på macOS är det otestat. Referensprogrammen, som har samma fönster som demonstrationsprogrammen, kördes där. Ägaren startade båda demonstrationsprogrammen med lasten på en Windows-maskin 2026-12-15, och båda öppnade Kalkylatorn; inget annat från den körningen är rapporterat. Den enkla konsolloadern med samma last körde på Windows 2026-12-06.

## Installation

Byggaren är ett Pythonprogram och behöver ingen installation: hämta projektet och kör det. De två färdiga programmen finns i repot självt, i mappen `windows`. Så innehåller ZIP-filen under **Code** allt: programmen, byggaren med sin källkod och dokumentationen.

### Windows: de färdiga programmen

Klicka på den gröna knappen **Code** på repots sida och sedan på **Download ZIP**. ZIP-filen innehåller en mapp, `northdetect-loader-main`. Packa upp den, öppna mappen `windows` i den och dubbelklicka på `Anteckningar.exe` eller `Kalkylark.exe`: dess fönster öppnas och Kalkylatorn startar.

| Fil i mappen `windows` | Vad den är |
| --- | --- |
| `Anteckningar.exe` | Anteckningsblocket, med demolasten |
| `Kalkylark.exe` | Kalkylarket, med demolasten |
| `Readme.txt` | En kort text för den som får mappen på egen hand |
| `SHA256SUMS` | SHA-256 för de två programmen |

Microsoft Defender tar bort de två programmen om inte deras mapp är undantagen först. Följ därför steg 3 i [Verifierade ofarliga användningsexempel](#verifierade-ofarliga-användningsexempel) från dess andra punkt: undanta mappen först och packa upp sedan.

I PowerShell är samma nedladdning:

```powershell
curl.exe -L -o northdetect-loader-main.zip https://github.com/jennie-cyber/northdetect-loader/archive/refs/heads/main.zip
```

Samma fyra filer är paketet `northdetect-loader-0.2.0-win64.zip` på [releasesidan](https://github.com/jennie-cyber/northdetect-loader/releases/tag/v0.2.0). Releasen har också `northdetect-loader-0.2.0-reference-win64.zip`: samma två fönster utan last, med gränssnittstestet `ui_probe.exe`. Det innehåller ingen shellcode och behöver inget undantag i Defender.

### Linux: hämta programmet och installera byggverktygen

Hämta programmet, byggaren med sin källkod och sin dokumentation:

```bash
git clone https://github.com/jennie-cyber/northdetect-loader.git
cd northdetect-loader
sudo apt install gcc-mingw-w64-x86-64 python3-tk python3-requests
```

Eller hämta samma sak utan Git: det är ZIP-filen under **Code**, så programmen ligger i `windows`.

```bash
wget https://github.com/jennie-cyber/northdetect-loader/archive/refs/heads/main.zip
unzip main.zip
cd northdetect-loader-main/windows
sha256sum -c SHA256SUMS
```

Utdata:

```text
Anteckningar.exe: OK
Kalkylark.exe: OK
```

ZIP-filen under **Code** görs om vid varje nedladdning, så den har inget eget fast SHA-256-värde. De två raderna `OK` visar att programmen är de som projektet byggde.

### Hämta med GitHub CLI

Repot är publikt, så länkarna ovan fungerar för alla, utan konto. GitHub CLI är ett alternativ som loggar in:

```bash
gh release download v0.2.0 -R jennie-cyber/northdetect-loader -p "*.zip"
gh repo clone jennie-cyber/northdetect-loader
```

## Hur loader-demonstrationen fungerar

### Begrepp: loader, decoy och last

**Shellcode** är rå maskinkod. Den har inget filhuvud, ingen importtabell och ingen startadress, så Windows kan inte starta den som ett program.

**En loader** är ett vanligt program som får Windows att köra shellcode ändå. Den tar minne i sin egen process, kopierar shellcoden dit, markerar minnet som körbart och startar en tråd på den adressen.

**En decoy** är det loadern visar användaren: ett fönster som ser ut som ett användbart program. Tanken är att den som startade filen ser det den förväntade sig och fortsätter arbeta, medan lasten kör.

**En last** är den shellcode som gör det faktiska jobbet. I en skadlig loader kan den vara vad som helst. I det här projektet finns en last, demolasten, och den startar Kalkylatorn.

```mermaid
flowchart LR
    user(["Användaren dubbelklickar på filen"]) --> decoy["Decoy: ett fungerande fönster"]
    user --> loader["Loader: dold i samma program"]
    loader --> payload["Last: körs i en tråd"]
    payload --> result["Demolast: Kalkylatorn öppnas"]
```

### Vad som händer när programmet startar

Programmet gör två saker samtidigt:

1. **Lasten körs först**, i en egen tråd:
   1. `VirtualAlloc` ber Windows om minne som får läsas och skrivas.
   2. `CopyMemory` kopierar lasten till minnet.
   3. `VirtualProtect` ändrar minnet så att det får läsas och köras. Minnet är aldrig skrivbart och körbart samtidigt.
   4. Lasten anropas som en funktion och börjar köra.
   5. Om lasten återvänder frigörs minnet med `VirtualFree`. Demolasten avslutar i stället sin egen tråd, så dess minne ligger kvar tills programmet avslutas.
2. **Fönstret öppnas** och står kvar tills användaren stänger det: en menyrad, skalets innehåll och en statusrad. När fönstret stängs avslutas programmet.

Ett referensprogram gör bara det andra.

Programmets egen kod startar aldrig ett program: dess importtabell har ingen `WinExec`, ingen `CreateProcess` och ingen `ShellExecute`. Kalkylatorn startas av shellcoden själv, som slår upp `WinExec` vid körning. I vart och ett av de två programmen förekommer `calc.exe` en gång, inom lastens 296 bytes.

```mermaid
flowchart TD
    start["Programmet startar"] --> thread["Lasttråden startar"]
    start --> window["Huvudtråden skapar fönstret"]
    thread --> a["1 VirtualAlloc: läsa och skriva"]
    a --> b["2 CopyMemory: lasten till minnet"]
    b --> c["3 VirtualProtect: läsa och köra"]
    c --> d["4 Lasten kör: Kalkylatorn öppnas"]
    d --> e["5 Lasten avslutar sin tråd; minnet ligger kvar tills programmet avslutas"]
    window --> loop["Meddelandeloop: fönstret står kvar"]
```

### De två demonstrationsprogrammen

| Skal | Fil i releasen | Fönster | Vad som fungerar |
| --- | --- | --- | --- |
| `notes` | `Anteckningar.exe` | Ett textfält | Skriv text på flera rader. Menyerna **Arkiv**, **Redigera**, **Visa** och **Hjälp**; snabbtangenterna Ctrl+N, Ctrl+Z, Ctrl+X, Ctrl+C, Ctrl+V och Ctrl+A. Statusraden visar rad, kolumn och antal tecken |
| `sheet` | `Kalkylark.exe` | Namnruta, formelrad och tabell | Klicka på en rad, så visar formelraden och statusraden den. **Kopiera rad** (Ctrl+C) kopierar raden till Urklipp. Menyerna **Arkiv**, **Redigera**, **Visa** och **Hjälp** |

Alla menykommandon gör det de säger. Inget öppnar eller sparar en fil. **Hjälp → Om** säger vad programmet är: en utbildningsdemo från NorthDetect Loader.

Skalet `sheet` liknar ett program från ett officepaket. Det använder inte Microsofts namn, ikoner eller logotyper. Filens versionsinformation bär skalets namn, till exempel `Anteckningar`, som filbeskrivning och produktnamn.

## Kommandoradsgränssnitt

Byggaren är `build_loader.py`. Startas den utan argument öppnas dess fönster. Med argument bygger den ett program och rapporterar resultatet på kommandoraden.

```bash
python3 build_loader.py --skin notes --out dist/Anteckningar.exe       # anteckningsblocket
python3 build_loader.py --skin sheet --out dist/Kalkylark.exe          # kalkylarket
python3 build_loader.py --skin notes --reference --out dist/Anteckningar-reference.exe
python3 build_loader.py --skin notes --payload egen.bin --out dist/Egen.exe   # bara i labbet: en egen last
python3 build_loader.py --skin notes --endpoint http://127.0.0.1:8000/payload --out dist/Egen.exe   # lasten från en REST-endpoint
python3 build_loader.py                                              # fönstret
python3 build_loader.py --lang sv --help                             # hjälpmenyn på svenska
python3 build_loader.py --version
```

Varje start skriver ut bannern, utom `--version`. Texterna är engelska som standard och svenska med `--lang sv`. Med `--endpoint` hämtas lasten först, och en rad säger var den kom ifrån: `[KLART] Last från endpointen <url>: <n> bytes`. Endpointen måste svara med status 200 och JSON `{"payload": "<shellcode i base64>"}`; certifikat verifieras, och det finns ingen option för att stänga av det. Ett lyckat bygge skriver `[KLART] Byggde <path>` och sedan filens storlek och SHA-256, och avslutas med slutkod 0. Ett felaktigt argument, eller ett fel som användaren kan rätta, skriver `[FEL  ]` och meddelandet och avslutar med slutkod 2 (på engelska `[ OK  ]` och `[FAIL ]`), och ingenting byggs. Byggaren har inga positionella argument och inga underkommandon. Programmen den bygger tar inga argument.

## Python argparse

`build_loader.py` använder Pythons standardmodul `argparse` för sin kommandorad. Koden står i funktionen `main()`. De här är raderna som spelar roll, oförändrade från källkoden:

```python
    parser = argparse.ArgumentParser(prog=Path(__file__).name, description=help_text(language),
                                     formatter_class=MenuFormatter, epilog=texts["examples"])
    parser.add_argument("--skin", choices=list(SKINS), default="notes", help=texts["skin"])
    parser.add_argument("--out", help=texts["out"])
    parser.add_argument("--payload", help=texts["payload"])
    parser.add_argument("--endpoint", help=texts["endpoint"])
    parser.add_argument("--icon", help=texts["icon"])
    parser.add_argument("--reference", action="store_true", help=texts["reference"])
    parser.add_argument("--lang", choices=list(TEXT), default="en", help=texts["lang"])
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(arguments)
```

Hjälptexterna för argumenten kommer från `TEXT`, en ordlista med en post per språk. De är engelska som standard och svenska med `--lang sv`: `language_of()` läser `--lang` innan parsern byggs. Tabellen under [Valfria argument](#valfria-argument) ger var och en på svenska.

### ArgumentParser

`argparse.ArgumentParser(prog=..., description=..., formatter_class=..., epilog=...)` skapar parsern. `prog` är filens namn, så att användningsraden alltid säger `build_loader.py`. Beskrivningen är `help_text(language)`: bannern och två meningar om verktyget, som argparse skriver ut under användningsraden. `MenuFormatter` är en `HelpFormatter` som behåller bannerns rader som de är skrivna; argparse skulle annars slå ihop dem till ett stycke. Epilogen innehåller exemplen och skrivs ut efter optionerna. `%(prog)s` på raden för `--version` står för programmets namn.

### add_argument()

Varje anrop definierar ett valfritt argument. Dess nyckelordsargument är reglerna för det argumentet: `choices` ger de tillåtna värdena, `default` ger värdet när argumentet saknas, `action` säger vad som händer när det anges, och `help` är texten i hjälpmenyn. Den fullständiga tabellen över argument och flaggor finns under [Valfria argument](#valfria-argument).

### parse_args()

`parser.parse_args(arguments)` läser listan med argumentsträngar, tillämpar reglerna och returnerar en namespace: `args.skin`, `args.out`, `args.payload`, `args.endpoint`, `args.icon`, `args.reference` och `args.lang`. `arguments` är `sys.argv[1:]`, eller listan som ges till `main()`. Så anropar testerna kommandoraden utan att starta en ny process. Ett felaktigt argument får argparse att skriva ut användningen och en felrad, och avsluta programmet med slutkod 2.

### Positionella argument

Byggaren har inga. Varje värde på kommandoraden hör till en option, så ingenting beror på argumentens ordning.

### Valfria argument

Programmet har inga egna korta flaggor. `-h` är den korta formen av `--help`, som argparse lägger till i varje parser.

| Kort flagga | Lång flagga | Beskrivning | Datatyp | Obligatoriskt | Standardvärde | Tillåtna värden |
| --- | --- | --- | --- | --- | --- | --- |
|  | `--help` | Visar hjälptexten och avslutar | flagga | nej | inget |  |
|  | `--skin` | Vilket program fönstret ser ut som | sträng, ett val | nej | `notes` | `notes`, `sheet` |
|  | `--out` | Sökväg till programmet som ska byggas | sökväg | nej | Skalets namn i den aktuella mappen: `Anteckningar.exe` eller `Kalkylark.exe`; med `--reference` `Anteckningar-reference.exe` eller `Kalkylark-reference.exe` | Ett filnamn som slutar med `.exe` och är 1 till 40 tecken: först en bokstav eller en siffra, sedan bokstäver, siffror, mellanslag, `-` och `_`; inte ett reserverat Windows-enhetsnamn |
|  | `--payload` | Rå shellcode i en `.bin`-fil, bara för labbet. Utan den används demolasten | sökväg | nej | `src/payload_demo.h` | En `.bin`-fil som finns och inte är tom: x64-shellcode i rått format som avslutar sin egen tråd |
|  | `--endpoint` | En REST-endpoint som svarar med JSON: shellcoden i fältet `payload`, i base64. Hämtas med `requests` och bäddas in som med `--payload`, bara för labbet | sträng, en URL | nej | inget: då gäller `--payload`, eller demolasten | Börjar med `http://` eller `https://`; svarar inom 10 sekunder med status 200 och ett JSON-objekt på högst 16 MiB vars `payload` är base64 för minst en byte; inte tillsammans med `--payload` eller `--reference` |
|  | `--icon` | `.ico`-fil som programmets ikon | sökväg | nej | Skalets egen ikon, `src/icons/<skin>.ico` | En `.ico`-fil som finns |
|  | `--reference` | Bygger referensversionen: samma fönster utan last och shellcode | boolesk flagga | nej | av | på, av |
|  | `--lang` | Språk i hjälpmenyn och meddelandena | sträng, ett val | nej | `en` | `en`, `sv` |
|  | `--version` | Visar versionsnumret och avslutar | flagga | nej | inget |  |

### Booleska flaggor

`--reference` är en boolesk flagga. `action="store_true"` ger den värdet `False` när den saknas och `True` när den anges. Den tar inget värde: `--reference` ensam är hela argumentet. `--version` är också en flagga, med `action="version"`: den skriver ut versionen och avslutar programmet med slutkod 0.

### Standardvärden

Ett standardvärde gör ett argument valfritt. `--skin` har `default="notes"`. `--reference` är `False` enligt reglerna för `store_true`. De andra argumenten får sitt standardvärde i `main()`, efter `parse_args()`, eftersom standardvärdet för `--out` beror på skalet:

```python
        default = DEFAULT_NAMES[args.skin]
        if args.reference:
            default = f"{Path(default).stem}-reference.exe"
        output = Path(args.out or default)
```

Så `python3 build_loader.py` ensam på kommandoraden räcker inte för att bygga: utan argument öppnas fönstret i stället. `python3 build_loader.py --skin sheet` bygger `Kalkylark.exe` i den aktuella mappen.

### Indatavalidering

Fyra lager kontrollerar indatan, var och ett med sitt eget fel:

| Lager | Vad det kontrollerar | Exempel |
| --- | --- | --- |
| argparse | Formen på kommandoraden: ett argument måste vara känt, och `--skin` måste vara ett av sina val | `--skin installer` avvisas: `invalid choice: 'installer' (choose from 'notes', 'sheet')` |
| `main()` och `endpoint_payload()`, innan något hämtas eller kompileras | `--endpoint` kan inte kombineras med `--payload` eller `--reference`; det kontrolleras före varje förfrågan. Sedan måste adressen börja med `http://` eller `https://`, och endpointen måste svara inom 10 sekunder med status 200 och JSON på högst 16 MiB vars fält `payload` är en sträng med base64 för minst en byte | `--endpoint ftp://localhost/payload` avvisas: `Endpointen måste börja med http:// eller https://: ftp://localhost/payload` |
| `build()`, innan något kompileras | Filnamnet: det måste sluta med `.exe`, matcha `^[A-Za-z0-9][A-Za-z0-9 _-]{0,39}$` och inte vara ett reserverat Windows-enhetsnamn som `CON` eller `NUL`. En lastfil eller ikonfil som anges måste finnas, en lastfil får inte vara tom, och `--reference` kan inte kombineras med en last. Kompilatorn måste hittas | `con.exe` avvisas med ett meddelande om filnamnet |
| Kompilatorn | C-filen och resursfilen | En trasig `.ico`-fil får `windres` att misslyckas; de sista raderna i dess utdata visas |

Koden i det tredje lagret:

```python
    if skin not in SKINS:
        raise BuildError(f"Okänt skal: {skin}. Välj bland: {', '.join(SKINS)}.")
    stem = output.stem
    if output.suffix.lower() != ".exe" or not NAME_PATTERN.fullmatch(stem) or stem.lower() in RESERVED_NAMES:
        raise BuildError("Filnamnet måste sluta med .exe och får innehålla bokstäver, siffror, "
                         "mellanslag, - och _. Det får inte vara ett reserverat namn som CON eller NUL.")
```

Namnet kontrolleras innan kompilatorn startar, så ett dåligt namn skapar aldrig en fil.

### Felhantering

Felen en användare kan rätta är en `BuildError`. `main()` fångar den, skriver ut meddelandet med `[FEL  ]` framför sig (`[FAIL ]` på engelska) och utan en traceback, och returnerar slutkod 2:

```python
    try:
        if args.endpoint and args.payload:  # kontrollerna kommer före hämtningen
            raise BuildError("Välj antingen --payload eller --endpoint.")
        if args.endpoint and args.reference:
            raise BuildError(REFERENCE_WITH_PAYLOAD)
        payload_data = endpoint_payload(args.endpoint) if args.endpoint else None
        if payload_data is not None:
            report("ok", f"{texts['endpoint_ok']} {args.endpoint}: {len(payload_data)} bytes", language)
        default = DEFAULT_NAMES[args.skin]
        if args.reference:
            default = f"{Path(default).stem}-reference.exe"
        output = Path(args.out or default)
        report("info", f"{texts['building']} {output}", language)
        build(args.skin, output, Path(args.payload) if args.payload else None,
              Path(args.icon) if args.icon else None, reference=args.reference,
              payload_data=payload_data)
    except BuildError as error:
        report_failure(error, language)
        return 2
    report_built(output, language)
    return 0
```

Det användaren ser, för sexton kommandon som inte kan bygga. Bannern skrivs ut på standardutdata före meddelandet:

| Kommando | Utdata på standardfel |
| --- | --- |
| `python3 build_loader.py --skin installer --out x.exe` | Användningsraderna, sedan `build_loader.py: error: argument --skin: invalid choice: 'installer' (choose from 'notes', 'sheet')` |
| `python3 build_loader.py --lang de --help` | Användningsraderna, sedan `build_loader.py: error: argument --lang: invalid choice: 'de' (choose from 'en', 'sv')` |
| `python3 build_loader.py --out x.txt` | `[FEL  ] Filnamnet måste sluta med .exe och får innehålla bokstäver, siffror, mellanslag, - och _. Det får inte vara ett reserverat namn som CON eller NUL.` |
| `python3 build_loader.py --skin sheet --out con.exe` | Samma meddelande om filnamnet |
| `python3 build_loader.py --lang sv --out x.txt` | `[FEL  ] Filnamnet måste sluta med .exe och får innehålla bokstäver, siffror, mellanslag, - och _. Det får inte vara ett reserverat namn som CON eller NUL.` |
| `python3 build_loader.py --skin notes --icon finns-inte.ico --out x.exe` | `[FEL  ] Ikonfilen finns inte: finns-inte.ico` |
| `python3 build_loader.py --skin notes --payload finns-inte.bin --out x.exe` | `[FEL  ] Lastfilen finns inte: finns-inte.bin` |
| Med en tom `tom.bin`: `python3 build_loader.py --skin notes --payload tom.bin --out x.exe` | `[FEL  ] Lastfilen är tom.` |
| `python3 build_loader.py --skin notes --payload egen.bin --reference --out x.exe` | `[FEL  ] En referensversion har ingen last. Välj antingen --reference, --payload eller --endpoint.` |
| `python3 build_loader.py --skin notes --payload egen.bin --endpoint http://localhost:8000/payload --out x.exe` | `[FEL  ] Välj antingen --payload eller --endpoint.` |
| `python3 build_loader.py --skin notes --endpoint http://localhost:8000/payload --reference --out x.exe` | `[FEL  ] En referensversion har ingen last. Välj antingen --reference, --payload eller --endpoint.` |
| `python3 build_loader.py --skin notes --endpoint ftp://localhost/payload --out x.exe` | `[FEL  ] Endpointen måste börja med http:// eller https://: ftp://localhost/payload` |
| `python3 build_loader.py --skin notes --endpoint http://127.0.0.1:1/payload --out x.exe` (inget lyssnar där) | `[FEL  ] Endpointen kunde inte nås: http://127.0.0.1:1/payload (ConnectionError)` |
| `python3 build_loader.py --lang sv --skin notes --endpoint http://127.0.0.1:1/payload --out x.exe` | `[FEL  ] Endpointen kunde inte nås: http://127.0.0.1:1/payload (ConnectionError)` |
| `python3 build_loader.py --skin notes --endpoint http://127.0.0.1:8000/ --out x.exe` (startsidan hos referensendpointen) | `[FEL  ] JSON från endpointen saknar fältet "payload" med lasten som en sträng.` |
| `python3 build_loader.py --skin notes --endpoint http://127.0.0.1:8000/finns --out x.exe` | `[FEL  ] Endpointen svarade med status 404: http://127.0.0.1:8000/finns` |

I fönstret visas samma meddelande i en dialogruta. Varje fel avslutar med slutkod 2 och bygger ingenting. Själva bygget körs i en tillfällig mapp som tas bort efteråt, även när det misslyckas.

### Hjälpmenyn

Hjälpmenyn skrivs av argparse utifrån `help`-texterna i `TEXT`. Det här är den faktiska utdatan från `python3 build_loader.py --lang sv --help`:

```text
usage: build_loader.py [-h] [--skin {notes,sheet}] [--out OUT]
                       [--payload PAYLOAD] [--endpoint ENDPOINT] [--icon ICON]
                       [--reference] [--lang {en,sv}] [--version]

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
   /   |   \       Windows-loader - endast isolerad labb
       |
       S           v0.2.0 | (c) 2026 Jennie Söderlund Lärkfors

NorthDetect Loader är en loader för utbildning, säkerhetsforskning och
labbtester med skriftligt tillstånd. Den bygger ett ofarligt
demonstrationsprogram som öppnar Kalkylatorn och gör ingenting annat. I en
isolerad labb kan --payload ge en egen last, och --endpoint hämta den från en
REST-endpoint som svarar med JSON.

options:
  -h, --help            show this help message and exit
  --skin {notes,sheet}  vilket program fönstret ska se ut som (standard:
                        notes)
  --out OUT             sökväg till programmet som byggs (standard:
                        programmets namn i aktuell mapp)
  --payload PAYLOAD     rå shellcode i en .bin-fil, endast för isolerad labb.
                        Utan detta används demolasten
  --endpoint ENDPOINT   en REST-endpoint (http:// eller https://) som svarar
                        med JSON, {"payload": "<shellcode i base64>"}. Lasten
                        hämtas med requests och bäddas in, endast för isolerad
                        labb
  --icon ICON           .ico-fil som programmets ikon
  --reference           bygg en referensversion: samma fönster, men utan last
                        och shellcode
  --lang {en,sv}        språk i hjälpmenyn och meddelandena (standard: en)
  --version             show program's version number and exit

exempel:
  python build_loader.py --skin notes --out dist/Anteckningar.exe   # anteckningar
  python build_loader.py --skin sheet --reference --out dist/Kalkylark-reference.exe
  python build_loader.py --payload egen.bin --out dist/Egen.exe   # endast labb: en egen last
  python build_loader.py --endpoint http://localhost:8000/payload --out Egen.exe   # lasten från en REST-endpoint
  python build_loader.py                                          # fönstret
```

`python3 build_loader.py --help` ger samma meny på engelska: bannerns tagline, de två meningarna, argumentens texter och `examples:`. Användningsraden, `options:` och texterna för `-h, --help` och `--version` kommer från argparse och är engelska på båda språken. I en terminal är bannern i färg: kompassrosen mörkgrön, LOADER och versionen turkos, NORTHDETECT vit, taglinen gråblå. Utan terminal, eller med `NO_COLOR` satt, finns ingen färgkod. I en terminal som är smalare än 72 tecken blir bannern en rad, `NorthDetect Loader v0.2.0 | endast isolerad labb`.

## Verifierade ofarliga användningsexempel

De här exemplen bygger och startar bara det som finns i det här projektet: referensprogrammen utan någon last, och demonstrationsprogrammen med demolasten som öppnar Kalkylatorn. Varje kommando kördes på Linux den 15 december 2026. Ägaren startade demonstrationsprogrammen en gång på en Windows-maskin 2026-12-15: båda öppnade Kalkylatorn, se [Testning](#testning). En egen last hör inte hemma i de här exemplen. Den hör bara hemma i det isolerade labbet, under reglerna i [användarguiden](docs/user-guide.md).

### 1. Bygg referensprogrammen: fönstren utan last

```bash
python3 make_release.py --reference
```

Utdata: bannern, sedan `[KLART] Byggde dist/northdetect-loader-0.2.0-reference-win64.zip` med filens storlek och SHA-256. ZIP-filen innehåller `Anteckningar-reference.exe`, `Kalkylark-reference.exe`, `ui_probe.exe`, en `Readme.txt` och `SHA256SUMS`. Den innehåller ingen shellcode, så den behöver inget undantag i Defender. På en Windows-maskin kontrollerar gränssnittstestet ett referensprogram:

```text
ui_probe.exe Anteckningar-reference.exe notes
ui_probe.exe Kalkylark-reference.exe sheet
```

Varje rad som börjar med `PASS` är en kontroll som höll. Den sista raden ger talen.

### 2. Bygg demonstrationsprogrammet

```bash
python3 build_loader.py --skin notes --out dist/Anteckningar.exe
```

Utdata: bannern, sedan `[INFO ] Bygger dist/Anteckningar.exe` och `[KLART] Byggde dist/Anteckningar.exe` med filens storlek och SHA-256. `python3 make_release.py` gör paketet `dist/northdetect-loader-0.2.0-win64.zip` med `Anteckningar.exe`, `Kalkylark.exe`, en `Readme.txt` och `SHA256SUMS`. Samma fyra filer finns i mappen `windows` i repot och i paketet på releasesidan.

### 3. Kör det i ett isolerat Windows-labb

1. **Börja med referensversionen.** Den innehåller ingen last, så gränssnittet kan ses och testas utan något undantag i Defender (exempel 1).
2. **Kopiera filen, paketet eller mappen `windows`** till en isolerad virtuell Windows-maskin som inte har några delade mappar och ingen åtkomst till något du inte har råd att förlora.
3. **Lägg till labbmappen i Defenders undantag**, annars tar Defender bort filen. I PowerShell som administratör:
   ```powershell
   Add-MpPreference -ExclusionPath C:\labb
   ```
4. **Starta filen.** Väntat resultat: fönstret öppnas, Kalkylatorn startar och fönstret står kvar tills du stänger det.
5. **Ta bort undantaget när du är klar**, och radera filerna:
   ```powershell
   Remove-MpPreference -ExclusionPath C:\labb
   ```

Den fullständiga guiden med analyssteg, Windows-testchecklistan, väntade observationer och städning: [docs/user-guide.md](docs/user-guide.md).

### 4. Hämta lasten från en REST-endpoint

Referensendpointen serverar demolasten som JSON. Starta den och bygg ett program vars last kommer från den:

```bash
python3 endpoint_server.py --port 8765 &
python3 build_loader.py --endpoint http://127.0.0.1:8765/payload --out dist/Egen.exe
```

Utdata från det andra kommandot: bannern, sedan `[KLART] Last från endpointen http://127.0.0.1:8765/payload: 296 bytes`, sedan `[INFO ] Bygger dist/Egen.exe` och `[KLART] Byggde dist/Egen.exe` med filens storlek och SHA-256. Endpointen skriver `[INFO ] 127.0.0.1 GET /payload 200`. Programmet innehåller demolasten exakt en gång, som de i exempel 2, och körs på Windows som i exempel 3. En egen endpoint är en egen last: labbreglerna i [användarguiden](docs/user-guide.md) gäller.

## Testning

Kör från projektets rotmapp:

```bash
python3 -m pytest -q
```

| Kontroll | Linux (2026-12-15) | Windows |
| --- | --- | --- |
| Automatiserade tester | 41 godkända, 2 hoppade över | 34 godkända på en Windows-runner hos GitHub; de 9 testerna med last ej körda |
| Tester utan last på en Windows-runner hos GitHub (arbetsflödet "Windows reference tests") | Inte aktuellt | **34 godkända, 9 avmarkerade** 2026-12-15, i körning [49606290481](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49606290481). Arbetsflödet startar bara för hand |
| De två programmen byggs för båda skalen och är fönsterprogram (GUI-subsystem) med demolast, sin versionsinformation, sin standardikon och manifestet | Godkänt | Ej kört |
| Ett program byggt utan `--payload` innehåller demolasten, 296 bytes plus avslutande nolla, exakt en gång | Godkänt | Ej kört |
| En egen last bäddas in byte för byte | Godkänt | Ej kört: testet har markeringen `payload` |
| En last från en REST-endpoint bäddas in byte för byte, och raden med dess storlek skrivs ut | Godkänt | Ej kört: testet har markeringen `payload` |
| Manifestet namnger programmet och slår på Windows tema | Godkänt | Godkänt på en Windows-runner hos GitHub |
| Referensprogrammen innehåller ingen shellcode och ingen minnes- eller trådfunktion från loadern | Godkänt | Godkänt på en Windows-runner hos GitHub |
| En egen ikon bäddas in som resurs | Godkänt | Ej kört |
| Referensendpointen svarar med JSON: demolasten i base64 på `/payload`, antalet bytes på `/`, status 404 annars, varje förfrågan loggad | Godkänt | Godkänt på en Windows-runner hos GitHub |
| `--endpoint` läser fältet `payload` i JSON. Sju felaktiga svar, en endpoint som inte kan nås, en adress utan `http`, ett paket `requests` som saknas och båda förbjudna kombinationerna avvisas med egna meddelanden | Godkänt | Godkänt på en Windows-runner hos GitHub |
| Ogiltig indata (okänt skal, felaktiga eller reserverade filnamn, en saknad last- eller ikonfil, en tom last, referens kombinerad med last) avvisas med tydligt meddelande | Godkänt | Godkänt på en Windows-runner hos GitHub |
| Båda release-ZIP:erna innehåller sina program och `Readme.txt`, och varje värde i `SHA256SUMS` stämmer | Godkänt | Referenspaketet: godkänt på en Windows-runner hos GitHub. Det vanliga paketet: ej kört |
| De två programmen i `windows/` är samma som i paketet `northdetect-loader-0.2.0-win64.zip`: byte för byte, och varje värde i `SHA256SUMS` stämmer | Godkänt | Samma filer |
| Kompilatorvarningar för varje skal och för gränssnittstestet (`-Wall -Wextra`) | Inga | Ej kört |
| Bygge från en ren, uppackad kopia av projektet | Godkänt | Godkänt: runerns utcheckning av källkoden |
| Byggarens fönster öppnas med alla sina fält | Godkänt, på virtuell display | Ej kört |
| Banner, färger och hjälpmeny: den godkända bilden, en rad i en smal terminal, färgkoder bara i en terminal, båda hjälpmenyerna | Godkänt | Godkänt på en Windows-runner hos GitHub; färgerna i sig ej sedda |
| Maskinkoden oförändrad av förenklingen i version 0.2.0: varje sektion i de fyra programmen lika med ett bygge av det ursprungliga skolprojektets källkod | Godkänt | Samma källkod |
| Gränssnittet i referensprogrammen: titel, menyer, snabbtangenter, statusrad, ikon, layout, skala (`ui_probe.exe`) | Hoppat över: Windows-program | **Godkänt** på en Windows-runner hos GitHub: 24 och 21 kontroller, 0 misslyckade, vid 96 DPI |
| Körning av demonstrationsprogrammen | Inte möjligt | **Startade av ägaren på en Windows-maskin 2026-12-15:** båda öppnar Kalkylatorn. Inget annat är rapporterat |
| Last och lasttråd jämförda med version 0.1.0 | Oförändrade | Samma källkod |

Kommandon, miljö och fullständiga resultat: [docs/test-results.md](docs/test-results.md). Varje kontroll med sitt resultat för båda systemen: [docs/test-matrix.md](docs/test-matrix.md).

## Säkerhetsöverväganden

### Verktyget kör den last det byggs med

Byggaren bäddar in demolasten från `src/payload_demo.h`, eller bytes i en lastfil som ges med `--payload`. Den kontrollerar inte vad en last gör. Ett program byggt utan `--payload` innehåller demolasten exakt en gång: ett test kontrollerar det för båda skalen. Ett program byggt med `--payload` innehåller exakt bytes i den filen. Med `--endpoint` kommer bytes från en REST-endpoint: verktyget hämtar JSON med `requests` och bäddar in dess fält `payload`. Den förfrågan är verktygets enda nätverkstrafik, och den görs på byggmaskinen. Det byggda programmet öppnar ingen anslutning, oavsett på vilket sätt dess last gavs. Bygg bara med laster du har genererat själv och förstår, och bara i det isolerade labbet. Tekniken är en loaders teknik, och nästa avsnitt säger vad det innebär.

### Statisk analys och dynamisk analys

**Statisk analys** tittar på filen utan att köra den. I ett byggt program hittar den:

- lasten som raka bytes. Strängen `C:\Windows\System32\calc.exe` går att läsa i filen;
- en importtabell med `VirtualAlloc`, `VirtualProtect` och `CreateThread` bredvid fönsterfunktioner;
- ett PE32+-huvud med GUI-subsystem, ett applikationsmanifest som slår på Windows tema, och ingen digital signatur;
- versionsinformation som namnger decoyn, inte loadern.

Ett referensprogram visar samma bild utan de två första punkterna: inga lastbytes, och ingen minnes- eller trådfunktion bland importerna från programmets egen kod.

**Dynamisk analys** tittar på programmet medan det kör. Den skulle se:

- en tråd vars startadress ligger i privat minne som programmet självt allokerade, inte i programmet eller i någon DLL;
- en ny process, `calc.exe`, startad av ett program som inte har någon anledning att starta andra program;
- minne som byts från läsa-och-skriva till läsa-och-köra.

Den första listan räcker för en signatursökning. Den andra listan är det beteendebaserad detektion och en analytiker med loggar använder. Ingen av de dynamiska punkterna har testats med övervakningsverktyg i den här labben; de följer av källkoden.

### Hur antivirus upptäcker en loader

| Metod | Vad den jämför | Vad den hittar i det här programmet |
| --- | --- | --- |
| Signaturbaserad | Filens bytes och strängar mot kända mönster | Metasploit-shellcoden, olagrad okrypterad. Defender rapporterar `Trojan:Win64/Meterpreter.E` |
| Heuristisk | Regler om filen: packare, ovanliga sektioner, import som sällan förekommer tillsammans | Körbart minne i ett grafiskt program, osignerad fil. Inte testat |
| Beteendebaserad | Vad processen gör: minne som blir körbart, trådar utanför moduler, barnprocesser | Precis vad lasttråden gör. Inte testat: ingen EDR användes i labben |

En detektion här är inget misstag av antivirusprogrammet. Filen innehåller verkligen shellcode från Metasploit, och programmet använder verkligen tekniken som skadliga loaders använder. Att demolasten är ofarlig är något som sökaren inte kan veta.

Fullständig analys med kommandon och observationer: [docs/detection-analysis.md](docs/detection-analysis.md).

### Microsoft Defender: observerat och inte verifierat

Observationerna gjordes 2026-12-06 och 2026-12-08 i labbens virtuella Windows-maskin, med Defender aktivt och realtidsskydd på.

| Påstående | Status |
| --- | --- |
| En sökning på begäran av den enkla konsolloadern (`loader.exe`, samma demolast förutom fyra bytes) rapporterar `Trojan:Win64/Meterpreter.E` | Observerat |
| Den konsolloadern, startad från en mapp som är undantagen i Defender, öppnade Kalkylatorn | Observerat |
| En kopia av den, skriven till `%TEMP%` efter att undantaget togs bort, blockerades inte när den skrevs. En senare sökning hittade hotet. Orsaken är inte fastställd | Observerat, orsak okänd |
| Defender reagerade när release-ZIP:en för version 0.1.0 laddades ner från GitHub; hotnamnet som visades noterades inte | Observerat av användaren, uppgifter saknas |
| På release-ZIP:en och de tre programmen i version 0.1.0 rapporterade Defender `Trojan:Win64/Meterpreter.E` och `HackTool:Win32/PowerSploit.A`. Vilken fil som gav vilken detektion noterades inte | Observerat av användaren 2026-12-08 |
| Defender rapporterar samma namn för programmen i version 0.2.0 | **Inte verifierat.** De innehåller samma lastbytes, så samma detektion förväntas |
| Defender lämnar referensprogrammen ifred | **Inte verifierat.** De innehåller ingen shellcode |
| Vad som händer när ett program körs utan Defender-undantag | Inte verifierat |
| Beteendebaserad detektion, till exempel med en EDR | Inte verifierat |
| Andra antivirusprogram | Inte verifierat |

### Ofarlig demolast och riskfylld teknik

Demolasten är genererad med Metasploit:

```bash
msfvenom -p windows/x64/exec CMD='C:\Windows\System32\calc.exe' EXITFUNC=thread -f raw
```

Den är 296 bytes. Den slår upp tre funktioner från `kernel32.dll` (`WinExec`, `GetVersion`, `ExitThread`) och en från `ntdll.dll` (`RtlExitUserThread`), startar Kalkylatorn och avslutar sin egen tråd. Den rör inga filer, öppnar ingen anslutning och samlar in ingenting. Se [den tekniska noten](docs/architecture.md#the-demo-payload).

**Demolasten är ofarlig. Tekniken är det inte.** En loader kör den shellcode som är inbyggd i den, och den döljer att den gör det bakom ett normalt seende fönster. Med en annan last skulle samma program kunna kryptera filer, registrera tangenttryck eller öppna en dörr till en angripare. Tre saker följer:

1. Behandla varje loader som farlig, vad författaren än säger om den, och bedöm den efter vad ett säkerhetsprogram och en analys visar.
2. Bygg bara med laster du har genererat själv och förstår. NorthDetect Loader kontrollerar inte vad en last gör.
3. Använd inte verktyget för att få någon att köra kod som personen inte har gått med på. Det är ett brott även när lasten är ofarlig.

### Kontrollera filer med SHA-256

Ett SHA-256-värde är ett fingeravtryck av filens bytes. Ändras en byte ändras värdet. Varje release-ZIP och mappen `windows` innehåller en fil `SHA256SUMS` med ett värde per program. Jämför innan du kör något:

```bash
# Linux
sha256sum -c SHA256SUMS
```

```powershell
# Windows (PowerShell)
Get-ChildItem C:\labb\*.exe | Get-FileHash -Algorithm SHA256 | Format-Table Hash, Path
```

Varje värde måste stämma med raden med samma filnamn i `SHA256SUMS`. Stämmer det inte är filen inte den som byggdes: den är skadad, ändrad eller utbytt. Ett paket från releasen får också ett SHA-256-värde, som GitHub visar på releasesidan, så att det kan kontrolleras innan det packas upp. ZIP-filen under **Code** görs om vid varje nedladdning och har inget fast värde.

Projektets egna tester räknar om varje värde i båda paketen och jämför med `SHA256SUMS`.

## Begränsningar

- Antivirus känner igen demolasten. Verktyget visar hur en loader ser ut för en användare; det är inte gjort för att undvika upptäckt.
- En `git clone` på en Windows-maskin med Defender aktivt förlorar de två programmen i `windows`: Defender tar bort dem, och `git status` visar dem som borttagna. Klona till en mapp som är undantagen i Defender, och committa aldrig deras borttagning.
- Demonstrationsprogrammen har körts en gång på Windows: ägaren startade båda 2026-12-15, och båda öppnade Kalkylatorn. Fönstret efter starten skrevs inte ner för dem. Referensprogrammen, som har samma fönster, godkändes i gränssnittstestet på en Windows-runner hos GitHub (Windows Server 2025, 96 DPI): fönstret, menykommandona, snabbtangenterna, statusraden, ikonen och layouten fungerar där. Utseendet på en riktig skärm och andra displayskalor har inte setts.
- Arbetsflödet för GitHub Actions kördes fyra gånger 2026-12-15; den tredje och den fjärde körningen godkände alla steg. Det startar bara för hand och kan inte kontrollera allt: en session utan interaktivt skrivbord hoppar över tangentbordskontrollerna i gränssnittstestet, och displayskalan och utseendet på fönstren kräver en person vid en Windows-maskin.
- Byggarens fönster, dess dialogrutor och felmeddelanden är på svenska, och likaså de byggda fönstren (menynamn, titlar, kolumnrubriker, exempelrader). Kommandoraden är engelsk som standard och svensk med `--lang sv`.
- Bannerns färger är kontrollerade i en terminal bara på Linux. Windows Terminal, PowerShell och cmd har inte setts.
- Kalkylarket visar en tabell med exempelrader. Det räknar inte.
- Decoyn imiterar programtyper, inte en dokumentfil som ett Excel-ark, och den öppnar och sparar inga filer.
- Lasten körs en gång, vid start. En egen last måste avsluta sin egen tråd, annars stängs fönstret så fort lasten är klar.
- Byggaren granskar inte en last. Varje fil som ges med `--payload`, och varje bytes en endpoint returnerar i JSON-fältet `payload`, bäddas in i programmet.
- `--endpoint` finns bara på kommandoraden. Byggarens fönster har inget fält för den.
- `--endpoint` behöver Python-paketet `requests`. JSON-fältet måste innehålla base64 utan radbrytningar.
- Fönsterklassen heter `DecoyLoaderWindow`, och **Hjälp → Om** namnger verktyget. Båda är lätta att hitta för den som tittar.
- Att bygga på Windows och macOS är otestat.
- Ingen licens har valts.

## Licensiering

Ingen licens har valts ännu. Tills dess gäller upphovsrättens utgångspunkt: alla rättigheter förbehålls. Sprid inte källkoden eller de byggda programmen utan skriftligt tillstånd från ägaren.

Ansvarsfull användning betyder:

- bara egna system, eller system vars ägare har gett dig skriftligt tillstånd;
- en isolerad labb, aldrig en skolas, en arbetsgivares eller en annan persons verkliga miljö;
- inget försök att få programmet förbi antivirus eller en annan säkerhetskontroll;
- ingen sändning av programmet till någon som inte har gått med på att köra det.

I Sverige är olovlig åtkomst till en dator brottet dataintrång (brottsbalken 4 kap. 9 c §), även när syftet är att lära sig. Se [SECURITY.md](SECURITY.md).
