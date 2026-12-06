# Decoy Loader Lab

Version 0.1.0. Utbildningsverktyg för isolerad labbmiljö.

Decoy Loader Lab bygger ett Windows-program som ser ut som ett vanligt
anteckningsblock, textredigerare eller kalkylark. När någon öppnar programmet
visas fönstret som vanligt. Samtidigt kör en last (shellcode) tyst i en egen
tråd inuti programmet.

Syftet är att lära sig hur en loader fungerar och hur ett program kan dölja
att den är en loader. Verktyget är tänkt för skoluppgifter och övningar i
red team på system man själv äger eller har tillstånd att testa.

## Varning

- Använd bara verktyget i en isolerad labbmiljö, eller mot system där du har
  skriftligt tillstånd. Att lura någon att köra en dold last är dataintrång,
  oavsett hur goda avsikterna är.
- Demolasten är ofarlig: den öppnar bara Kalkylatorn. Microsoft Defender
  känner ändå igen den som `Trojan:Win64/Meterpreter.E` och kan ta bort
  filen eller stoppa den.
- Verktyget smiter inte förbi antivirus, kopierar inte sig själv och startar
  inte automatiskt.

## Vad som händer när programmet öppnas

Programmet gör två saker samtidigt:

1. **Skalet** ritar ett fönster av den typ du valde. Fönstret fungerar:
   du kan skriva i det och klicka på knappar.
2. **Lasten** körs i bakgrunden i fem steg, samma som i `loader.c`:
   1. `VirtualAlloc` ber Windows om ledigt minne som får läsas och skrivas.
   2. `CopyMemory` kopierar lasten till minnet.
   3. `VirtualProtect` ändrar minnet så att det får läsas och köras.
   4. Lasten anropas och börjar köra.
   5. När lasten är klar är tråden över. Fönstret står kvar tills användaren
      stänger det, och då frigörs minnet.

## Skalet: vilket program det ser ut som

| Skal | Fönstret | Vad som fungerar |
| --- | --- | --- |
| `notes` | Anteckningar | Skriv text i ett textfält |
| `document` | Textredigerare med verktygsrad | Skriv text, knapparna B, I och U formaterar |
| `sheet` | Kalkylark med namnruta, formelrad och tabell | Klicka på en rad, formelraden visar den |

Skalen `document` och `sheet` liknar program från Office, men de använder
inte Microsofts namn, ikoner eller logotyper. Byter du ikon gör du det med en
egen `.ico`-fil.

## Lasten

Standard är demolasten i `src/payload_demo.h`. Den öppnar Kalkylatorn och
avslutar sedan bara sin egen tråd, så att fönstret får stå kvar.

Du kan välja en egen last i form av en rå `.bin`-fil. Den måste avsluta sin
egen tråd och inte hela programmet. I Metasploit heter det `EXITFUNC=thread`.
En last som avslutar processen stänger fönstret så fort lasten är klar.

## Krav

| System | Status | Behövs |
| --- | --- | --- |
| Linux (Debian, Ubuntu, Kali): bygga | Testat och stöds | `python3`, `gcc-mingw-w64-x86-64`. För fönstret även `python3-tk` |
| Windows: köra den byggda filen | Förväntas fungera, ej testat | Inget. Windows 10 eller senare, 64 bitar |
| Windows: bygga | Förväntas fungera, ej testat | Python 3.11 eller senare och MinGW-w64, till exempel w64devkit eller MSYS2 |
| macOS | Okänt | MinGW-w64 måste installeras separat |

Verifierat på Linux med Python 3.14.8 och MinGW-w64 GCC 16.

Installera på Linux:

```bash
sudo apt install gcc-mingw-w64-x86-64 python3-tk
```

## Bygga

Alla kommandon körs i projektets rotmapp.

Med fönster:

```bash
python3 build_loader.py
```

Välj programtyp, filnamn och eventuellt last och ikon. Klicka på **Bygg…**.

Med kommandorad:

```bash
python3 build_loader.py --skin notes --out dist/Anteckningar.exe
python3 build_loader.py --skin document --out dist/Textredigerare.exe
python3 build_loader.py --skin sheet --out dist/Kalkylark.exe
python3 build_loader.py --skin notes --payload last.bin --icon ikon.ico --out dist/Program.exe
```

Utan `--out` hamnar filen i aktuell mapp med namnet `Anteckningar.exe`,
`Textredigerare.exe` eller `Kalkylark.exe`.

## Köra i labbmiljön

1. Kopiera filen till den virtuella Windows-maskinen, till exempel med scp:
   ```powershell
   scp <användare>@<kali-ip>:loader-labb/dist/Anteckningar.exe C:\labb\Anteckningar.exe
   ```
2. Lägg till mappen i Defenders undantag, annars tar Defender bort filen:
   ```powershell
   Add-MpPreference -ExclusionPath C:\labb
   ```
