# Skyline After Dark: devlog

The development log of the co-op horror game Skyline After Dark: every version, what it added and which bugs it had.

**Read it here: https://shadhin-f.github.io/skyline-after-dark/**

**Get the game: https://shadhin-f.itch.io/skyline-after-dark**

A plain static page (HTML, CSS, a little JavaScript). No tracking, no cookies, nothing loaded from other sites.

## Adding a version

1. Put the pictures in `img/` as `.webp`: `name.webp` (1600 wide) and `name-s.webp` (800 wide).
2. Copy the first entry in `versions.py` and change it. The top of the file explains every field.
3. If the new version fixes an older bug, write its `id` next to that bug. The page then links the two.
4. Run `python build.py`. It writes `index.html` and stops if a picture or a link is missing.
5. Commit and push. GitHub Pages updates the site within a minute or two.

## Licences

Fonts: Cinzel (SIL Open Font License, see `fonts/Cinzel-OFL.txt`), Aileron and Old Typewriter (CC0). Lift textures: Poly Haven (CC0).
The texts, pictures and films show the game and belong to its author.
