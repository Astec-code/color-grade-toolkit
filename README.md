# Color Grade Toolkit

A Python colour-grading toolkit for footage, reels and Remotion renders:

* **20 film looks** (`looks/looks.json`) built from reference-still statistics
* **Match a reference** - grade a clip toward any still you give it
* **One LUT per project** (`scripts/project_lut.py`) so shots never jump
* **`.cube` export** for DaVinci Resolve, Premiere and CapCut
* Tuned LUTs in `luts/`

```bash
pip install -r requirements.txt
python scripts/grade.py --help
```

`SKILL.md` documents the workflow (it also works as a Claude Code skill).
