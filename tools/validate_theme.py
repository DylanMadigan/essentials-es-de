#!/usr/bin/env python3
"""
Offline checker for Essentials. Simulates how ES-DE parses the theme for every
variant x colour scheme x system and reports problems ES-DE would log.

  python3 tools/validate_theme.py              (everything; a few minutes)
  python3 tools/validate_theme.py focus        (only variants starting with "focus")

Checks: XML well-formedness; capabilities (variants, overrides, schemes,
transitions); element types, views and property names against THEMES.md
(tools/themes_props.json); value types and enums; unresolved variables;
missing files for explicit and variable paths (known systems); exactly one
primary element per view per variant; gameselector references; empty
variable values (ES-DE ignores those, leaving the variable undefined);
helpsystem entries, and no help entry shown by two view-scope help bars.
Runs for every aspect ratio and font size in capabilities.xml (all systems
at the first ratio and size, a sample of systems at the others).
"""
import json, os, re, sys, glob
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROPS = json.load(open(os.path.join(ROOT, "tools", "themes_props.json")))
PROPS.pop("_source", None)
TYPES = {el: dict(p.split(":") for p in d["props"]) for el, d in PROPS.items()}
VIEWS = {el: d["views"].split() for el, d in PROPS.items()}
PRIMARY = {"carousel", "grid", "textlist"}
ENUMS = {
    "type": {"horizontal", "vertical", "horizontalWheel", "verticalWheel"},
    "imageFit": {"contain", "fill", "cover"}, "imageInterpolation": {"nearest", "linear"},
    "interpolation": {"nearest", "linear"}, "itemTransitions": {"animate", "instant"},
    "itemVerticalAlignment": {"top", "center", "bottom"}, "itemStacking": {"centered", "ascending", "ascendingRaised", "descending", "descendingRaised"},
    "horizontalAlignment": {"left", "center", "right"}, "verticalAlignment": {"top", "center", "bottom"},
    "letterCase": {"none", "uppercase", "lowercase", "capitalize"},
    "letterCaseAutoCollections": {"none", "uppercase", "lowercase", "capitalize"},
    "indicators": {"none", "ascii", "symbols"}, "scope": {"shared", "view", "menu", "none"},
    "fadeInType": {"black", "transparent"}, "direction": {"row", "column"},
    "selection": {"random", "lastplayed", "mostplayed"},
    "systemdata": {"name", "fullname", "gamecount", "gamecountGames", "gamecountGamesNoText", "gamecountFavorites", "gamecountFavoritesNoText"},
}
IMAGETYPES = {"image", "miximage", "marquee", "screenshot", "titlescreen", "cover", "backcover", "3dbox", "physicalmedia", "fanart", "none"}
CAROUSEL_IMAGETYPES = {"marquee", "cover", "backcover", "3dbox", "physicalmedia", "screenshot", "titlescreen", "miximage", "fanart", "none"}
METADATA_TEXT = {"name", "description", "rating", "developer", "publisher", "genre", "players", "favorite", "completed", "kidgame", "broken", "manual", "playcount", "playtime", "controller", "altemulator", "emulator", "physicalName", "physicalNameExtension", "systemName", "systemFullname", "sourceSystemName", "sourceSystemFullname", "customCollectionNameGrouped", "customCollectionNameGames"}
SLOTS = {"collection", "folder", "favorite", "completed", "kidgame", "broken", "controller", "altemulator", "manual", "all"}
BADGES = SLOTS - {"all"}
HELP_ENTRIES = {"all", "back", "start", "a", "b", "x", "y", "l", "r", "lt", "rt", "left/right", "down", "up",
                "up/down", "up/down/left/right", "ltrt", "lr", "thumbstickclick"}
SYSSTATUS_ICONS = {"icon_bluetooth", "icon_wifi", "icon_cellular", "icon_battery_charging", "icon_battery_low", "icon_battery_medium", "icon_battery_high", "icon_battery_full"}

errors, warnings = [], []
def err(m): errors.append(m)
def warn(m): warnings.append(m)

