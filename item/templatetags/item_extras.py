import re

from django import template

register = template.Library()

_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_RASTER_EXT_RE = re.compile(r"\.(jpe?g|png)$", flags=re.IGNORECASE)

_SWATCH_BY_NAME = {
    "aliceblue": "#f0f8ff",
    "antiquewhite": "#faebd7",
    "aqua": "#00ffff",
    "aquamarine": "#7fffd4",
    "azure": "#f0ffff",
    "beige": "#f5f5dc",
    "bisque": "#ffe4c4",
    "black": "#000000",
    "blanchedalmond": "#ffebcd",
    "blue": "#0000ff",
    "blueviolet": "#8a2be2",
    "brown": "#a52a2a",
    "burlywood": "#deb887",
    "burgundy": "#800020",
    "cadetblue": "#5f9ea0",
    "camel": "#c19a6b",
    "champagne": "#f7e7ce",
    "chartreuse": "#7fff00",
    "chocolate": "#d2691e",
    "coral": "#ff7f50",
    "cornflowerblue": "#6495ed",
    "cornsilk": "#fff8dc",
    "cream": "#fffdd0",
    "crimson": "#dc143c",
    "cyan": "#00ffff",
    "darkblue": "#00008b",
    "darkcyan": "#008b8b",
    "darkgoldenrod": "#b8860b",
    "darkgray": "#a9a9a9",
    "darkgreen": "#006400",
    "darkgrey": "#a9a9a9",
    "darkkhaki": "#bdb76b",
    "darkmagenta": "#8b008b",
    "darkolivegreen": "#556b2f",
    "darkorange": "#ff8c00",
    "darkorchid": "#9932cc",
    "darkred": "#8b0000",
    "darksalmon": "#e9967a",
    "darkseagreen": "#8fbc8f",
    "darkslateblue": "#483d8b",
    "darkslategray": "#2f4f4f",
    "darkslategrey": "#2f4f4f",
    "darkturquoise": "#00ced1",
    "darkviolet": "#9400d3",
    "deeppink": "#ff1493",
    "deepskyblue": "#00bfff",
    "denim": "#1560bd",
    "dimgray": "#696969",
    "dimgrey": "#696969",
    "dodgerblue": "#1e90ff",
    "ecru": "#c2b280",
    "firebrick": "#b22222",
    "floralwhite": "#fffaf0",
    "forestgreen": "#228b22",
    "fuchsia": "#ff00ff",
    "gainsboro": "#dcdcdc",
    "ghostwhite": "#f8f8ff",
    "gold": "#ffd700",
    "goldenrod": "#daa520",
    "gray": "#808080",
    "green": "#008000",
    "greenyellow": "#adff2f",
    "grey": "#808080",
    "honeydew": "#f0fff0",
    "hotpink": "#ff69b4",
    "indianred": "#cd5c5c",
    "indigo": "#4b0082",
    "ivory": "#fffff0",
    "khaki": "#f0e68c",
    "lavender": "#e6e6fa",
    "lavenderblush": "#fff0f5",
    "lawngreen": "#7cfc00",
    "lemonchiffon": "#fffacd",
    "lightblue": "#add8e6",
    "lightcoral": "#f08080",
    "lightcyan": "#e0ffff",
    "lightgoldenrodyellow": "#fafad2",
    "lightgray": "#d3d3d3",
    "lightgreen": "#90ee90",
    "lightgrey": "#d3d3d3",
    "lightpink": "#ffb6c1",
    "lightsalmon": "#ffa07a",
    "lightseagreen": "#20b2aa",
    "lightskyblue": "#87cefa",
    "lightslategray": "#778899",
    "lightslategrey": "#778899",
    "lightsteelblue": "#b0c4de",
    "lightyellow": "#ffffe0",
    "lime": "#00ff00",
    "limegreen": "#32cd32",
    "linen": "#faf0e6",
    "magenta": "#ff00ff",
    "maroon": "#800000",
    "mediumaquamarine": "#66cdaa",
    "mediumblue": "#0000cd",
    "mediumorchid": "#ba55d3",
    "mediumpurple": "#9370db",
    "mediumseagreen": "#3cb371",
    "mediumslateblue": "#7b68ee",
    "mediumspringgreen": "#00fa9a",
    "mediumturquoise": "#48d1cc",
    "mediumvioletred": "#c71585",
    "midnightblue": "#191970",
    "mint": "#98ff98",
    "mintcream": "#f5fffa",
    "mistyrose": "#ffe4e1",
    "moccasin": "#ffe4b5",
    "mustard": "#ffdb58",
    "navajowhite": "#ffdead",
    "navy": "#000080",
    "navyblue": "#000080",
    "oldlace": "#fdf5e6",
    "olive": "#808000",
    "olivedrab": "#6b8e23",
    "orange": "#ffa500",
    "orangered": "#ff4500",
    "orchid": "#da70d6",
    "palegoldenrod": "#eee8aa",
    "palegreen": "#98fb98",
    "paleturquoise": "#afeeee",
    "palevioletred": "#db7093",
    "papayawhip": "#ffefd5",
    "peach": "#ffe5b4",
    "peachpuff": "#ffdab9",
    "peru": "#cd853f",
    "pink": "#ffc0cb",
    "plum": "#dda0dd",
    "powderblue": "#b0e0e6",
    "purple": "#800080",
    "red": "#ff0000",
    "rosybrown": "#bc8f8f",
    "royalblue": "#4169e1",
    "saddlebrown": "#8b4513",
    "salmon": "#fa8072",
    "sandybrown": "#f4a460",
    "seagreen": "#2e8b57",
    "seashell": "#fff5ee",
    "sienna": "#a0522d",
    "silver": "#c0c0c0",
    "skyblue": "#87ceeb",
    "slateblue": "#6a5acd",
    "slategray": "#708090",
    "slategrey": "#708090",
    "snow": "#fffafa",
    "springgreen": "#00ff7f",
    "steelblue": "#4682b4",
    "tan": "#d2b48c",
    "taupe": "#483c32",
    "teal": "#008080",
    "thistle": "#d8bfd8",
    "tomato": "#ff6347",
    "turquoise": "#40e0d0",
    "violet": "#ee82ee",
    "wheat": "#f5deb3",
    "white": "#ffffff",
    "whitesmoke": "#f5f5f5",
    "wine": "#722f37",
    "yellow": "#ffff00",
    "yellowgreen": "#9acd32",
}