3. Öppna filen. Förväntat resultat: fönstret visas och Kalkylatorn öppnas.
   Fönstret ska stå kvar tills du stänger det.
4. Ta bort undantaget när du är klar:
   ```powershell
   Remove-MpPreference -ExclusionPath C:\labb
   ```

## Tester

```bash
python3 -m pytest -q
```

Testerna bygger filen för alla tre skalen och kontrollerar att den blir ett
fönsterprogram, att lasten följer med och att fel indata ger tydliga fel.
Fönstret i `build_loader.py` är kontrollerat visuellt men inte med automatiskt
test.

## Filer

| Fil | Innehåll |
| --- | --- |
| `build_loader.py` | Byggaren med fönster och kommandorad |
| `src/decoy_loader.c` | Programmet som visas: fönstret och lasten |
| `src/payload_demo.h` | Demolasten som öppnar Kalkylatorn |
| `tests/test_build_loader.py` | Testerna |
| `loader.c`, `payload.h` | Steg 1: den enkla loadern utan fönster |
| `make_release.py` | Bygger release-paketet med färdiga exe-filer |
| `handover/northdetect-external-tools.json` | Förslag till post i NorthDetect Toolkits katalog External Tools |

Byggda filer (`*.exe`) och mappen `dist/` följer inte med i versionshanteringen
(`.gitignore`). Färdiga exe-filer läggs i stället som en release på GitHub.

## Ladda ner

Repositoryt på GitHub är privat, så du måste logga in innan du ser det.

| Vad du vill ha | Var på GitHub | Innehåll |
| --- | --- | --- |
| Färdiga exe-filer att testa | **Releases** → `decoy-loader-lab-<version>-win64.zip` | tre exe-filer, `Readme.txt` och `SHA256SUMS` |
| Källkoden | **Code** → **Download ZIP** | allt utom exe-filer |

## Publicera på GitHub

```bash
git init -b main
git add .
git commit -m "Decoy Loader Lab 0.1.0"
gh repo create decoy-loader-lab --private --source . --remote origin --push
```

## Ny version

1. Ändra `__version__` i `build_loader.py` och lägg till en rad i
   versionshistoriken nedan.
2. Kör testerna: `python3 -m pytest -q`.
3. Bygg paketet: `python3 make_release.py`.
4. Publicera, med nya versionsnumret på alla tre ställen:
   ```bash
   git add -A
   git commit -m "Decoy Loader Lab <version>"
   git push
   gh release create v<version> dist/decoy-loader-lab-<version>-win64.zip
   ```

## Begränsningar

- Antivirus känner igen demolasten. Verktyget är gjort för att visa hur en
  loader ser ut för en användare, inte för att undvika upptäckt.
- Kalkylarket (`sheet`) visar en tabell med exempelrader. Det räknar inte.
- Ingen ikon följer med. Utan ikon använder Windows standardikonen.
- Att bygga på Windows och macOS är inte testat.
- Körning på Windows är ännu inte testat. Statusen ovan uppdateras när det är
  gjort.

## Teknisk not om demolasten

Demolasten kommer från Metasploit:

```bash
msfvenom -p windows/x64/exec CMD='C:\Windows\System32\calc.exe' EXITFUNC=thread -f raw
```

Efter generationen är byte 229 till 232 bytta mot `E0 1D 2A 0A`. Det är
mallens eget värde för `ExitThread`, räknat med algoritman i lastens
`block_api`. Värdet som msfvenom skriver in är räknat på ett annat sätt och
stämmer inte med `block_api`. Utan bytet hittar lasten troligen ingen funktion
att avsluta tråden med.

Kontrollen är gjord med beräkning: de fyra fasta hash-värdena i Metasploits
mall stämmer med algoritman. Beteendet vid körning på Windows är inte
verifierat.

## NorthDetect Toolkit

Verktyget ligger i ett eget projekt, inte i NorthDetect Toolkit. Enligt
Toolkits utvecklarguide tar Toolkit bara emot defensiva verktyg, och andra
sessioner får inte ändra i Toolkit medan huvudunderhållaren arbetar i det.

Kopplingen är en post i Toolkits katalog **External Tools**. Posten är
förberedd i `handover/northdetect-external-tools.json` och går igenom
Toolkits egen kontroll av katalogen. Underhållaren gör så här:

1. Lägg in posten i `app/resources/external_tools/catalogue.json`.
2. Kör Toolkits tester.
3. Granska och publicera posten.

Länkarna i posten pekar på ett privat repository. Andra än ägaren når dem
först när repositoryt görs offentligt.

## Versionshistorik

- 0.1.0 (2026-12-06): Första version. Tre skal, fönster och kommandorad,
  demolast som öppnar Kalkylatorn, tester.

## Licens

Licens är inte vald. Bestäm den innan projektet publiceras.
