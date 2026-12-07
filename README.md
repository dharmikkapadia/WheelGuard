# WheelGuard: fix a mouse scroll wheel that jumps or scrolls the wrong way (Windows)

**Stops a worn or flaky mouse scroll wheel from jumping the wrong way.**

**[⬇ Download WheelGuard.exe](https://github.com/dharmikkapadia/WheelGuard/releases/latest/download/WheelGuard.exe)**
· [Website](https://dharmikkapadia.github.io/WheelGuard/) · Windows 10 / 11 · single 29 KB file, no installer

*Mouse wheel scrolling up when you scroll down? Scroll wheel jumping back, skipping or
stuttering?* That's ghost scrolling, and WheelGuard fixes it in software.

You scroll down, and the page jitters back up. You scroll through a long document and it
keeps snapping back a line or two. If that sounds familiar, your mouse wheel is sending
*ghost clicks*: wheel clicks in the opposite direction that you never made. WheelGuard is a
small Windows tray app that filters those ghost clicks out, while your real scrolling,
including real changes of direction, goes through as normal.

![The same wheel input with and without WheelGuard](docs/before-after.gif)

*Same scrolling on both sides. On the left, every ghost click drags the page back up. On the
right, WheelGuard blocks the ghost clicks and the page keeps moving down.*

---

## The problem: ghost scrolling

A mouse wheel reports its movement with a small rotary encoder: two contacts that switch
on and off in a set order as the wheel turns. The order tells Windows which way you scrolled.
When the encoder wears out, collects dust, or a wireless mouse's battery runs low, the
contacts start to *bounce*. One bounce in the wrong order is read as a click the other
way.

The result:

- Scrolling down makes the page **jump up** now and then, or stop for a moment.
- It gets worse the faster you scroll, and the longer you've had the mouse.
- Zooming with Ctrl+wheel, changing values in spin boxes and scrolling through timelines
  all go back and forth.

Windows has no setting for this, and most mouse software can't fix it either. WheelGuard
filters it in software, so the mouse stays usable.

## How WheelGuard decides what's a ghost

WheelGuard watches every wheel click system-wide. The rule is simple:

1. **A click in the direction you're already scrolling always goes through.**
2. **A click in the opposite direction, within the *reverse window* of your last click,
   is held back** for a moment, until the next click shows what it was:
   - next click goes **back the original way**: it was a ghost and is **dropped**;
   - next click goes **the same new way**: you really reversed, so **both clicks go
     through** and nothing is lost.
3. **After a pause longer than the reverse window, any direction goes through at once.**

![Timeline of the three cases: ghost dropped, real reversal, after a pause](docs/how-it-works.gif)

**The trade-off:** if you flick back exactly *one* click within the window, that single
click is ignored. Reversing by two or more clicks works normally, and so does any reversal
after a short pause.

Only whole (notched) wheel clicks are filtered. Touchpads, smooth-scrolling mice and
sideways scrolling pass through untouched.

## Requirements

- Windows 10 or 11
- Nothing to install. `WheelGuard.exe` is a single file that runs on the .NET Framework 4.8
  included with Windows.

## Getting started

1. **Put `WheelGuard.exe` somewhere permanent**, for example
   `%LOCALAPPDATA%\WheelGuard\` or your Documents folder. It starts with Windows from
   wherever it is, so don't run it from a folder you clear out, like Downloads.
2. **Double-click `WheelGuard.exe`.** A green mouse icon appears in the system tray (click
   the **^** arrow near the clock if you don't see it). It is now filtering and will start
   with Windows.
3. **Right-click the icon > _Tune for my mouse..._** and follow the 35-second test:
   scroll **down** for 15 s, rest 3 s, scroll **up** for 15 s. WheelGuard measures how often
   your wheel misfires and recommends settings. Click **Apply**.

> **SmartScreen warning?** WheelGuard isn't code-signed, so the first time you run it
> Windows may show "Windows protected your PC". Click **More info > Run anyway**.

## Tray menu

| Item | What it does |
| --- | --- |
| **Filter enabled** | Turns filtering on or off. The icon turns grey when it's off. |
| **Settings...** | Change settings by hand. Double-clicking the icon also opens it. |
| **Tune for my mouse...** | Runs the 35-second test again, for example after new batteries. |
| **Exit** | Stops WheelGuard until you next sign in. |

## Settings

| Setting | Default | What it means |
| --- | --- | --- |
| **Reverse window (ms)** | `1000` | How long after a click an opposite click is treated as suspect. **Raise it** if the page still jumps the wrong way when you scroll slowly; **lower it** if quick single-click reversals feel ignored. The tuning test picks this for you. |
| **Confirm gap (ms)** | `10` | Opposite clicks closer together than this count as one bounce, not a deliberate reversal. |
| **Start with Windows** | On | Starts WheelGuard when you sign in. |
| **Keep a log** | Off | Writes every wheel click to `trace.log`, for troubleshooting. |

Settings and the log are stored in `%LOCALAPPDATA%\WheelGuard\`.

## Under the hood

WheelGuard installs a low-level mouse hook (`SetWindowsHookEx` with `WH_MOUSE_LL`) and sees
each `WM_MOUSEWHEEL` event before any application does. Clicks that pass are forwarded
unchanged. A click that is held back is swallowed, then re-sent with `SendInput`
(`MOUSEEVENTF_WHEEL`) once the next click shows it was a real reversal. Ghost clicks are
just never passed on.

## Uninstall

1. Right-click the tray icon > **Settings**, untick **Start with Windows**, click **Save**.
2. Right-click the tray icon > **Exit**.
3. Delete `WheelGuard.exe` and the `%LOCALAPPDATA%\WheelGuard` folder.

## Good to know

- **Privacy:** WheelGuard doesn't connect to the internet and collects nothing.
- **Admin windows:** it can't filter scrolling in programs running as administrator unless
  WheelGuard itself is run as administrator (a Windows security rule for input hooks).
- **The real cure is hardware.** Fresh batteries (for wireless mice), a blast of compressed
  air into the wheel, or a new mouse. WheelGuard keeps a failing wheel usable in the
  meantime. If the tuning test says **Failing**, plan for one of those.

## About the animations

The GIFs in this README illustrate the filtering rule; they are not screen recordings.
They are generated by [`docs/make_gifs.py`](docs/make_gifs.py) (needs Pillow):

```bash
python docs/make_gifs.py
```

A plain-text copy of these instructions, to ship alongside the `.exe`, is in
[`README.txt`](README.txt).