def split_names(s):
    return [x for x in re.split(r"[,\s]+", s or "") if x]

_CACHE = {}
def load(path):
    if path in _CACHE:
        return _CACHE[path]
    try:
        _CACHE[path] = ET.parse(path).getroot()
        return _CACHE[path]
    except ET.ParseError as e:
        err(f"XML not well-formed: {os.path.relpath(path, ROOT)}: {e}")
        _CACHE[path] = None
        return None

VAR = re.compile(r"\$\{([^}]+)\}")

class Ctx:
    def __init__(self, variant, scheme, system, sysname, known, fontsize="small", transitions=(), aspect="16:9"):
        self.variant, self.scheme, self.system, self.known = variant, scheme, system, known
        self.aspect = aspect
        self.fontsize, self.transitions = fontsize, set(transitions)
        self.variant_transitions = []
        self.vars = {"system.theme": system, "system.name": system, "system.fullName": sysname}
        for k in ("autoCollections", "customCollections", "noCollections"):
            for b in ("system.name", "system.fullName", "system.theme"):
                self.vars[f"{b}.{k}"] = self.vars[b]
        self.views = {"system": {}, "gamelist": {}}
        self.missing_vars = set()

    def resolve(self, s, where):
        def rep(m):
            k = m.group(1)
            if k in self.vars:
                return self.vars[k]
            self.missing_vars.add(f"{k} ({where})")
            return m.group(0)
        prev = None
        while prev != s:
            prev, s = s, VAR.sub(rep, s)
        return s

def parse_file(path, ctx, is_include_var=False):
    if not os.path.exists(path):
        if not is_include_var:
            err(f"[{ctx.variant}/{ctx.scheme}/{ctx.system}] include not found: {os.path.relpath(path, ROOT)}")
        elif ctx.known and "systems/data" in path:
            err(f"[{ctx.system}] known system has no data file")
        return
    root = load(path)
    if root is None:
        return
    if root.tag != "theme":
        err(f"{path}: root is <{root.tag}>, not <theme>")
    process_block(root, path, ctx)

def process_block(node, path, ctx):
    base = os.path.dirname(path)
    # 1 transitions n/a, 2 variables, 3 color schemes, 4 font sizes, 5 languages, 6 includes, 7 views, 8 variants, 9 aspect ratios
    for v in node.findall("variables"):
        for c in v:
            val = ctx.resolve((c.text or "").strip(), os.path.relpath(path, ROOT))
            if val == "":
                err(f"{os.path.relpath(path, ROOT)}: variable '{c.tag}' is empty (ES-DE ignores it)")
                continue
            ctx.vars[c.tag] = val
    for cs in node.findall("colorScheme"):
        if ctx.scheme in split_names(cs.get("name")):
            for v in cs.findall("variables"):
                for c in v:
                    val = ctx.resolve((c.text or "").strip(), os.path.relpath(path, ROOT))
                    if val == "":
                        err(f"{os.path.relpath(path, ROOT)}: scheme variable '{c.tag}' is empty")
                    ctx.vars[c.tag] = val
            for c in cs:
                if c.tag != "variables":
                    err(f"{os.path.relpath(path, ROOT)}: <{c.tag}> inside <colorScheme> (only variables allowed)")
    for fs in node.findall("fontSize"):
        if ctx.fontsize in split_names(fs.get("name")):
            for v in fs.findall("variables"):
                for c in v:
                    val = ctx.resolve((c.text or "").strip(), os.path.relpath(path, ROOT))
                    if val == "":
                        err(f"{os.path.relpath(path, ROOT)}: font size variable '{c.tag}' is empty")
                    ctx.vars[c.tag] = val
    for t in node.findall("transitions"):
        name = (t.text or "").strip()
        ctx.variant_transitions.append(name)
        if name not in ctx.transitions:
            err(f"{os.path.relpath(path, ROOT)}: variant transitions '{name}' not declared in capabilities.xml")
    for inc in node.findall("include"):
        raw = (inc.text or "").strip()
        is_var = "${" in raw
        p = ctx.resolve(raw, path)
        full = os.path.normpath(os.path.join(base, p)) if p.startswith(".") else p
        parse_file(full, ctx, is_var)
    for view in node.findall("view"):
        parse_view(view, path, ctx)
    for var in node.findall("variant"):
        names = split_names(var.get("name"))
        if ctx.variant in names or "all" in names:
            process_block(var, path, ctx)
    for ar in node.findall("aspectRatio"):
        if ctx.aspect in split_names(ar.get("name")):
            process_block(ar, path, ctx)
    for c in node:
        if c.tag not in ("variables", "colorScheme", "include", "view", "variant", "aspectRatio", "fontSize", "language", "transitions"):
            err(f"{os.path.relpath(path, ROOT)}: unexpected <{c.tag}> at theme level")

