NorthDetect Loader 0.2.0
Windows loader for education: isolated lab only

Two Windows programs. Kalkylator.exe is the loader. Endpoint.exe is the
endpoint it asks.

To see the loader work:

 1. Double-click Endpoint.exe and leave its window open. It answers with the
    demo payload: shellcode that opens Windows' own Calculator and does nothing
    else.
 2. Double-click Kalkylator.exe. Its window shows the request. Then Calculator
    opens. That is the shellcode: fetched from the endpoint with the library
    requests and run in the loader's own memory.

  Kalkylator.exe   the loader: asks the endpoint and runs the shellcode
  Endpoint.exe     the reference endpoint: answers with the demo payload as JSON
  endpoint.txt     the address the loader asks, one line
  Readme.txt       this text
  SHA256SUMS       the checksums of the other four files

The address is in endpoint.txt, next to Kalkylator.exe. As shipped it is
http://127.0.0.1:8000/payload: the endpoint on the same machine. For an
endpoint on another machine, change the line, for example to
http://10.0.0.5:8000/payload. Any address works that answers with JSON:

  {"payload": "<shellcode in base64>"}

Without an answer the loader writes one line with the reason and ends. The
loader starts no program of its own: Calculator comes from the shellcode.

Isolated lab environment only, or systems you have permission to test.

Microsoft Defender removed earlier programs that hold this demo payload, as
Trojan:Win64/Meterpreter.E. Whether it removes these files has not been
tested. Add the folder to Defender's exclusions before you unpack or run the
files, and remove the exclusion afterwards:

  Add-MpPreference -ExclusionPath C:\labb

Check the files against SHA256SUMS before you run them. Read more in the
project's documentation on GitHub.
