#!/usr/bin/env python3
"""Where the designs are: art/ and its folders (used by the control panel, letter.py and xmas_card.py).

A design is <name>.svg plus its settings next to it (<name>.design.json, .letter.json, .card.json). It can be in art/
itself or in any folder below it: art/Christmas/2026/<name>.svg. Its G-code stays in gcode/<name>_pen*.gcode, so a
design's NAME must be unique over all folders: everything finds a design by its file name, wherever it is, and moving
it to another folder changes nothing else (its G-code, queue entries and favourite stay valid).
Folders starting with "_" or "." (art/_removed) don't count.
"""
import os
import re
import unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ART = os.path.normpath(os.path.join(ROOT, "art"))
EXTS = (".svg", ".design.json", ".letter.json", ".card.json")
MAX_DEPTH = 6


def walk():
    """(folder, file names) for art/ ("") and every folder below it, sorted, outer folders first."""
    out = []
    for d, dirs, files in os.walk(ART):
        dirs[:] = sorted((x for x in dirs if x[0] not in "_."), key=str.lower)
        rel = os.path.relpath(d, ART).replace(os.sep, "/")
        out.append(("" if rel == "." else rel, sorted(files)))
    return sorted(out, key=lambda x: (x[0].count("/") + bool(x[0]), x[0].lower()))


def folders():
    return [f for f, _ in walk()]


def full(folder):
    return os.path.join(ART, *folder.split("/")) if folder else ART


def find(svg):
    """The folder a design's SVG is in ("" = art/ itself), or None. The outermost one if the name is there twice."""
    return next((f for f, files in walk() if svg in files), None)


def check_folder(folder):
    """An existing folder, as walk() names it. ValueError if there is no such folder."""
    f = unicodedata.normalize("NFC", str(folder or "")).strip().strip("/")
    for x in folders():
        if unicodedata.normalize("NFC", x).lower() == f.lower():
            return x
    raise ValueError(f"No such folder: {folder}")


def clean_folder(folder):
    """A name for a new folder ("Christmas/2026"), or ValueError."""
    parts = [" ".join(p.split()) for p in unicodedata.normalize("NFC", str(folder or "")).strip().strip("/").split("/")]
    if len(parts) > MAX_DEPTH:
        raise ValueError(f"Folders can be at most {MAX_DEPTH} deep")
    for p in parts:
        if not p or len(p) > 60 or p[0] in "_." or not re.fullmatch(r"[\w .,&()+-]+", p):
            raise ValueError("Folder names: letters, numbers, spaces and . , & ( ) + - _ (not starting with _ or .), "
                             "up to 60 characters")
    return "/".join(parts)


def place(name, folder=None):
    """The directory to save design <name> in: where it already is, else the given (existing) folder, else art/."""
    at = find(name + ".svg")
    if at is None:   # the G-code files would overwrite each other on a disk that ignores capitals (macOS)
        for f, files in walk():
            for x in files:
                if x.lower() == (name + ".svg").lower():
                    raise FileExistsError(f"{'/'.join(y for y in ('art', f, x) if y)} already exists: use a name that differs in more than capitals")
    return full(at if at is not None else check_folder(folder))


def beside(svg, ext):
    """The path of a design's own file (.design.json, ...), next to its SVG; in art/ if there is no such design."""
    svg = os.path.basename(svg)
    return os.path.join(full(find(svg) or ""), os.path.splitext(svg)[0] + ext)
