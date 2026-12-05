# TV Color Remote

A small Windows desktop app that sends the **Red / Green / Yellow / Blue** remote keys (plus basic navigation) to an Android TV / Google TV over Wi‑Fi using ADB.

Many Google TV remotes have no color buttons, yet the TV's Channel List still asks for them ("Add Favorite", "Channel Management", ...). Phone remote apps often show color buttons that do nothing. This app injects the keys directly through ADB, so they work.

Tested on **Panasonic TH-32PS670N** (Google TV, Android 11).

## Features

- 4 big color buttons, with keyboard shortcuts `1` `2` `3` `4`
- D-pad, OK, Back, Home, TV, CH+ / CH− (arrow keys and Enter also work)
- Send any custom Android keycode (for testing)
- Remembers the TV's IP and reconnects automatically
- Supports *Wireless debugging* pairing (Pair… button) for TVs that need it

## Requirements

- Windows with **Python 3** (Tkinter is included)
- **Android SDK Platform-Tools** (`adb.exe`)
- PC and TV on the **same Wi‑Fi network**

## Setup

1. **Download the app**: clone this repo or download it as ZIP.
2. **Get adb**: download [Platform-Tools for Windows](https://developer.android.com/tools/releases/platform-tools) and extract it so that this file exists:
   ```
   tv-color-remote/platform-tools/adb.exe
   ```
   (If `adb` is already on your PATH, that works too.)
3. **Enable USB debugging on the TV**
   1. *Settings → System → About* → press **OK** 7 times on *Android TV OS build* until "You are now a developer".
   2. *Settings → System → Developer options* → turn on **USB debugging**.
   3. *Settings → Network & Internet* → open your Wi‑Fi and note the **IP address**.
4. **Run**: double-click `TV Remote.bat` (or `python tv_remote.py`).
5. Type the TV's IP, press **Connect**, and on the TV choose **Always allow** → **OK** when it asks *"Allow USB debugging?"*.

## Usage

Open the TV's Channel List, move to a channel, then click a color button. Example on Panasonic:

| Button | Action in Channel List |
|---|---|
| 🔴 Red | Channel Management (skip, move, delete, …) |
| 🟢 Green | Channel Operation |
| 🟡 Yellow | Select Type |
| 🔵 Blue | Add Favorite |

## Troubleshooting

- **Could not connect / timeout**: PC and TV must be on the same network. Check the IP again (it can change after reconnecting to Wi‑Fi).
- **Unauthorized**: accept the *Allow USB debugging?* prompt on the TV, then press Connect again.
- **Newer TVs with "Wireless debugging"**: use **Pair…** with the IP:port and 6‑digit code shown on the TV, then connect to the IP:port from the Wireless debugging screen.

## Security note

While USB debugging is on, any computer you have allowed can control the TV. Turn **USB debugging off** when you don't need the app.

---

## සිංහලෙන්

මේ ඇප් එකෙන් කම්පියුටරයේ ඉඳන් Wi‑Fi හරහා Google TV එකට **රතු / කොළ / කහ / නිල්** බොත්තම් යවන්න පුළුවන්. රිමෝට් එකේ මේ බොත්තම් නැති වුණත් Channel List එකේ **Add Favorite** වගේ දේවල් කරන්න මේකෙන් පුළුවන්.

1. TV එකේ **Developer options** on කරලා **USB debugging** on කරන්න.
2. `platform-tools` folder එක (Google එකෙන් download කරපු) මේ folder එකට දාන්න.
3. `TV Remote.bat` double-click කරලා, TV එකේ IP එක ගහලා **Connect** ඔබන්න.
4. TV එකේ *"Allow USB debugging?"* ආවම **Always allow → OK** කරන්න.

කම්පියුටරයයි TV එකයි **එකම Wi‑Fi** එකේ තියෙන්න ඕනේ.
