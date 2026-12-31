# Container security dispositions — reviewed 31 December 2026

The first full image scan found 97 high/critical package attributions. Package-lock and Python requirement audits did not cover the base image's global npm tree or its Debian runtime. The runtime now uses upstream Python 3.11.16 on Debian trixie and copies only the Node executable from the frontend builder. The rebuilt image had no high/critical Node or Python package findings; 44 Debian attributions represented eight distinct advisories.

These remaining source-package matches are assessed below. They are **not described as patched Debian packages**. The supported image removes unused affected programs, refuses root startup, strips SUID/SGID bits and enforces `NoNewPrivs`. Compose also drops every capability. The native-codec, startup and `scripts/verify-container-security.py` checks precede the image scan in CI. The latter checks the actual image for affected tools/modules, privileged executables, file capabilities and runtime privilege settings; a failed check blocks publication.

The scanner dispositions in `.github/container-ignores.yaml` match only the exact reviewed package PURLs: Debian packages with version and distribution, and since the 31 December review one PyPI package, `pkg:pypi/orjson@3.13.0`. Following explicit owner approval, their expiry is renewed to **1 February 2027 at 00:00 UTC** (31 January at 16:00 Pacific). A different package/version, a new advisory, a failed runtime proof or expiry requires review and cannot inherit these dispositions. Suppressed findings remain in the JSON scan artifact. `ignore-unfixed` stays false.

**Renewal prepared 24 December 2026 and completed 31 December 2026 (not yet
merged; needs owner approval like the earlier ones).** Ten of the eleven
dispositions were rechecked against the Debian security tracker on 24 December.
Trixie is still 13.8 and has no fixed version
for any of them in trixie, trixie-security or proposed-updates (`<no-dsa>`, or
`<postponed>` for perl), so the reasons below still hold and their expiry moves
to **1 May 2027 at 00:00 UTC** (30 April at 17:00 Pacific). Nothing was added to
the scope and no package, version or distribution changed.

