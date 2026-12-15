# Instruction for the maintainer of NorthDetect Toolkit

Prepared on 2026-12-07 and completed on 2026-12-08 by the NorthDetect Loader project (`~/loader-labb`). **Nothing in the Toolkit was changed from that project.** Everything below was found in isolated copies of the Toolkit: first commit `432df0d`, then `b2001e5`, and on 2026-12-08 `62abeb8`, the newest commit. Both patches are made against `62abeb8`. The owner of both projects decides when the entry is activated.

- [1. What to import](#1-what-to-import)
- [2. What the entry is](#2-what-the-entry-is)
- [3. Why ten tests do not pass](#3-why-ten-tests-do-not-pass)
- [4. What to change, test by test](#4-what-to-change-test-by-test)
- [5. What must not change](#5-what-must-not-change)
- [6. The phase of the entry](#6-the-phase-of-the-entry)
- [7. How to check the result](#7-how-to-check-the-result)
- [8. Decisions that belong to the owner](#8-decisions-that-belong-to-the-owner)

## 1. What to import

Three files in `~/loader-labb/handover/`:

| File | Content |
| --- | --- |
| `northdetect-external-tools.json` | The entry for the catalogue **External Tools** |
| `northdetect-loader.catalogue.patch` | The same entry as a patch for `app/resources/external_tools/catalogue.json`, made against commit `62abeb8`. It adds the entry at the end of the `tools` list and changes no other line |
| `northdetect-loader.toolkit-tests.patch` | The changes to three test files that let the ten tests describe the catalogue again. Section 4 says what they change, and section 7 what was checked with them |

Checked on 2026-12-08: `git apply --check` passes for both patches on a pristine copy of `62abeb8` and on the working folder of the Toolkit, which held 19 files changed by the maintainer session at that moment. Neither patch touches any of them.

Steps, in the root folder of the Toolkit, after checking that nobody else is working there:

```bash
git apply --check ~/loader-labb/handover/northdetect-loader.catalogue.patch
git apply ~/loader-labb/handover/northdetect-loader.catalogue.patch
git apply --check ~/loader-labb/handover/northdetect-loader.toolkit-tests.patch
git apply ~/loader-labb/handover/northdetect-loader.toolkit-tests.patch
```

If the catalogue has changed since `62abeb8`, the first patch refuses; then add the entry by hand, as the last object of the `tools` list. If one of the three test files has changed, the second patch refuses; then make the changes of section 4 by hand.

## 2. What the entry is

| Field | Value | Note |
| --- | --- | --- |
| `id`, `name` | `northdetect-loader`, NorthDetect Loader | |
| `category`, `subcategory` | Malware Analysis & Research, Loaders and decoy programs | The first entry in this category |
| `verification`, `last_verified` | `verified`, 2026-12-08 | The claims were checked against the project's own documentation, which is the source named |
| `workflow` | Four lines: build a reference program first, read the code, analyse a built program, and only then run a program with the demo payload in an isolated lab | The field exists in the Toolkit since the four web programs got their lists on 2026-12-07. It is optional and not among the fields that need a source |
| `assignments` | `training` | |
| `phases` | `manual-testing` | Proposed by the Loader project, see section 6 |
| `platforms` | `windows`, `linux` | The programs run on Windows; the builder is tested on Linux only |
| `interfaces` | `gui`, `cli` | The builder has both |
| `pricing`, `license`, `license_kind` | `free`; "No licence chosen yet; all rights reserved until the owner decides"; `proprietary` | There is no licence file |
| `difficulty` | `advanced` | |
| `own_tools` | `hashing`, `hex`, `entropy` | Each with a reason in `why_related` |
| `complements` | none | See section 6 |
| `website`, `documentation`, `download` | `https://github.com/jennie-cyber/northdetect-loader/…` | **The repository is not renamed yet.** Verify the addresses after the rename and before the entry is committed |

The validator of the catalogue accepts the entry without errors. Its safety text is in `when_not_suitable`: the system is not yours or you have no written permission, the lab is not isolated, or you need to stay undetected by antivirus.

## 3. Why ten tests do not pass

Measured in isolated copies, with the five test files of the catalogue and its page. The first two rows were measured again on 2026-12-08 on `62abeb8`, the newest commit:

| Run | Result |
| --- | --- |
| Without the entry | 164 passed, on `432df0d`, `b2001e5` and `62abeb8` |
| With the entry, tests unchanged | 154 passed, 3 failed, 7 errors, on all three commits; the same ten tests each time |
| With the entry, and only the fixed date in the test file moved to the day of verification (an experiment in the copy on `432df0d`, not a proposal to keep) | 157 passed, 7 failed |
| With the entry and the changes of the test patch, on `62abeb8` | 164 passed; see section 7 |

Two causes, and nothing else:

1. **A fixed date.** The seven errors come from one shared setup in `tests/test_external_web_security.py`. It loads the catalogue with `today=TODAY`, and `TODAY` is 2026-12-06. The entry was verified on 2026-12-08. The validator then refuses it, as it should: a verification date cannot lie in the future. So the setup stops before any test runs.
2. **Fixed lists of the four earlier entries.** Seven tests compare the whole catalogue with the four entries that existed when they were written: one in `tests/test_external_catalog.py`, one in `tests/test_ext002b.py` and five in `tests/test_external_web_security.py`. With a fifth entry, the comparison is no longer true.

No security control and no validation rule rejects the entry. The tests describe a catalogue that has grown.

## 4. What to change, test by test

Every change below keeps the assertions exact. None is relaxed to a subset check or removed.

| Test and line | Asserts today | Change that keeps the truth |
| --- | --- | --- |
| `tests/test_external_catalog.py`, line 52, `test_the_shipped_catalogue_is_valid_and_publishes_nothing_unverified` | The published ids are exactly the four web programs | The expected set gets `northdetect-loader`. Still exact equality |
| `tests/test_ext002b.py`, lines 94 to 96, `test_the_catalogue_filters_for_platform_cost_licence_and_level` | Every published entry is cross-platform; Windows, macOS and Linux give the same set; proprietary means Burp Suite only | `Cross-platform` is every entry except the loader; `macOS` is the four; `Windows` and `Linux` are all five; proprietary is Burp Suite and the loader (it has no licence, so its kind is proprietary). Worth adding: `by(difficulty="advanced") == {"northdetect-loader"}`. The other lines stay as they are: the loader is free, and on Windows and Linux "Compatible with my system" still equals "All platforms" |
| `tests/test_external_web_security.py`, the shared setup `load()` | `catalogue.load(DRAFT, today=TODAY, …)` | Load with a date that is not before the newest verification in the catalogue. `TODAY` stays for the four web entries, whose own assertion `last_verified == TODAY` is kept for them |
| Same file, line 65, `test_the_four_programs_are_valid_verified_and_complete` | The entries are exactly the four, each verified on `TODAY` with every requested field | Keep for the four, selected from a list of their ids. Add the loader with its own date, and check that it has every requested field too (it has) |
| Same file, line 78, `test_every_source_is_an_official_https_page_without_a_query` | Every source and address lies on a host in `OFFICIAL_HOSTS[entry.id]` | Add `"northdetect-loader": {"github.com"}`: its repository is its official source |
| Same file, line 101, `test_the_advisor_metadata_points_only_at_existing_things` | Every entry has a phase, own tools and at least one complement; a complement must exist and be mutual | Keep "a complement that is listed must exist and be mutual" for every entry. Require at least one complement only for the four web entries, because for the loader there is none: none of the four programs works together with it. The entry has a phase and own tools |
| Same file, line 166, `test_search_and_details_use_the_advisor_metadata` | The category Web Application Security holds every entry | It holds the four. Add that Malware Analysis & Research holds only the loader |
| Same file, line 234, `test_the_real_catalogue_opens_the_library_with_cards_search_and_details` | The shown cards are exactly the four | Exactly five. Keep the check that the category Web Application Security shows four, and add that Malware Analysis & Research shows one |

Two lines in `tests/test_external_web_security.py` become untrue for the catalogue as a whole and must be scoped to the four web programs, not deleted: line 68 (every entry is verified on `TODAY`) and line 101 (every entry has a complement). `OFFICIAL_HOSTS` grows by one row, and the comment on line 233 ("All four are listed") is rewritten with it.

After these changes the five test files should report **164 passed** again, or more if a test was added for the new entry. A useful addition: one test that the loader entry is published, has the phase `manual-testing`, the assignment `training`, no complement, and a source that covers every claim it makes.

**A reference patch.** `handover/northdetect-loader.toolkit-tests.patch` holds exactly these changes for `tests/test_external_catalog.py`, `tests/test_ext002b.py` and `tests/test_external_web_security.py`: 21 lines added and 9 replaced in eight places. Apply it, or make the changes by hand; both are the same change. The setup loads with `today=max(TODAY, LOADER_VERIFIED)`, and `LOADER_VERIFIED` is `date(2026, 12, 8)`.

## 5. What must not change

- `app/core/external_catalog.py`, the validator. It accepts the entry and rejects what it should reject.
- The rule that only verified entries are published, and that a verified entry needs a description, a website, a date and a source for every claim about platforms, interfaces, licence, cost and addresses.
- The rule that sources are official pages.
- Nothing may be changed only to make a test green. Concretely, none of these:

| Not allowed | Why |
| --- | --- |
| Removing an assertion or turning an exact comparison into "contains" | Hides that the catalogue changed |
| Giving the entry a complement it does not have | Would recommend a program that does not work together with it |
| Giving it a phase that does not fit, only to fill the field | The Tool Advisor would recommend it for the wrong work |
| Backdating the entry to 2026-12-06 | The verification was made on 2026-12-07 |
| Setting the entry to `unverified` so that it is not published and the tests pass | Hides the entry instead of describing it |
| Weakening the date rule in the validator | A future verification date is an error |

## 6. The phase of the entry

**Proposed: `manual-testing`.** It is in the vocabulary today (`PHASES` in `external_catalog.py`), and the information page then shows **Manual testing** under "Fits assessment phases" instead of `Unknown`.

Why this one: the tool is used by hand in an isolated lab. A person builds a program, starts it, looks at the window and writes down what Defender and the analysis show. That is manual work on one system, which is what the phase describes. The other phases name parts of a security review of a target or automated work in it (reconnaissance, traffic interception, traffic analysis, vulnerability discovery, automation, debugging, reporting), and the loader belongs to none of them.

Alternatives, for the owner to decide:

| Choice | Effect |
| --- | --- |
| `automation` | Also defensible: the builder automates compiling. But in the catalogue the phase means automated work in a review, which the tool does not do |
| No phase | Keeps `Unknown` on the page |
| A new phase in the vocabulary, for example `malware-analysis` | Describes it best, but changes `PHASES` in `external_catalog.py` and every file that lists the phases. That is a decision for the owner of the Toolkit |

The entry has **no complement**, and should not get one. The four other entries are tools for web application testing; none of them works together with a decoy loader.

## 7. How to check the result

1. The five test files: `python -m pytest -q tests/test_external_catalog.py tests/test_ui_external.py tests/test_ext002b.py tests/test_external_web_security.py tests/test_catalogue.py`. Expected: all pass, 164 or more.
2. The whole test suite of the Toolkit.
3. The area **External Tools**: a fifth card, NorthDetect Loader, in the category Malware Analysis & Research. Search for `loader` finds it. The platform filters find it for Windows and Linux, not for macOS or Cross-platform.
4. The information page: the tab **When to use** shows "Training and learning" and "Manual testing". The tab **Alternatives & Related Tools** shows "None listed" for alternative programs and for programs that complement it, and three own tools: Hash Generator, Hex Viewer, Entropy Analysis.
5. The validator's text for the entry, `catalogue.describe(entry)`, reads true for every line.

Points 3 to 5 were seen on 2026-12-07 in an isolated copy of commit `432df0d` with the entry applied: five cards, the loader alone in its category, four in Web Application Security, found by the search for `loader`, listed under Windows and Linux and not under macOS or Cross-platform. The page showed "Training and learning", "Manual testing", "None listed" twice on the tab **Alternatives & Related Tools**, and three buttons to the own tools: Hash Generator, Hex Viewer and Entropy Analysis. On 2026-12-08 the page was read again, in a copy of `62abeb8` with the entry as it is now: five cards, the loader alone in its category, "Verified 2026-12-08", and the four lines of `workflow` as bullets. Both times the window was drawn offscreen on Linux, so nobody has looked at it on a real screen, and the entry is not applied in the working folder of the Toolkit.

**What was checked with the two patches**, on 2026-12-08 in isolated copies of `62abeb8`:

| Check | Result |
| --- | --- |
| The five test files, with the entry and the changes of the test patch | 164 passed |
| A pristine copy with both patches applied | 164 passed, and the catalogue file and the three test files equal the checked copy |
| Both patches against the working folder of the Toolkit | `git apply --check` passes for both |
| Nine wrong states, each made by hand in the copy | Every one still fails its test; the list is below |

| Wrong state | Caught by |
| --- | --- |
| The entry set to `unverified`, so that it is not published | `test_the_shipped_catalogue_is_valid_and_publishes_nothing_unverified` |
| A complement invented for the loader | `test_the_advisor_metadata_points_only_at_existing_things` |
| The verification date of the loader changed | `test_the_four_programs_are_valid_verified_and_complete` |
| The source of the loader moved to another host | `test_every_source_is_an_official_https_page_without_a_query` |
| macOS added as a platform of the loader | `test_the_catalogue_filters_for_platform_cost_licence_and_level` |
| The licence kind of the loader changed | `test_the_catalogue_filters_for_platform_cost_licence_and_level` |
| A phase outside the vocabulary | The validator: the shared setup of `tests/test_external_web_security.py` refuses the catalogue |
| The loader without any phase | The validator, in the same setup |
| Another entry removed from the catalogue | The same setup, because the other entries still name it as a complement |

## 8. Decisions that belong to the owner

1. When the entry is applied and committed. The Loader project waits for an explicit approval before anything in the Toolkit is activated.
2. The phase: `manual-testing` as proposed, or another choice from section 6.
3. Whether the repository of the Loader is renamed before the entry is committed. The addresses in the entry name `northdetect-loader`, which does not exist yet.
4. Whether a licence is chosen for the Loader before the entry says anything else about it.