def _normalize_name_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.strip().lower())


def _swatch_hex_for_color(color) -> str | None:
    hex_code = getattr(color, "hex_code", "") or ""
    hex_code = hex_code.strip()
    if hex_code and _HEX_RE.fullmatch(hex_code):
        return hex_code

    name = getattr(color, "name", None)
    if not name:
        return None
    key = _normalize_name_key(str(name))
    if key in _SWATCH_BY_NAME:
        return _SWATCH_BY_NAME[key]
    return None


@register.filter
def itemcolor_swatch_hex(color) -> str | None:
    return _swatch_hex_for_color(color)


@register.filter
def itemcolor_has_swatch(color) -> bool:
    return _swatch_hex_for_color(color) is not None


def _item_accent_hex(item) -> str:
    item_hex = (getattr(item, "accent_hex", "") or "").strip()
    if item_hex and _HEX_RE.fullmatch(item_hex):
        return item_hex

    colors = getattr(item, "colors", None)
    if colors is not None:
        first_color = colors.filter(is_sold_out=False).order_by("name").first()
        if first_color:
            color_hex = _swatch_hex_for_color(first_color)
            if color_hex:
                return color_hex

    return "#C79D4C"


def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    hex_color = hex_color.lstrip("#")
    red = int(hex_color[0:2], 16)
    green = int(hex_color[2:4], 16)
    blue = int(hex_color[4:6], 16)
    return f"rgba({red}, {green}, {blue}, {alpha})"


@register.filter
def item_accent_hex(item) -> str:
    return _item_accent_hex(item)


@register.filter
def item_accent_surface(item) -> str:
    return _hex_to_rgba(_item_accent_hex(item), 0.14)


@register.filter
def item_accent_border(item) -> str:
    return _hex_to_rgba(_item_accent_hex(item), 0.28)


@register.filter
def prefer_webp_url(url: str) -> str:
    value = str(url or "").strip()
    if not value:
        return ""
    parts = re.split(r"([?#].*)", value, maxsplit=1)
    base = parts[0]
    suffix = parts[1] if len(parts) > 1 else ""
    if _RASTER_EXT_RE.search(base):
        return _RASTER_EXT_RE.sub(".webp", base) + suffix
    return value


@register.filter
def responsive_srcset(url: str) -> str:
    value = str(url or "").strip()
    if not value:
        return ""
    # Keep width hints so the browser can pick an appropriate candidate.
    # If only one source file exists, all candidates still resolve safely.
    return f"{value} 480w, {value} 768w, {value} 1200w"


@register.filter
def product_card_sizes(_=None) -> str:
    return "(max-width: 640px) 46vw, (max-width: 1024px) 30vw, 22vw"


@register.filter
def product_detail_sizes(_=None) -> str:
    return "(max-width: 640px) 92vw, (max-width: 1024px) 60vw, 40vw"


@register.filter
def syp(value):
    """Format a price for display: 95000.0 -> "95,000"; keeps decimals only when there are any."""
    try:
        amount = float(value)
    except (TypeError, ValueError):
        return value
    if amount == int(amount):
        return f"{int(amount):,}"
    return f"{amount:,.2f}"


@register.filter
def split_commas(value):
    """"a,b,c" -> ["a", "b", "c"]; lets templates loop over a short fixed list."""
    return [part.strip() for part in str(value).split(",")]
