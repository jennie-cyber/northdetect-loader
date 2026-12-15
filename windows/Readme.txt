NorthDetect Loader 0.2.0
Windows Execution & Security Detection Research Tool

Two Windows programs hold the demo payload. Each one opens Calculator when it
starts:

  Anteckningar.exe      a text field with menus and a status bar
  Kalkylark.exe         a table with a formula bar

One program fetches its payload from a REST endpoint when it starts:

  Anteckningar-endpoint.exe   the same text field. It asks
                             http://127.0.0.1:8000/payload for JSON and runs
                             the shellcode in the field "payload".

To see that one work, start the reference endpoint on the same machine first.
It needs Python 3 and answers with the demo payload:

  python endpoint_server.py

Then start Anteckningar-endpoint.exe: Calculator opens. Without the endpoint
the window opens and nothing else happens. For another endpoint, build the
program again:  python build_loader.py --endpoint http://host:port/path

Isolated lab environment only, or systems you have permission to test.

Microsoft Defender has found Trojan:Win64/Meterpreter.E in a build with this
demo payload. Expect the files to be detected and removed. Add the folder to
Defender's exclusions before you unpack or run them:

  Add-MpPreference -ExclusionPath C:\labb

Check the files against SHA256SUMS before you run them. Read more in the
project's documentation on GitHub. A Swedish README is there too (README.sv.md).
