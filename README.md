# YAML Watch Face

Watch face just like YAML, made for personal usage.

![Preview](app/src/main/res/drawable-nodpi/preview.png)

## Requirements

- Wear OS 6 or later (built with [Watch Face Format](https://developer.android.com/training/wearables/wff) version 4)
- Tested on the Wear OS 7.1 emulator; made for Pixel Watch 5

The 2022 version was a `CanvasWatchFaceService` app in Kotlin.
Wear OS no longer installs that kind of watch face, so it was rewritten in Watch Face Format: no code, just XML.

## Build & install

```sh
./gradlew assembleRelease
adb install app/build/outputs/apk/release/app-release.apk
```

Then long-press the current watch face on the watch and pick **YAML**.
The release build is signed with the debug key, as this is for personal use.

## Background photos

Pick photos for the background in the Pixel Watch app on the phone: open YAML's edit screen and add up to 30 photos under "Manage photos".
After a fresh install the photo setting can take a while to show up in the app.
With several photos, tap the face to show the next one.
"Background dimming" (None / Weak / Strong, default Weak) puts a translucent black layer over the photo so the text stays readable.
"Background blur" (None / Weak / Strong, default None) softens the photo.
Watch Face Format has no blur, so it is faked by stacking 9 or 17 copies of the photo shifted 3 to 6 units around a circle.
"Text shadow" (on by default) gives the text a soft dark shadow, so it stays readable over a photo.
In ambient mode the photo fades out to black.

## Editing the layout

`app/src/main/res/raw/watchface.xml` is generated. Edit `tools/gen_watchface.py` and run:

```sh
python3 tools/gen_watchface.py > app/src/main/res/raw/watchface.xml
```

Every coloured part of a line is its own text element, placed by column.
This works because Fira Code is monospaced: at size 24.375, every glyph is exactly 15 units wide.
At run time the block is centred on its longest line, using `textLength()` of the zone id and the day of the week.
When that line is too wide for the round screen, such as `America/Argentina/Buenos_Aires`, the whole block is scaled down to fit.

In ambient mode the seconds are hidden:

![Ambient](docs/ambient.png)

## What is YAML

`YAML Ain't a Markup Language`

YAML is one of the plain-text data format mainly used in config files.

Ex:

```yaml
TimeZone: "Asia/Tokyo"
LocalDateTime:
  Date:
    today: 2020-01-01
    dayOfWeek: "Monday"
  Time:
    now: [00, 00, 00]
```

## Why YAML

Because it's easy to read.

## Why YAML in watch face

~~Because I think that _must be_ a good idea. that's it~~