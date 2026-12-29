# Third-party notices

`ags-open-office-skill` itself is clean-room original code released under the MIT License.
It does not contain source code, prompt text, workflow text, or documentation copied from Anthropic
Skills, appautomaton/document-SKILLs, or other third-party Agent Skill repositories.

The Skill interoperates with independent third-party packages and command-line programs. Those
components remain under their own licenses and are not relicensed by this repository.

## Locked Python runtime

| Component | Version | Purpose | License |
| --- | ---: | --- | --- |
| python-docx | 1.2.0 | DOCX create/edit | MIT |
| python-pptx | 1.0.2 | PPTX create/edit | MIT |
| openpyxl | 3.1.5 | XLSX create/edit | MIT |
| pypdf | 5.9.0 | PDF structural operations | BSD-3-Clause |
| ReportLab | 4.4.9 | PDF generation/overlay | BSD |
| Pillow | 12.3.0 | Image support | MIT-CMU |
| lxml | 6.1.1 | OOXML/XML dependency | BSD-3-Clause |
| typing_extensions | 4.16.0 | Python typing compatibility | PSF-2.0 |
| XlsxWriter | 3.2.9 | python-pptx dependency | BSD-2-Clause |
| et_xmlfile | 2.0.0 | openpyxl dependency | MIT |
| charset-normalizer | 3.4.7 | ReportLab dependency | MIT |

The lock is intentional: it reduces dependency/license drift between releases.

## System runtime dependencies

These are expected to be provided by the Sandbox image and invoked as separate executables.

| Component | Purpose | License family |
| --- | --- | --- |
| Pandoc | document format conversion | GPL-2.0-or-later |
| LibreOffice | headless Office conversion/rendering | MPL-2.0 / LGPL family and component-specific notices |
| Poppler utilities | PDF information/rendering | GPL family |
| Noto CJK fonts | CJK font coverage | SIL Open Font License |
| Liberation fonts | Office-compatible Latin font metrics | SIL Open Font License |

## Deliberately excluded

PyMuPDF/MuPDF is intentionally not used because its AGPL/commercial dual-licensing model adds a
strong-copyleft/commercial licensing decision that is unnecessary for this Skill. PDF rendering is
performed by the image-level Poppler executable instead.

## Distribution note

If you distribute a prebuilt Docker image containing system packages, comply with the license,
notice, and source-code obligations of those packages separately. Releasing this Skill under MIT
does not relicense system packages.

Before public/commercial release, generate an SBOM and run your normal OSS/license-compliance scan
against the exact Docker image and Python lock shipped in that release.
