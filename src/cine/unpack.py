"""Recover the media inputs for the card builder from the distributed offline page."""
import base64
import re
from pathlib import Path

root = Path(__file__).resolve().parent
page = (root.parent.parent / "index.html").read_text(encoding="utf-8")
for tag, filename in (("gifdata", "editor-gif.bin"), ("jpgdata", "poster.jpg"), ("mp4data", "cinebase.mp4"), ("widegif", "wide-editor.bin"), ("widejpg", "wideposter.jpg"), ("widemp4", "widebase.mp4"),
                      ("portraitCover", "cine-cover.bin"), ("wideCover", "wide-cover.bin"),
                      ("portraitPlane", "cine-planes.bin"), ("widePlane", "wide-planes.bin"),
                      ("portraitFilm", "cine-pendant.mp4"), ("wideFilm", "wide-pendant.mp4")):
    payload = re.search(fr'<script id="{tag}" type="application/octet-stream">([^<]+)</script>', page)
    if not payload:
        if tag in ('portraitCover','wideCover','portraitPlane','widePlane','portraitFilm','wideFilm'):
            continue  # Earlier distributions did not include the carriage shot.
        raise ValueError(tag)
    target = root / filename
    if target.exists():
        print("Keeping", target.name)
        continue
    target.write_bytes(base64.b64decode(payload[1], validate=True))
