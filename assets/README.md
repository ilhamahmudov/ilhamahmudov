# Profile images

The images in the profile README, drawn in the same style as the portfolio site
(https://ilhamahmudov.github.io). They are saved in this repo so they load from GitHub itself,
which ad blockers don't block.

`skill-icons.svg` comes from skillicons.dev (https://github.com/tandpfun/skill-icons, MIT licence):
https://skillicons.dev/icons?i=python,postgres,js,html,css,kotlin,androidstudio,git,github,linux,pycharm

The others are made by `make_images.py`:

    python -m venv venv && venv/bin/pip install fonttools brotli
    venv/bin/python make_images.py FONT_DIR assets

`FONT_DIR` needs `ChakraPetch-Bold.ttf`, `ChakraPetch-SemiBold.ttf` and `IBMPlexSans.ttf`
(the variable font) from Google Fonts. To change a text, edit it in the script and run it again.

## Fonts

Each image embeds a small subset of Chakra Petch (Copyright 2018 The Chakra Petch Project Authors)
and IBM Plex Sans (Copyright 2017 IBM Corp., Reserved Font Name "Plex"), both under the
SIL Open Font License 1.1 (https://openfontlicense.org). Because the subsets are modified copies,
they are renamed "Profile Display" and "Profile Text", as the licence requires.

## Motion

The name glitches briefly every 8 seconds, the status square pulses, a faint scan line moves down
the header and the footer caret blinks. All of it stops when the viewer's device asks for reduced motion.
