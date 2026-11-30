from pathlib import Path
import subprocess

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMIT_MSG_HOOK = REPO_ROOT / ".githooks" / "commit-msg"
PRE_PUSH_HOOK = REPO_ROOT / ".githooks" / "pre-push"


@pytest.mark.unit
@pytest.mark.parametrize(
    "message",
    [
        "feat: add read-only IAM posture collector",
        "fix(vault): enforce WORM object lock (#13666987485)",
        "feat(api)!: breaking schema update",
        "ci(governance): add security and test stack",
        "revert: undo temporary staging toggle",
    ],
)
def test_commit_msg_hook_accepts_valid_conventional_commits(tmp_path: Path, message: str) -> None:
    msg_file = tmp_path / "COMMIT_EDITMSG"
    msg_file.write_text(f"{message}\n\nOptional body line.\n", encoding="utf-8")
    result = subprocess.run([str(COMMIT_MSG_HOOK), str(msg_file)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.unit
@pytest.mark.parametrize(
    "message",
    [
        "update readme",
        "WIP",
        "Feat: capitalized type",
        "feat:missing space",
        "feature: invalid conventional type",
        "feat(): empty scope",
    ],
)
def test_commit_msg_hook_rejects_non_conventional_commits(tmp_path: Path, message: str) -> None:
    msg_file = tmp_path / "COMMIT_EDITMSG"
    msg_file.write_text(f"{message}\n", encoding="utf-8")
    result = subprocess.run([str(COMMIT_MSG_HOOK), str(msg_file)], capture_output=True, text=True)
    assert result.returncode != 0


@pytest.mark.unit
@pytest.mark.parametrize(
    "branch",
    [
        "feat/13666988532-cloudformation-collector",
        "fix/iam-read-only-policy",
        "ci/13666987485-security-and-testing-stack",
        "docs/ss712-cross-map",
        "main",
    ],
)
def test_pre_push_hook_accepts_valid_branches(branch: str) -> None:
    payload = (
        f"refs/heads/{branch} {'1' * 40} refs/heads/{branch} {'0' * 40}\n"
    )
    result = subprocess.run(
        [str(PRE_PUSH_HOOK)],
        input=payload,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


@pytest.mark.unit
@pytest.mark.parametrize(
    "branch",
    [
        "my-branch",
        "patch-1",
        "feature/wrong-prefix",
        "FEAT/uppercase",
        "fix/",
        "chore/-leading-dash",
    ],
)
def test_pre_push_hook_rejects_invalid_branches(branch: str) -> None:
    payload = (
        f"refs/heads/{branch} {'1' * 40} refs/heads/{branch} {'0' * 40}\n"
    )
    result = subprocess.run(
        [str(PRE_PUSH_HOOK)],
        input=payload,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
