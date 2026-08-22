# OpenOffice Skill

A clean-room, MIT-licensed aggregate Office skill for AgentHub Sandbox.

## Scope

- DOCX: create, inspect, edit, professional layout normalization.
- PPTX: create, inspect, edit, layout normalization and basic layout audit.
- XLSX: create, inspect, edit, reporting-style formatting and charts.
- PDF: create, inspect, merge, split, watermark/page-number overlay.
- Conversion: Pandoc conversions and LibreOffice headless Office-to-PDF/Office conversions.
- Quality loop: edit -> render to PDF -> render pages to PNG -> inspect -> revise.

## Runtime model

The unified AgentHub Sandbox image should provide system-level runtime:
`pandoc`, `libreoffice-nogui`, `poppler-utils`, and `fonts-noto-cjk`.

After the Skill is installed, run:

```bash
python3 auto/init.py
```

`auto/init.py` runs as the normal `sandbox` user. It never calls apt/sudo and never writes to
system directories. It checks system commands first and installs only missing Python packages
into:

```text
~/.sandbox-agent/runtime/open-office-skill/python
```

### Multi-architecture, offline-first installation

The initializer is multi-architecture aware:

1. Detect architecture via `platform.machine()` (`x86_64` -> `amd64`, `aarch64` -> `arm64`, others kept as-is).
2. **Offline-first**: install missing packages from the bundled `wheels/` directory
   (`wheels/any` is architecture-independent; `wheels/<arch>` holds platform wheels such as
   lxml / Pillow / charset-normalizer). No network needed.
3. **PyPI fallback**: if a local wheel is missing, the architecture is unknown, or the offline
   install fails, it automatically installs from PyPI.

Bundled wheels (Python 3.11, manylinux):

```text
wheels/any/     8 pure-Python wheels (~3.4 MB) — cross-architecture
wheels/amd64/   3 platform wheels (~12 MB) — x86_64
wheels/arm64/   3 platform wheels (~11 MB) — aarch64
```

Adding a new architecture: download wheels for it into `wheels/<arch>/` and re-run init; the
script picks the directory by the detected arch automatically. If the runtime Python version
changes, re-download the platform wheels for that Python version (pure-Python wheels in `any/`
remain valid).

Useful flags:

```bash
python3 auto/init.py --check-only     # non-mutating check
python3 auto/init.py --force-online   # skip local wheels, force PyPI
python3 auto/init.py --wheels-dir X   # custom wheels directory
```

Run the unit tests with:

```bash
python3 test/test_init_adaptive.py
```

## License design

The source in this repository is original and MIT licensed. Third-party runtime components are
not copied into this repository and keep their own licenses. See `THIRD_PARTY_NOTICES.md`.
