NorthDetect Loader 0.2.0
Windows loader for education: isolated lab only

One Windows program. Kalkylator.exe is the loader, and the endpoint it asks is
inside the same program.

To see the loader work, double-click Kalkylator.exe. Its window shows what
happens, in this order: the line of the endpoint inside the program, the
request the loader sends to it, the line of the endpoint for that request, and
the payload it got. Then Windows' own Calculator opens. That is the shellcode:
fetched from the endpoint with the library requests and run in the loader's
own memory.

  Kalkylator.exe   the loader, with the endpoint and the demo payload inside
  Readme.txt       this text
  SHA256SUMS       the checksum of the program

Any other endpoint works too. Create a file named endpoint.txt next to
Kalkylator.exe and put its address on the first line, for example
http://10.0.0.5:8000/payload. The endpoint must answer with JSON:

  {"payload": "<shellcode in base64>"}

Without endpoint.txt the loader asks the endpoint inside the program, on this
machine. Without an answer the loader writes one line with the reason and
ends. The loader starts no program of its own: Calculator comes from the
shellcode.

Isolated lab environment only, or systems you have permission to test.

Microsoft Defender removed earlier programs that hold this demo payload, as
Trojan:Win64/Meterpreter.E. Whether it removes this file has not been tested.
Add the folder to Defender's exclusions before you unpack or run the files,
and remove the exclusion afterwards:

  Add-MpPreference -ExclusionPath C:\labb

Check the file against SHA256SUMS before you run it. Read more in the
project's documentation on GitHub.
