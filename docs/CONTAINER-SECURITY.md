# Container security dispositions — reviewed 10 December 2026

The first full image scan found 97 high/critical package attributions. Package-lock and Python requirement audits did not cover the base image's global npm tree or its Debian runtime. The runtime now uses upstream Python 3.11.16 on Debian trixie and copies only the Node executable from the frontend builder. The rebuilt image had no high/critical Node or Python package findings; 44 Debian attributions represented eight distinct advisories.

These remaining source-package matches are assessed below. They are **not described as patched Debian packages**. The supported image removes unused affected programs, refuses root startup, strips SUID/SGID bits and enforces `NoNewPrivs`. Compose also drops every capability. The native-codec, startup and `scripts/verify-container-security.py` checks precede the image scan in CI. The latter checks the actual image for affected tools/modules, privileged executables, file capabilities and runtime privilege settings; a failed check blocks publication.

The scanner dispositions in `.github/container-ignores.yaml` match only the exact reviewed Debian package PURLs, including versions and distribution. Following explicit owner approval, their expiry is renewed to **1 February 2027 at 00:00 UTC** (31 January at 16:00 Pacific). A different package/version, a new advisory, a failed runtime proof or expiry requires review and cannot inherit these dispositions. Suppressed findings remain in the JSON scan artifact. `ignore-unfixed` stays false.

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
  PURL, so all eleven findings come back in CI at once whatever the expiry says.
  Plan the base bump and this review together, as was done for 13.7 to 13.8.
- The base moved to `python:3.11.18-slim-trixie` on 11 December, one day after
  the review below. Confirm from the `container-vulnerabilities` scan artifact of
  a current `main` build that the scope is still these eleven entries.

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

The final image still requires its scan and runtime proof after every rebuild. A clean assessed gate is not a claim that custom native code has been proven memory-safe, or that unreviewed deployment changes are covered. The unfiltered and assessed local reports are retained with the other audit evidence under `/tmp/paldash-implementation-20260928/`.

Sources: [official Python image versions](https://github.com/docker-library/official-images/blob/master/library/python), [Debian's Python tarfile advisory and 3.11.16 fix](https://security-tracker.debian.org/tracker/CVE-2026-11940), and [Trivy's scoped/expiring filter format](https://trivy.dev/docs/v0.69/guide/configuration/filtering/).