[CVE-2026-54369](https://security-tracker.debian.org/tracker/CVE-2026-54369)
(acl) was left out of that renewal because Debian says it will be fixed in
unstable first and then in a point release. It was rechecked on 31 December
2026: trixie is still 13.8 and still ships acl 2.3.2-2, marked vulnerable and
`<no-dsa>`; the fix exists only in forky and sid (2.4.0-2). No fixed `libacl1`
can be installed in this image, so the entry is renewed to the same **1 May 2027
at 00:00 UTC** with its mitigation unchanged. It is still mitigated, not patched.
When a point release carries the fix, drop the entry instead of renewing it. Two
more things to check at the same time:

- A Debian 13.9 point release changes the `distro=debian-13.8` qualifier in every
  Debian PURL, so all of those findings come back in CI at once whatever the
  expiry says. Plan the base bump and this review together, as was done for 13.7
  to 13.8.
- The base moved to `python:3.11.18-slim-trixie` on 11 December, one day after
  the 10 December review. The scan artifact of
  [CI run 52798555996](https://github.com/paldash/paldash/actions/runs/52798555996)
  (30 December, Debian 13.8) answers this: the eleven entries still suppress the
  same 47 advisory/PURL pairs, and the scan reported new findings on top of them.

**Review of 31 December 2026 (not yet merged; needs owner approval).** That
30 December scan failed, as it should: it reported five Debian advisories with no
disposition (dpkg, glibc and three in SQLite), so the "Container image" job fails
on every pull request until they are fixed or assessed. A scan of a local build
of the same Dockerfile on 31 December, with the same Trivy version and settings
as CI, reported a sixth,
[CVE-2026-159452](https://security-tracker.debian.org/tracker/CVE-2026-159452)
in SQLite. All six Debian tracker pages were read on 31 December. Trixie has no
fixed version for any of them and marks each `<no-dsa>` (minor issue); two of the
SQLite ones are unfixed even in sid. None can be patched by `apt-get upgrade`
today, so each is assessed in the table below from what the built image contains:
no `sqlite3` shell, no `dpkg-source` or `Dpkg::Source` modules, only the `C`,
`C.utf8` and `POSIX` locales, and a schema with no FTS5 tables. They are assessed
as not reachable from the dashboard; they are **not described as patched**. The
six dispositions use the same exact-PURL scope and the same 1 May 2027 expiry as
the renewed ones. `scripts/verify-container-security.py` now also fails the build
if the `sqlite3` shell, `dpkg-source`, `Dpkg::Source` or a `yi_US` locale appears
in the image. It cannot check the schema; the absence of FTS5 tables and of
user-supplied SQL was established by reading the backend, and a change there
needs this review again.

**orjson: an accepted risk that the owner has to choose (31 December 2026).** The
same scans report three advisories in `orjson` 3.13.0, the first Python findings
since the September rebuild: CVE-2026-120506 (critical), CVE-2026-111186 and
CVE-2026-111182 (high). 3.13.0 is the latest release and none of the advisories
lists a patched version, so there is nothing to upgrade to. These are memory
corruption bugs in code that is installed and importable, so they are **not**
called unreachable here. What was measured, in the built image:

- No file under `/app/backend` or `/app/scripts` mentions `orjson`. The backend
  serializes with the standard `json` module and FastAPI's default response.
- Two installed modules reference it. `palsav/json_tools.py` imports it when
  `palsav` is imported, so the library is loaded in the backend process, and
  calls it in two places: `orjson.dumps(data, default=..., option=OPT_NON_STR_KEYS
  [| OPT_INDENT_2] [| OPT_SERIALIZE_NUMPY])` in `dump()` and `orjson.loads(buf)` in
  `load()`. Their only callers are `convert_sav_to_json` and `convert_json_to_sav`
  in `palsav/commands/convert.py`, the `palsav convert` command. The dashboard
  imports `palsav.core`, `.gvas`, `.paltypes`, `.archive` and `.rawdata` only and
  never calls the converter. `fastapi/responses.py` has `ORJSONResponse`, which no
  route uses.
- So no web request reaches `orjson.dumps()` or `orjson.loads()`. The remaining
  path is an operator running `/usr/local/bin/palsav` inside the container by
  hand, on a save or JSON file they chose. That path is real: `dump()` on a save
  tree serializes nested arrays and lists of strings and numbers, which is the
  input the two `dumps()` advisories describe. Both name the compact serializer,
  which `dump()` uses only with `--minify-json`; whether the indented one is
  affected was not established.

The owner's two options:

1. **Accept, with the three dated dispositions** in `.github/container-ignores.yaml`
   (same 1 May 2027 expiry). `scripts/verify-container-security.py` now fails the
   build if any dashboard source mentions `orjson` or if another installed module
   starts referencing it. Operators should not run `palsav convert` in the
   container on files from someone else until a fixed release is installed. The
   PURL has no distribution qualifier, so these three do not come back at Debian
   13.9; they come back when the orjson version changes, or at expiry.
2. **Remove orjson from the image and drop the three dispositions.**
   `json_tools.py` falls back to the standard `json` module when the import
   fails. With orjson uninstalled from the 31 December build, `palsav` imported,
   `fastapi.responses` loaded and `scripts/smoke-native.py` passed; `pip check`
   then reports that `palsav-flex` requires orjson. This was a one-off check, not
   a change: it needs a Dockerfile step after the wheel install, the removal from
   `backend/requirements.txt` and `constraints.txt`, the `ORJSON_IGNORES` block
   out of `audit.yml`, and a maintainer run of the integration tests.

The dispositions are prepared as option 1 so that the scan can pass; merging them
is the owner's approval of that choice. Either way, delete them as soon as a
fixed orjson is installed.

The 10 December review rechecked all eleven Debian advisory pages linked below.
Stable trixie still has no fixed version for any of them: Debian marks each
`<no-dsa>` (minor issue), or `<postponed>` for perl. The base moved from Debian
13.7 to 13.8 with the same package versions, so the eight existing dispositions
changed only their PURL distribution qualifier and expiry. The image from
[CI run 48157252644](https://github.com/paldash/paldash/actions/runs/48157252644)
passed the native-codec and runtime-proof steps. Its scan reported 47
advisory/PURL pairs: the 44 reviewed pairs, unchanged apart from the
distribution, and three new SQLite advisories in `libsqlite3-0`, assessed in the
table below. Those three are not reachable from the dashboard; they are not
described as patched. Following explicit owner approval, all eleven expire on the
date above.

The 12 October review rechecked all eight Debian advisory pages linked below.
Stable trixie still has no fixed versions for these entries; the absent-tool
assessments and the libacl mitigation remain applicable. The fresh image from
[CI run 38309263177](https://github.com/paldash/paldash/actions/runs/38309263177)
passed the native-codec and runtime-proof steps, and its 44 reviewed advisory/PURL
pairs exactly matched the existing scope. No advisory, package, version or
distribution was added to that scope. The renewal changes only the review date
and expiry; it does not claim the remaining packages are patched. Reassess before
expiry and remove each exception when a stable fix is installed and verified.

The preceding scan correctly blocked publication on **four new package entries**
from two advisories: [PCRE2 CVE-2026-103111](https://security-tracker.debian.org/tracker/CVE-2026-103111)
and [OpenSSL CVE-2026-84782](https://security-tracker.debian.org/tracker/CVE-2026-84782).
Debian provides fixes at `10.46-1~deb13u3` and `3.5.7-1~deb13u3`, respectively.
The published image contains those patched versions; they were not added
to the exceptions. CI pulls the reviewed base digests and rebuilds the runtime stage
on every build so a cached package-install layer cannot hide available updates.
The resulting image passed the native/runtime proof and full scan. Both checks
remain required for every rebuild.

Base images are now pinned by digest, with weekly Dependabot proposals for
digest refreshes and patch releases. CI rejects an unpinned base, a changed
runtime/distribution family or mismatched Python stages. Debian security updates
remain enabled inside the pinned base. All three supplied Compose files pin the
reviewed dashboard image and explicitly drop capabilities and prevent privilege
escalation. See [the image update procedure](DEPLOYMENT.md#image-pins-and-updates).

| Advisory | Evidence and disposition |
|---|---|
| [CVE-2026-76642](https://security-tracker.debian.org/tracker/CVE-2026-76642) | Failed mount-helper handling. The `mount` executable is removed, and the dashboard does not run privileged mount operations. The same source-package advisory is repeated across nine binary packages. |
| [CVE-2026-78408](https://security-tracker.debian.org/tracker/CVE-2026-78408) | `nsenter --join-cgroup` leaks a descriptor opened by a privileged operator. `nsenter` is removed. |
| [CVE-2026-78409](https://security-tracker.debian.org/tracker/CVE-2026-78409) | Privileged `X-mount.subdir` handling. The mount executable is removed. |
| [CVE-2026-78410](https://security-tracker.debian.org/tracker/CVE-2026-78410) | Restricted SUID bind-mount handling. The mount executable is removed and no SUID/SGID executable remains. |
| [CVE-2025-69720](https://security-tracker.debian.org/tracker/CVE-2025-69720) | Debian identifies `analyze_string` in `progs/infocmp.c`. The `infocmp` executable is removed; retaining the sibling terminfo library does not include that program. |
| [CVE-2026-16742](https://security-tracker.debian.org/tracker/CVE-2026-16742) | The issue concerns the `systemd-homed` daemon. That daemon is absent; the image contains sibling `libsystemd0`/`libudev1` packages. |
| [CVE-2026-9538](https://security-tracker.debian.org/tracker/CVE-2026-9538) | Perl `Archive::Tar` processes an attacker-controlled size. That module is absent from the image's minimal `perl-base` installation. |
| [CVE-2026-54369](https://security-tracker.debian.org/tracker/CVE-2026-54369) | **Mitigated, not patched.** The vulnerable pathname ACL functions require a privileged caller acting on attacker-controlled paths. The supported application runs as its ordinary filesystem owner, rejects root startup, has no effective capabilities or privileged executables, and cannot gain privileges across exec. Python and Node do not link libacl; no privileged ACL service or caller is supplied. This assessment does not cover an operator modifying the image to run privileged tools or overriding its startup protections. Debian has deferred the stable-package fix; replace this disposition with a patched stable package when available. |
| [CVE-2026-119373](https://security-tracker.debian.org/tracker/CVE-2026-119373) | FTS5 `fts5MergeRowidLists()` overflow, reached by populating a `detail=none` FTS5 table and running a prefix `MATCH`. The dashboard's schema has no FTS5 or other virtual tables, and it never executes SQL text supplied by a user. |
| [CVE-2026-119374](https://security-tracker.debian.org/tracker/CVE-2026-119374) | FTS5 `fts5DoSecureDelete()` overflow, reached by deleting from a crafted database's corrupted FTS5 index with secure-delete enabled. The only database the dashboard opens besides its own is in `statebackup.py restore`, an operator-run command (not a web route) that reads snapshots the dashboard wrote to its own backup folder. Anyone able to plant a file there can already replace `dashboard.db`. |
| [CVE-2026-119379](https://security-tracker.debian.org/tracker/CVE-2026-119379) | Session-extension `sqlite3changeset_apply()` overflow from a crafted changeset. Python's `sqlite3` module has no session or changeset API, the frontend does not use SQLite, and nothing loads SQLite extensions. |
| [CVE-2026-119586](https://security-tracker.debian.org/tracker/CVE-2026-119586) | Command injection in the `sqlite3` command-line shell: `.recover` on a crafted database emits a `.shell`/`.system` line that runs when the output is piped back into the shell. The shell is a separate Debian package (`sqlite3`) and is not installed; the image has only the `libsqlite3-0` library, which Python's `sqlite3` module links. The runtime gate asserts the shell is absent. |
| [CVE-2026-154739](https://security-tracker.debian.org/tracker/CVE-2026-154739) | FTS5 `fts5ExprNearIsMatch()` overflow, reached by an attacker who can execute SQL: an FTS5 table with `pgsz=65536` and a `NEAR` query. Debian's library is built with FTS5, so this rests on the application: every `CREATE TABLE` in the backend is an ordinary table, no statement uses `MATCH`, and the statements that build SQL text (in `accounts.py`, `audit.py`, `db.py`, `schedule.py` and `statebackup.py`) do it from table names, column names and clauses fixed in the code, with values bound as parameters. Unfixed in sid as well. |
| [CVE-2026-154740](https://security-tracker.debian.org/tracker/CVE-2026-154740) | FTS5 `fts5MergePrefixLists()` overflow from a crafted FTS5 index (a malicious database file, or SQL that builds one) and a prefix `MATCH`. Same evidence as CVE-2026-154739 for SQL, and as CVE-2026-119374 for database files: the only foreign database opened is in `statebackup.py restore`, operator-run and not a web route. A planted snapshot could carry an FTS5 table and a trigger that queries it, but planting one needs write access to the dashboard's backup folder, and anyone with that can already replace `dashboard.db`. Unfixed in sid as well. |
| [CVE-2026-159452](https://security-tracker.debian.org/tracker/CVE-2026-159452) | FTS5 `fts5PoslistFilterCallback()` overflow from a crafted FTS5 index or written shadow tables and a column-filtered `MATCH`. Same evidence and the same limit as CVE-2026-154740. First reported by the 31 December local scan, not by the 30 December CI run. |
| [CVE-2026-146838](https://security-tracker.debian.org/tracker/CVE-2026-146838) | glibc sets `MB_CUR_MAX` to 1 for the CP1255 charset, so `wcrtomb()`/`wcsrtombs()` can overflow a buffer sized from it. It needs a process running in a CP1255 locale, and `yi_US` is the only one. The image has no `locales` package: `locale -a` lists `C`, `C.utf8` and `POSIX`, `/usr/share/i18n` does not exist, and `setlocale` to `yi_US` fails. The runtime uses `C.UTF-8` and nothing in the dashboard sets a locale. The `CP1255` gconv module that `libc6` ships is a converter, not a locale. The runtime gate asserts `yi_US` cannot be selected. Reported for `libc6` and `libc-bin`. |
| [CVE-2026-91094](https://security-tracker.debian.org/tracker/CVE-2026-91094) | Directory traversal in `dpkg-source` when unpacking a crafted 3.0 (quilt) source package. `dpkg-source` and the `Dpkg::Source` Perl modules belong to `dpkg-dev` and `libdpkg-perl`, which are not installed; the image has only the `dpkg` binary package, and the dashboard unpacks no Debian packages at runtime. The runtime gate asserts both are absent. |
| [CVE-2026-120506](https://github.com/advisories/GHSA-x24x-6cph-g679) | **Accepted, not patched** (orjson, critical). The compact serializer in `orjson.dumps()` can write past its buffer when closing nested arrays. No dashboard code calls orjson; the callers in the image are `palsav convert`, run by hand by an operator, and FastAPI's unused `ORJSONResponse`. See the orjson section above for the evidence, the limit of it and the alternative. |
| [CVE-2026-111186](https://github.com/advisories/GHSA-gxwc-9pfr-x84p) | **Accepted, not patched** (orjson, high). `orjson.dumps()` heap overflow when the compact serializer writes a list of strings followed by numbers. Same callers and same disposition as CVE-2026-120506. |
| [CVE-2026-111182](https://github.com/advisories/GHSA-8w9h-qcf8-jg86) | **Accepted, not patched** (orjson, high). `orjson.loads()` reuses a cached object key on a 64-bit hash match without comparing the strings, so a colliding key can put a value in the wrong field. The only `loads()` caller in the image is `palsav convert` reading a JSON file the operator supplies; request bodies are parsed by Starlette and Pydantic, not orjson, and the dashboard makes no authorization decision from orjson output. |

The final image still requires its scan and runtime proof after every rebuild. A clean assessed gate is not a claim that custom native code has been proven memory-safe, or that unreviewed deployment changes are covered. The unfiltered and assessed local reports are retained with the other audit evidence under `/tmp/paldash-implementation-20260928/`.

Sources: [official Python image versions](https://github.com/docker-library/official-images/blob/master/library/python), [Debian's Python tarfile advisory and 3.11.16 fix](https://security-tracker.debian.org/tracker/CVE-2026-11940), and [Trivy's scoped/expiring filter format](https://trivy.dev/docs/v0.69/guide/configuration/filtering/).