def parse_view(view, path, ctx):
    rel = os.path.relpath(path, ROOT)
    vnames = split_names(view.get("name"))
    for vn in vnames:
        if vn not in ("system", "gamelist", "all"):
            err(f"{rel}: unknown view '{vn}'")
    for el in view:
        if el.tag not in TYPES:
            if el.tag == "sound" and "all" in vnames:
                continue
            err(f"{rel}: unknown element type <{el.tag}>")
            continue
        for vn in vnames:
            if vn in ("system", "gamelist") and vn not in VIEWS[el.tag]:
                err(f"{rel}: <{el.tag}> not supported in {vn} view")
        for name in split_names(el.get("name")):
            for vn in vnames:
                if vn not in ctx.views:
                    continue
                key = (el.tag, name)
                d = ctx.views[vn].setdefault(key, {"_file": {}})
                for prop in el:
                    if prop.tag not in TYPES[el.tag]:
                        err(f"{rel}: property '{prop.tag}' is not valid for <{el.tag}>")
                        continue
                    pk = prop.tag
                    if prop.get("icon"): pk += "#" + prop.get("icon")
                    if prop.get("badge"): pk += "#" + prop.get("badge")
                    if prop.get("controller"): pk += "#" + prop.get("controller")
                    if prop.get("button"): pk += "#" + prop.get("button")
                    raw = (prop.text or "").strip()
                    d[pk] = (raw, ctx.resolve(raw, f"{rel} {el.tag}.{name}.{prop.tag}"))
                    d["_file"][pk] = path

