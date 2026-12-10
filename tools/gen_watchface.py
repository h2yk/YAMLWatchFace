# Generates app/src/main/res/raw/watchface.xml:
#   python3 tools/gen_watchface.py > app/src/main/res/raw/watchface.xml
# Fira Code is monospaced, so each coloured span is placed by column inside one group.
# The group is centred on the longest line at run time, and shrunk when that line is too wide.
CW = 15                          # advance width of every glyph, in watch face units
SIZE = CW * 1950 / 1200          # Fira Code: 1200 of 1950 units per em -> 24.375
LH = 34
LINES = 7
MAX_COLS = 60                    # room for the longest zone id before it is clipped
FIT_COLS = 26                    # widest block that fits the round screen at full size
Y0 = (450 - LINES * LH) // 2
KEY, STD, STR, INT, DATE = "#ff66d9ef", "#ffffffff", "#ffa6e22e", "#ffae81ff", "#fffd971f"
# Soft dark halo that keeps the text readable over a photo; invisible on black.
SHADOW = '<Shadow color="#e6000000" offsetX="1" offsetY="1" radius="4">'

# Columns of the longest line: the zone and day-of-week lines vary, the others are fixed.
TZ_COLS = "(12 + textLength([TIMEZONE_ID]))"         # TimeZone: "<id>"
DAY_COLS = "(17 + textLength([DAY_OF_WEEK_F]))"      #     DayOfWeek: "<day>"
FIXED_COLS = 21                                      #     now: [hh, mm, ss]
WIDEST = f"({TZ_COLS} > {DAY_COLS} ? {TZ_COLS} : {DAY_COLS})"
COLS = f"({WIDEST} > {FIXED_COLS} ? {WIDEST} : {FIXED_COLS})"
SCALE = f"({COLS} > {FIT_COLS} ? {FIT_COLS} / {COLS} : 1)"
GROUP_X = f"(450 - {COLS} * {CW} * {SCALE}) / 2"


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def span(line, col, color, text=None, template=None, mode=None, shadow=True):
    x = col * CW
    y = Y0 + line * LH
    w = MAX_COLS * CW - x
    alpha = ' alpha="0"' if mode == "ambient" else ""
    variant = {"interactive": '\n              <Variant mode="AMBIENT" target="alpha" value="0"/>',
               "ambient": '\n              <Variant mode="AMBIENT" target="alpha" value="255"/>'}.get(mode, "")
    if template:
        fmt, params = template
        body = "<Template>%s%s</Template>" % (esc(fmt), "".join('<Parameter expression="%s"/>' % p for p in params))
    else:
        body = "<![CDATA[%s]]>" % text
    if shadow:
        body = f"{SHADOW}{body}</Shadow>"
    return f'''            <PartText x="{x}" y="{y}" width="{w}" height="{LH}"{alpha}>{variant}
              <Text align="START">
                <Font family="firacode" size="{SIZE}" color="{color}">{body}</Font>
              </Text>
            </PartText>'''


def text_lines(shadow):
    def sp(*args, **kwargs):
        return span(*args, shadow=shadow, **kwargs)

    def key(line, indent, name):
        return [sp(line, indent, KEY, name), sp(line, indent + len(name), STD, ":")]

    out = []
    # TimeZone: "Asia/Tokyo"
    out += key(0, 0, "TimeZone"); out.append(sp(0, 10, STR, template=('"%s"', ["[TIMEZONE_ID]"])))
    out += key(1, 0, "LocalDateTime")
    out += key(2, 2, "Date")
    # Today: 2020-01-01
    out += key(3, 4, "Today"); out.append(sp(3, 11, DATE, template=("%s-%s-%s", ["[YEAR]", "[MONTH_Z]", "[DAY_Z]"])))
    # DayOfWeek: "Monday"
    out += key(4, 4, "DayOfWeek"); out.append(sp(4, 15, STR, template=('"%s"', ["[DAY_OF_WEEK_F]"])))
    out += key(5, 2, "Time")
    # now: [hh, mm, ss]  (ambient: [hh, mm])
    out += key(6, 4, "now")
    c = 9
    out.append(sp(6, c, STD, "[  ,   ,   ]", mode="interactive"))
    out.append(sp(6, c + 1, INT, template=("%s  %s  %s", ["[HOUR_0_23_Z]", "[MINUTE_Z]", "[SECOND_Z]"]), mode="interactive"))
    out.append(sp(6, c, STD, "[  ,   ]", mode="ambient"))
    out.append(sp(6, c + 1, INT, template=("%s  %s", ["[HOUR_0_23_Z]", "[MINUTE_Z]"]), mode="ambient"))
    return "\n".join(out)


# The text shadow can be switched off in the editor, so the text is emitted with and without it.
SHADOW_DEFAULT = "TRUE"


def shadow_options():
    return "\n".join(f"""        <BooleanOption id="{oid}">
          <Group name="text_{oid.lower()}" x="0" y="0" width="{MAX_COLS * CW}" height="450">
{text_lines(oid == "TRUE")}
          </Group>
        </BooleanOption>""" for oid in ("TRUE", "FALSE"))


