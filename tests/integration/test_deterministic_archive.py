import hashlib
from pathlib import Path
import subprocess

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]


def _build_deterministic_archive(output_path: Path) -> str:
    git_proc = subprocess.Popen(
        [
            "git",
            "-C",
            str(REPO_ROOT),
            "archive",
            "--format=tar",
            "--prefix=takyon-audit-platform-test/",
            "HEAD",
        ],
        stdout=subprocess.PIPE,
    )
    assert git_proc.stdout is not None
    with output_path.open("wb") as out_file:
        gzip_proc = subprocess.Popen(["gzip", "-n", "-9"], stdin=git_proc.stdout, stdout=out_file)
        git_proc.stdout.close()
        gzip_rc = gzip_proc.wait()
        git_rc = git_proc.wait()
    assert git_rc == 0
    assert gzip_rc == 0
    return hashlib.sha256(output_path.read_bytes()).hexdigest()


@pytest.mark.integration
def test_git_archive_is_byte_for_byte_reproducible(tmp_path: Path) -> None:
    archive_a = tmp_path / "bundle-a.tar.gz"
    archive_b = tmp_path / "bundle-b.tar.gz"

    digest_a = _build_deterministic_archive(archive_a)
    digest_b = _build_deterministic_archive(archive_b)

    assert len(digest_a) == 64
    assert digest_a == digest_b
    assert archive_a.read_bytes() == archive_b.read_bytes()