FLOAT = r"-?\d+(\.\d+)?"
def check_value(el, name, prop, val, raw, path, ctx):
    t = TYPES[el].get(prop.split("#")[0])
    where = f"[{ctx.aspect} {ctx.fontsize} {ctx.variant} / {ctx.scheme}] {el}.{name}.{prop}"
    if "${" in val:
        return  # reported as missing variable
    if val == "" and t != "STRING":
        err(f"{where}: no value defined")
        return
    if t == "COLOR" and not re.fullmatch(r"[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?", val):
        err(f"{where}: bad COLOR '{val}'")
    elif t == "NORMALIZED_PAIR" and not re.fullmatch(f"{FLOAT}\\s+{FLOAT}", val):
        err(f"{where}: bad NORMALIZED_PAIR '{val}'")
    elif t == "FLOAT" and not re.fullmatch(FLOAT, val):
        err(f"{where}: bad FLOAT '{val}'")
    elif t == "BOOLEAN" and val not in ("true", "false", "1", "0"):
        err(f"{where}: bad BOOLEAN '{val}'")
    elif t == "UNSIGNED_INTEGER" and not val.isdigit():
        err(f"{where}: bad UNSIGNED_INTEGER '{val}'")
    elif t == "PATH":
        full = os.path.normpath(os.path.join(os.path.dirname(path), val)) if val.startswith(".") else val
        if not os.path.exists(full):
            if "${" not in raw or ctx.known:
                err(f"{where}: file not found {os.path.relpath(full, ROOT)} (system {ctx.system})")
    p = prop.split("#")[0]
    if p in ENUMS and val not in ENUMS[p]:
        if not (p == "metadata"):
            err(f"{where}: invalid value '{val}'")
    if p == "opacity" and not (0 <= float(val) <= 1):
        err(f"{where}: opacity out of range")
    if p == "imageType":
        vals = split_names(val)
        allowed = CAROUSEL_IMAGETYPES if el == "carousel" else IMAGETYPES
        if any(v not in allowed for v in vals) or len(vals) != len(set(vals)):
            err(f"{where}: bad imageType '{val}'")
        if el == "carousel" and len(vals) > 2:
            warn(f"{where}: carousel uses only the first two imageType entries")
    if p == "metadata" and el == "text" and val not in METADATA_TEXT:
        err(f"{where}: bad text metadata '{val}'")
    if p == "metadata" and el == "datetime" and val not in ("releasedate", "lastplayed"):
        err(f"{where}: bad datetime metadata '{val}'")
    if p == "entries" and el == "helpsystem" and any(v not in HELP_ENTRIES for v in split_names(val)):
        err(f"{where}: bad help entries '{val}'")
    if p == "slots" and any(v not in SLOTS for v in split_names(val)):
        err(f"{where}: bad slots '{val}'")
    if p == "customBadgeIcon" and prop.split("#")[1] not in BADGES:
        err(f"{where}: bad badge attribute")
    if p == "customIcon" and prop.split("#")[1] not in SYSSTATUS_ICONS:
        err(f"{where}: bad systemstatus icon attribute")
    if p in ("cropSize", "maxSize", "size") and el in ("image",):
        a, b = map(float, val.split())
        if p != "size" and (a < 0.001 or b < 0.001 or a > 3 or b > 3):
            err(f"{where}: {p} out of range")

def check_ctx(ctx):
    for vn, elements in ctx.views.items():
        prim = [k for k in elements if k[0] in PRIMARY]
        if len(prim) != 1:
            err(f"[{ctx.variant}] {vn} view has {len(prim)} primary elements: {prim}")
        selectors = {k[1] for k in elements if k[0] == "gameselector"}
        for (el, name), props in elements.items():
            for prop, v in props.items():
                if prop == "_file":
                    continue
                raw, val = v
                check_value(el, name, prop, val, raw, props["_file"][prop], ctx)
            if "gameselector" in props and props["gameselector"][1] not in selectors:
                err(f"[{ctx.variant}] {el}.{name}: gameselector '{props['gameselector'][1]}' not defined")
            if vn == "system" and el in ("image", "video") and "imageType" in props and not selectors:
                err(f"[{ctx.variant}] {el}.{name}: imageType in system view without a gameselector")
            if el == "text" and sum(k in props for k in ("text", "systemdata", "metadata")) != 1:
                err(f"[{ctx.variant}] text.{name}: needs exactly one of text/systemdata/metadata")
            if vn == "system" and el == "text" and "metadata" in props and not selectors:
                err(f"[{ctx.variant}] text.{name}: metadata in system view without gameselector")
            if vn == "gamelist" and el == "text" and "systemdata" in props:
                err(f"[{ctx.variant}] text.{name}: systemdata is system view only")
        shown = {}
        for (el, name), props in elements.items():
            if el != "helpsystem" or "scope" not in props or props["scope"][1] not in ("view", "shared"):
                continue
            for e in split_names(props.get("entries", ("", "all"))[1]):
                if e in shown:
                    err(f"[{ctx.aspect} {ctx.fontsize} {ctx.variant}] {vn}: help entry '{e}' in both {shown[e]} and {name}")
                shown[e] = name
    for m in sorted(ctx.missing_vars):
        err(f"[{ctx.variant} / {ctx.scheme} / {ctx.system}] unresolved variable {m}")


