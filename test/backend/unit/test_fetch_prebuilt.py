"""
scripts/fetch-prebuilt.sh: "ok" means that the files of the lock are the ones in place.

It used to trust a note of what it had fetched. Going to a branch with another lock and back, it
said "ok" and left the other branch's firmware where it was.

No network: the locks name files on this disk.
"""
import hashlib
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / 'scripts' / 'fetch-prebuilt.sh'

pytestmark = pytest.mark.skipif(
    not (shutil.which('bash') and shutil.which('curl') and shutil.which('sha256sum')),
    reason='needs bash, curl and sha256sum')


class Repo:
    def __init__(self, tmp: Path):
        self.served, self.root = tmp / 'served', tmp / 'root'
        self.served.mkdir()
        self.root.mkdir()

    def firmware(self, name: str, data: bytes) -> str:
        path = self.served / name
        path.write_bytes(data)
        return self._entry('file', path, 'prebuilt/board/firmware.bin')

    def archive(self, name: str, files: dict[str, bytes]) -> str:
        top = self.served / name
        top.mkdir()
        for file, data in files.items():
            (top / file).write_bytes(data)
        path = self.served / f'{name}.tar.gz'
        with tarfile.open(path, 'w:gz') as tar:
            tar.add(top, arcname=name)
        return self._entry('tar', path, 'prebuilt/qemu')

    @staticmethod
    def _entry(kind: str, path: Path, dest: str) -> str:
        return f'{kind} {path.as_uri()} {hashlib.sha256(path.read_bytes()).hexdigest()} {dest}'

    def fetch(self, *entries: str, args: tuple[str, ...] = ()) -> list[str]:
        """What the script did with each entry of the lock: 'ok' or 'fetch'."""
        lock = self.served / 'lock'
        lock.write_text('# a lock\n' + '\n'.join(entries) + '\n')
        env = {**os.environ, 'PREBUILT_ROOT': str(self.root), 'PREBUILT_LOCK': str(lock)}
        run = subprocess.run(['bash', str(SCRIPT), *args], env=env, capture_output=True, text=True)
        assert run.returncode == 0, run.stderr
        return [line.split()[0] for line in run.stdout.splitlines() if line.startswith(('ok ', 'fetch '))]

    def read(self, path: str) -> bytes:
        return (self.root / 'prebuilt' / path).read_bytes()


@pytest.fixture
def repo(tmp_path):
    return Repo(tmp_path)


def test_a_firmware_is_fetched_once(repo):
    entry = repo.firmware('v1.bin', b'one')
    assert repo.fetch(entry) == ['fetch']
    assert repo.fetch(entry) == ['ok']
    assert repo.fetch(entry, args=('--force',)) == ['fetch']


def test_going_back_to_an_earlier_lock_brings_its_files_back(repo):
    old = [repo.firmware('v1.bin', b'one'), repo.archive('qemu-1', {'lib.so': b'lib one'})]
    new = [repo.firmware('v2.bin', b'two'), repo.archive('qemu-2', {'lib.so': b'lib two'})]
    for lock, firmware, lib in ((old, b'one', b'lib one'), (new, b'two', b'lib two'), (old, b'one', b'lib one')):
        assert repo.fetch(*lock) == ['fetch', 'fetch']
        assert (repo.read('board/firmware.bin'), repo.read('qemu/lib.so')) == (firmware, lib)
        assert repo.fetch(*lock) == ['ok', 'ok']


def test_a_file_that_is_gone_or_changed_is_fetched_again(repo):
    lock = [repo.firmware('v1.bin', b'one'), repo.archive('qemu-1', {'lib.so': b'lib', 'rom.bin': b'rom'})]
    repo.fetch(*lock)
    (repo.root / 'prebuilt/qemu/rom.bin').unlink()
    assert repo.fetch(*lock) == ['ok', 'fetch']
    (repo.root / 'prebuilt/board/firmware.bin').write_bytes(b'half')
    assert repo.fetch(*lock) == ['fetch', 'ok']


def test_two_archives_with_a_license_each_are_not_fetched_for_ever(repo):
    lock = [repo.archive('esp32', {'a.so': b'a', 'COPYING': b'GPL', 'SOURCE.txt': b'commit 1'}),
            repo.archive('rp2350', {'b': b'b', 'COPYING': b'GPL, another file', 'SOURCE.txt': b'commit 2'})]
    assert repo.fetch(*lock) == ['fetch', 'fetch']
    assert repo.fetch(*lock) == ['ok', 'ok']
    assert (repo.read('qemu/SOURCE-esp32.txt'), repo.read('qemu/SOURCE-rp2350.txt')) == (b'commit 1', b'commit 2')


def test_the_note_of_the_earlier_script_is_not_trusted(repo):
    entry = repo.archive('qemu-1', {'lib.so': b'lib'})
    repo.fetch(entry)
    record = next((repo.root / 'prebuilt/.fetched').iterdir())
    record.write_text(entry.split()[2] + '\n')
    assert repo.fetch(entry) == ['fetch']
    assert repo.fetch(entry) == ['ok']