# Darkness of the layer over the photo, chosen in the watch face editor: (option id, alpha).
DIM = [("none", 0), ("weak", 115), ("strong", 179)]
DIM_DEFAULT = "weak"


def dim_options():
    opts = []
    for oid, alpha in DIM:
        body = "" if alpha == 0 else f"""
          <PartDraw x="0" y="0" width="450" height="450">
            <Rectangle x="0" y="0" width="450" height="450">
              <Fill color="#{alpha:02x}000000"/>
            </Rectangle>
          </PartDraw>
        """
        # A ListOption needs one child, so "none" gets an empty group.
        if not body:
            body = """
          <Group name="dim_none" x="0" y="0" width="450" height="450"/>
        """
        opts.append(f'        <ListOption id="{oid}">{body}</ListOption>')
    return "\n".join(opts)


# WFF has no blur, so blur is faked by stacking copies of the photo shifted around a circle.
# Copy k is drawn at alpha 255/k, which leaves every copy with the same weight.
# Copies are oversized by the radius so the shift never shows an edge: (option id, rings of radii).
BLUR = [("none", []), ("weak", [3]), ("strong", [3, 6])]
BLUR_DEFAULT = "none"
BLUR_DIRECTIONS = 8


def photo(x, y, size, alpha):
    a = "" if alpha == 255 else f' alpha="{alpha}"'
    return f"""          <PartImage x="{x}" y="{y}" width="{size}" height="{size}"{a}>
            <Photos source="[CONFIGURATION.background]" change="TAP" defaultImageResource="default_background"/>
          </PartImage>"""


def blur_options():
    import math
    opts = []
    for oid, rings in BLUR:
        pad = max(rings, default=0)
        offsets = [(0, 0)] + [(round(r * math.cos(2 * math.pi * i / BLUR_DIRECTIONS)),
                                round(r * math.sin(2 * math.pi * i / BLUR_DIRECTIONS)))
                               for r in rings for i in range(BLUR_DIRECTIONS)]
        layers = [photo(dx - pad, dy - pad, 450 + 2 * pad, round(255 / k)) for k, (dx, dy) in enumerate(offsets, 1)]
        if len(layers) == 1:
            body = layers[0]
        else:
            body = f"""          <Group name="blur_{oid}" x="0" y="0" width="450" height="450">
""" + "\n".join("  " + l.replace("\n", "\n  ") for l in layers) + """
          </Group>"""
        opts.append(f'        <ListOption id="{oid}">\n{body}\n        </ListOption>')
    return "\n".join(opts)


# The user's photos under the darkening layer, faded out in ambient mode.
# Tapping the face shows the next photo.
background = f"""    <Group name="background" x="0" y="0" width="450" height="450">
      <Variant mode="AMBIENT" target="alpha" value="0"/>
      <ListConfiguration id="blur">
{blur_options()}
      </ListConfiguration>
      <ListConfiguration id="dim">
{dim_options()}
      </ListConfiguration>
    </Group>"""

user_configurations = f"""  <UserConfigurations>
    <PhotosConfiguration id="background" configType="MULTIPLE"/>
    <ListConfiguration id="dim" displayName="dim_label" screenReaderText="dim_label" defaultValue="{DIM_DEFAULT}">
""" + "\n".join(f'      <ListOption id="{oid}" displayName="dim_{oid}"/>' for oid, _ in DIM) + f"""
    </ListConfiguration>
    <ListConfiguration id="blur" displayName="blur_label" screenReaderText="blur_label" defaultValue="{BLUR_DEFAULT}">
""" + "\n".join(f'      <ListOption id="{oid}" displayName="blur_{oid}"/>' for oid, _ in BLUR) + f"""
    </ListConfiguration>
    <BooleanConfiguration id="shadow" displayName="shadow_label" screenReaderText="shadow_label" defaultValue="{SHADOW_DEFAULT}"/>
  </UserConfigurations>"""

# The group scales about its left edge and vertical centre, so GROUP_X alone centres the block.
print(f'''<?xml version="1.0" encoding="utf-8"?>
<!-- Generated by tools/gen_watchface.py: every span sits on a monospace column (Fira Code, size {SIZE}). Edit the script, not this file. -->
<WatchFace width="450" height="450">
  <Metadata key="CLOCK_TYPE" value="DIGITAL"/>
  <Metadata key="PREVIEW_TIME" value="22:50:15"/>
{user_configurations}
  <Scene backgroundColor="#ff000000">
{background}
    <Group name="yaml" x="0" y="0" width="{MAX_COLS * CW}" height="450" pivotX="0" pivotY="0.5">
      <Transform target="x" value="{esc(GROUP_X)}"/>
      <Transform target="scaleX" value="{esc(SCALE)}"/>
      <Transform target="scaleY" value="{esc(SCALE)}"/>
      <BooleanConfiguration id="shadow">
{shadow_options()}
      </BooleanConfiguration>
    </Group>
  </Scene>
</WatchFace>''')