def main():
    # every XML well-formed
    for f in glob.glob(os.path.join(ROOT, "**", "*.xml"), recursive=True):
        load(f)
    cap = load(os.path.join(ROOT, "capabilities.xml"))
    variants = [v.get("name") for v in cap.findall("variant")]
    fontsizes = [f.text for f in cap.findall("fontSize")]
    transitions = [t.get("name") for t in cap.findall("transitions")]
    for f in fontsizes:
        if f not in ("x-small", "small", "medium", "large", "x-large"):
            err(f"bad fontSize {f}")
    schemes = [c.get("name") for c in cap.findall("colorScheme")]
    print(f"capabilities: {len(variants)} variants, {len(schemes)} colour schemes, "
          f"{len(cap.findall('transitions'))} transitions profile(s), aspect {[a.text for a in cap.findall('aspectRatio')]}")
    for v in cap.findall("variant"):
        if not v.findtext("label"):
            err(f"variant {v.get('name')} has no label")
        for o in v.findall("override"):
            if o.findtext("useVariant") not in variants:
                err(f"variant {v.get('name')}: override uses unknown variant {o.findtext('useVariant')}")
            if o.findtext("trigger") not in ("noMedia", "noVideos"):
                err(f"variant {v.get('name')}: bad trigger")
    for t in cap.findall("transitions"):
        for k in ("systemToSystem", "systemToGamelist", "gamelistToGamelist", "gamelistToSystem", "startupToSystem", "startupToGamelist"):
            if t.findtext(k) not in (None, "instant", "slide", "fade"):
                err(f"transitions {k} bad value")
    if len(set(variants)) != len(variants) or len(set(schemes)) != len(schemes):
        err("duplicate variant or scheme names")
    # theme.xml mentions every variant; schemes.xml defines every scheme
    theme = open(os.path.join(ROOT, "theme.xml")).read()
    sch = open(os.path.join(ROOT, "core", "schemes.xml")).read()
    for v in variants:
        if not re.search(r"\b" + re.escape(v) + r"\b", theme):
            err(f"variant {v} not used in theme.xml")
    for s in schemes:
        if not re.search(r"\b" + re.escape(s) + r"\b", sch):
            err(f"scheme {s} not defined in core/schemes.xml")

    import csv
    names = {r["system"]: r["name"] for r in csv.DictReader(open(os.path.join(ROOT, "tools", "systems.csv")))}
    systems = [s for s in names if s != "_default"]
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    if only:  # e.g. "list" "focus": check only variants whose name starts with these
        variants = [v for v in variants if any(v.startswith(o) for o in only)]
    combos = 0
    sample = ["snes", "psx", "auto-allgames", "moonlight", "gb", "arcade"]
    aspects = [a.text for a in cap.findall("aspectRatio")] or ["16:9"]
    fontsizes = fontsizes or ["small"]
    base_fs = "small" if "small" in fontsizes else fontsizes[0]
    for ar in aspects:
      for fsz in fontsizes:
        # every system at the first ratio and the base font size, a sample everywhere else
        syslist = systems if (ar == aspects[0] and fsz == base_fs) else sample
        for v in variants:
            for s in schemes:
                for sysid in syslist + ["my-custom-system"]:
                    ctx = Ctx(v, s, sysid, names.get(sysid, "My Custom System"), sysid in names, fsz, transitions, ar)
                    parse_file(os.path.join(ROOT, "theme.xml"), ctx)
                    check_ctx(ctx)
                    if len(ctx.variant_transitions) != 1:
                        err(f"[{v}] expected one per-variant transitions entry, got {ctx.variant_transitions}")
                    combos += 1
    # de-duplicate
    def dedup(l):
        seen, out = set(), []
        for x in l:
            if x not in seen:
                seen.add(x); out.append(x)
        return out
    e, w = dedup(errors), dedup(warnings)
    print(f"checked {combos} aspect ratio x font size x variant x scheme x system combinations")
    print(f"{len(e)} error(s), {len(w)} warning(s)")
    for x in e[:200]:
        print("ERROR", x)
    for x in w[:50]:
        print("WARN ", x)
    sys.exit(1 if e else 0)


if __name__ == "__main__":
    main()
