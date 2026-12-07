WheelGuard 1.0
==============

Stops a worn or flaky mouse scroll wheel from jumping the wrong way.

When a scroll wheel wears out (or a wireless mouse runs low on battery), it
starts sending "ghost" clicks in the opposite direction: you scroll down and
the page jumps up, or stays where it is. WheelGuard sits in the system tray and
blocks those ghost clicks while letting your real scrolling through.


REQUIREMENTS
------------
Windows 10 or 11. Nothing else to install: WheelGuard.exe is a single file
and runs on the .NET Framework 4.8 that comes with Windows.


GETTING STARTED
---------------
1. Put WheelGuard.exe somewhere permanent, for example
   C:\Users\<you>\AppData\Local\WheelGuard\  or your Documents folder.
   (It starts with Windows from wherever it is, so don't run it from a
   folder you clean out, like Downloads.)
2. Double-click WheelGuard.exe. A green mouse icon appears in the tray (click
   the ^ arrow near the clock if you don't see it). It is now filtering and
   will start with Windows.
3. Right-click the icon > "Tune for my mouse..." and follow the 35-second test:
   scroll DOWN for 15 s, rest 3 s, scroll UP for 15 s. WheelGuard measures how
   often your wheel misfires and recommends settings. Click "Apply".

If Windows SmartScreen warns about an unrecognised app the first time, click
"More info" > "Run anyway". WheelGuard isn't code-signed.


TRAY MENU
---------
Filter enabled        Turn filtering on or off (icon turns grey when off).
Settings...           Change settings by hand (double-clicking the icon also opens it).
Tune for my mouse...  Run the 35-second test again, e.g. after new batteries.
Exit                  Stop WheelGuard until next sign-in.


HOW IT WORKS
------------
- A click in the direction you're already scrolling always goes through.
- A click in the opposite direction, within the "reverse window" of your last
  click, is held back for a moment:
    * if your next click goes the same new way, you really reversed: both
      clicks go through, nothing is lost;
    * if your next click goes back the original way, it was a ghost and is
      dropped.
- After a pause longer than the window, any direction goes through at once.

Trade-off: if you flick back exactly ONE click within the window, that single
click is ignored. Reversing by two or more clicks works normally.

Only whole wheel clicks are filtered. Touchpads, smooth-scrolling mice and
sideways scrolling pass through untouched.


SETTINGS
--------
Reverse window (ms)   Default 1000. Raise it if the page still jumps the wrong
                      way when you scroll slowly; lower it if quick
                      single-click reversals feel ignored. The tuning test
                      picks this for you.
Confirm gap (ms)      Default 10. Opposite clicks closer together than this
                      count as one bounce, not a deliberate reversal.
Start with Windows    On by default.
Keep a log            Writes every wheel click to trace.log (troubleshooting).

Settings and the log are stored in:  %LOCALAPPDATA%\WheelGuard\


UNINSTALL
---------
Right-click the tray icon > Settings, untick "Start with Windows", Save.
Right-click > Exit. Delete WheelGuard.exe and the %LOCALAPPDATA%\WheelGuard folder.


GOOD TO KNOW
------------
- WheelGuard doesn't connect to the internet and collects nothing.
- It can't filter scrolling in programs running as administrator unless
  WheelGuard itself is run as administrator (a Windows security rule).
- The real cure for ghost scrolling is hardware: fresh batteries (wireless
  mice), cleaning the wheel with compressed air, or a new mouse. If the tuning
  test says "Failing", plan for one of those.
