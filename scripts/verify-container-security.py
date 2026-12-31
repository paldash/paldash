#!/usr/bin/env python3
"""Assert the image/runtime conditions behind the scoped scanner dispositions."""
import importlib.util
import locale
import os
from pathlib import Path
import shutil
import stat


def unreadable(error):
    raise error


def main():
    assert os.getuid() != 0 and os.geteuid() != 0, 'Root runtime is unsupported'
    status = dict(line.split(':', 1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
    assert int(status['NoNewPrivs'].strip()) == 1, 'Privilege escalation must be disabled'
    assert int(status['CapEff'].strip(), 16) == 0, 'Runtime must have no effective capabilities'
    for command in ('mount', 'umount', 'nsenter', 'infocmp', 'systemd-homed', 'npm', 'npx',
                    'sqlite3', 'dpkg-source'):
        assert shutil.which(command) is None, f'Unexpected runtime tool: {command}'
    # glibc's CP1255 overflow needs a CP1255 locale; yi_US is the only one.
    for name in ('yi_US', 'yi_US.CP1255'):
        try:
            locale.setlocale(locale.LC_CTYPE, name)
        except locale.Error:
            continue
        raise AssertionError(f'Unexpected CP1255 locale: {name}')
    # orjson is uninstalled from the image: every release through 3.13.0 has
    # unfixed memory-safety advisories. palsav falls back to the json module.
    assert importlib.util.find_spec('orjson') is None, 'orjson is installed in the image'
    own = Path(__file__).resolve()
    for source in (own.parent, own.parent.parent / 'backend'):
        for path in source.rglob('*.py'):
            if path.resolve() != own:
                assert 'orjson' not in path.read_text(errors='replace').lower(), f'Dashboard code uses orjson: {path}'
    import palsav.json_tools  # noqa: F401  (must import without orjson)
    for directory in ('/usr', '/bin', '/sbin', '/lib', '/lib64'):
        for parent, dirs, files in os.walk(directory, followlinks=False, onerror=unreadable):
            for name in files:
                path = Path(parent, name)
                assert name != 'systemd-homed', 'systemd-homed is outside the supported image'
                assert not (name == 'Tar.pm' and path.parent.name == 'Archive'), 'Unexpected Archive::Tar'
                assert not (name == 'Source.pm' and path.parent.name == 'Dpkg'), 'Unexpected Dpkg::Source'
                if path.is_symlink():
                    continue
                info = path.stat()
                assert not info.st_mode & (stat.S_ISUID | stat.S_ISGID), f'Privileged file: {path}'
                assert 'security.capability' not in os.listxattr(path), f'File capability: {path}'
    print('Verified absent tools/modules and unprivileged runtime conditions')


if __name__ == '__main__':
    main()
