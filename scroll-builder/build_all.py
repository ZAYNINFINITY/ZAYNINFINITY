#!/usr/bin/env python3
"""Runs both builders: Featured Projects scroll + About card/header/dividers/footer.

    pip install fonttools pillow
    python scroll-builder/build_all.py
"""
import runpy
from pathlib import Path
here = Path(__file__).resolve().parent
for script in ("build_scroll.py", "build_profile_ui.py"):
    runpy.run_path(str(here / script), run_name="__main__")
