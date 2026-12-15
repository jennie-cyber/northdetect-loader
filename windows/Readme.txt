NorthDetect Loader 0.2.0
Windows Execution & Security Detection Research Tool

Two Windows programs. Each one opens Calculator when it starts:

  Anteckningar.exe      a text field with menus and a status bar
  Kalkylark.exe         a table with a formula bar

Isolated lab environment only, or systems you have permission to test.

Microsoft Defender has found Trojan:Win64/Meterpreter.E in a build with this
demo payload. Expect the files to be detected and removed. Add the folder to
Defender's exclusions before you unpack or run them:

  Add-MpPreference -ExclusionPath C:\labb

Check the files against SHA256SUMS before you run them. Read more in the
project's documentation on GitHub. A Swedish README is there too (README.sv.md).
