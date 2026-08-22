# License policy for this Skill

## Clean-room rule

The repository's own `SKILL.md`, Python scripts, examples, and documentation must be authored independently.
Do not copy implementation code, prose, prompts, or workflow text from third-party Agent Skill repositories.
General ideas such as "use LibreOffice headless to convert DOCX to PDF" are interoperability facts and may be implemented independently.

## Dependency rule

Prefer permissive Python libraries for in-process dependencies. System command-line programs may be invoked as independent tools,
but their own distribution obligations still apply if a built container image is distributed.

Avoid adding AGPL dependencies to the Python runtime without an explicit product/legal decision.

## Release checklist

1. Keep this repository's `LICENSE` as MIT.
2. Keep `THIRD_PARTY_NOTICES.md` current.
3. Generate an SBOM for every released container image.
4. Preserve Debian package copyright/license files in the image.
5. If distributing images containing GPL components, complete the required source/notice compliance workflow for those exact packages.
6. Run a license scanner in CI before public or commercial distribution.
