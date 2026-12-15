# Handover to NorthDetect Toolkit: status of the files

**Superseded on 2026-12-08. Do not apply any of the four files.**

The owner decided that every program NorthDetect develops belongs under **Built-in Tools** of NorthDetect Toolkit, also when it has its own repository. **External Tools** is for programs of other makers only. NorthDetect Loader is to stand in the category *Security Research & Lab Tools*.

| File | Made for | Status |
| --- | --- | --- |
| `northdetect-external-tools.json` | An entry in the External Tools catalogue | Superseded. Its description, use cases, safety texts and limitations are reused in the descriptor for Built-in Tools |
| `northdetect-loader.catalogue.patch` | The catalogue file of the Toolkit, commit `62abeb8` | Superseded. Do not apply |
| `northdetect-loader.toolkit-tests.patch` | Three test files of the External Tools area | Superseded. Do not apply |
| `toolkit-maintainer-instruction.md` | The maintainer of the Toolkit | Superseded as an instruction. Kept as the record of a check that was made in an isolated copy; parts of its checklists are reused |

What replaces them is prepared in the project's internal masterplan, which is kept outside the repository (phase 5): a descriptor for the program and a common model for standalone programs and extensions in the Toolkit. The Toolkit itself is changed only in its own session.
