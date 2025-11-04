#!/usr/bin/env python3
"""
cw - Codex worktree helper.

This utility centralises git worktrees under a shared base directory and offers
handy commands for creating, listing, removing, navigating, and launching the
Codex CLI inside those worktrees.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, TextIO


DEFAULT_BASE_DIR = Path(
    os.environ.get(
        "CW_BASE_DIR",
        str(Path.home() / "Desktop" / "Development" / "worktrees"),
    )
).expanduser()


class CwError(Exception):
    """Raised for recoverable cw failures."""


@dataclass
class RepoContext:
    repo_root: Path
    slug: str
    remote: Optional[str]
    bucket: Path


def _run_git(
    repo_root: Path,
    args: Sequence[str],
    *,
    check: bool = True,
    capture_output: bool = True,
) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        text=True,
        capture_output=capture_output,
    )
    if check and result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip()
        if not message:
            message = f"git {' '.join(args)} failed"
        raise CwError(message)
    return result


def _command_exists(executable: str) -> bool:
    expanded = os.path.expanduser(executable)
    if os.path.isabs(expanded) or os.sep in executable or (
        os.altsep and os.altsep in executable
    ):
        candidate = Path(expanded)
        return candidate.exists() and os.access(candidate, os.X_OK)
    return shutil.which(executable) is not None


def _resolve_base_dir(base_override: Optional[str]) -> Path:
    base_dir = Path(base_override).expanduser() if base_override else DEFAULT_BASE_DIR
    base_dir = base_dir.resolve()
    return base_dir


def _ensure_base_dir(base_dir: Path) -> None:
    base_dir.mkdir(parents=True, exist_ok=True)


def _get_repo_root(repo_override: Optional[str]) -> Path:
    if repo_override:
        candidate = Path(repo_override).expanduser()
        if not candidate.exists():
            raise CwError(f"repo path '{candidate}' does not exist")
        try:
            result = _run_git(candidate, ["rev-parse", "--show-toplevel"])
        except CwError:
            raise CwError(f"'{candidate}' is not inside a git repository") from None
        return Path(result.stdout.strip())

    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        raise CwError("run this command inside a git repository or pass --repo")
    return Path(result.stdout.strip())


def _sanitize_component(raw: str, allow_slash: bool = False) -> str:
    value = raw.strip()
    if not value:
        raise CwError("name may not be empty")
    value = re.sub(r"\s+", "-", value)
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-")
    if allow_slash:
        allowed.add("/")
    cleaned = []
    for char in value:
        cleaned.append(char if char in allowed else "-")
    sanitised = "".join(cleaned)
    sanitised = re.sub(r"-+", "-", sanitised).strip("-")
    if not sanitised:
        raise CwError(f"'{raw}' does not contain valid characters")
    return sanitised


def _slugify_remote(remote: str) -> str:
    cleaned = remote.strip()
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    cleaned = cleaned.replace("ssh://", "")
    cleaned = cleaned.replace("git@", "")
    cleaned = cleaned.replace("https://", "")
    cleaned = cleaned.replace("http://", "")
    cleaned = cleaned.replace("://", "")
    cleaned = cleaned.replace("@", "__")
    cleaned = cleaned.replace(":", "__")
    cleaned = cleaned.replace("/", "__")
    cleaned = cleaned.replace("\\", "__")
    import re

    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", cleaned)
    cleaned = cleaned.strip("_")
    return cleaned or "repo"


def _slugify_path(path: Path) -> str:
    path_str = str(path)
    home = str(Path.home())
    if path_str.startswith(home):
        path_str = path_str[len(home) :].lstrip(os.sep)
    path_str = path_str.replace(os.sep, "__")
    import re

    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", path_str)
    slug = slug.strip("_")
    return slug or "repo"


def _repo_context(base_dir: Path, repo_override: Optional[str]) -> RepoContext:
    repo_root = _get_repo_root(repo_override).resolve()
    remote: Optional[str] = None
    try:
        result = _run_git(
            repo_root,
            ["config", "--get", "remote.origin.url"],
            check=False,
        )
        remote = result.stdout.strip() or None
    except CwError:
        remote = None
    slug = _slugify_remote(remote) if remote else _slugify_path(repo_root)
    bucket = (base_dir / slug).resolve()
    bucket.mkdir(parents=True, exist_ok=True)
    _write_metadata(bucket, repo_root, remote, slug)
    return RepoContext(repo_root=repo_root, slug=slug, remote=remote, bucket=bucket)


def _metadata_path(bucket: Path) -> Path:
    return bucket / ".cw-meta.json"


def _write_metadata(
    bucket: Path,
    repo_root: Path,
    remote: Optional[str],
    slug: str,
) -> None:
    meta_path = _metadata_path(bucket)
    payload = {
        "repo_root": str(repo_root),
        "remote": remote,
        "slug": slug,
        "updated": datetime.now(timezone.utc).isoformat(),
    }
    meta_path.write_text(json.dumps(payload, indent=2))


def _is_worktree_clean(repo_root: Path) -> bool:
    result = _run_git(
        repo_root,
        ["status", "--porcelain"],
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or "git status failed"
        raise CwError(message)
    return result.stdout.strip() == ""


def _resolve_upstream(repo_root: Path) -> Optional[str]:
    result = _run_git(
        repo_root,
        ["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"],
        check=False,
    )
    if result.returncode != 0:
        return None
    upstream = result.stdout.strip()
    return upstream or None


def _maybe_update_main_branch(repo_root: Path) -> None:
    if os.environ.get("CW_SKIP_AUTO_PULL", "").lower() in {"1", "true", "yes", "on"}:
        return

    if not _is_worktree_clean(repo_root):
        return

    branch_result = _run_git(
        repo_root,
        ["rev-parse", "--abbrev-ref", "HEAD"],
        check=False,
    )
    if branch_result.returncode != 0:
        message = (
            branch_result.stderr.strip()
            or branch_result.stdout.strip()
            or "git rev-parse failed"
        )
        raise CwError(message)
    branch = branch_result.stdout.strip()
    if branch != "main":
        return

    upstream = _resolve_upstream(repo_root)
    pull_args: List[str] = ["pull", "--ff-only"]
    target = upstream
    if upstream is None:
        remotes_result = _run_git(
            repo_root,
            ["remote"],
            check=False,
        )
        if remotes_result.returncode != 0:
            message = (
                remotes_result.stderr.strip()
                or remotes_result.stdout.strip()
                or "git remote failed"
            )
            raise CwError(message)
        remotes = {line.strip() for line in remotes_result.stdout.splitlines() if line.strip()}
        if "origin" not in remotes:
            print(
                "cw: skipping auto-update for main (no upstream configured and no origin remote).",
                file=sys.stderr,
            )
            return
        pull_args.extend(["origin", "main"])
        target = "origin/main"

    print(f"cw: updating main from {target}", file=sys.stderr)
    try:
        _run_git(
            repo_root,
            pull_args,
            capture_output=False,
        )
    except CwError as exc:
        raise CwError(f"failed to update main from {target}: {exc}") from exc


def _friendly_repo_name(repo_root: Path, remote: Optional[str]) -> str:
    # Prefer the remote repo name (last path segment), else directory name.
    if remote:
        s = remote.strip()
        # Trim protocol prefixes and trailing .git
        if s.endswith(".git"):
            s = s[:-4]
        # Find the last path separator or scp-style colon
        last_slash = s.rfind("/")
        last_colon = s.rfind(":")
        cut = max(last_slash, last_colon)
        if cut != -1 and cut + 1 < len(s):
            s = s[cut + 1 :]
        if s:
            return s
    return repo_root.name


def _pretty_path(path: Path) -> str:
    s = str(path)
    home = str(Path.home())
    if s.startswith(home + os.sep) or s == home:
        return "~" + s[len(home):]
    return s


# ---- Usage tracking for recency-sorted completion ----

def _usage_path(bucket: Path) -> Path:
    return bucket / ".cw-usage.json"


def _load_usage(bucket: Path) -> Dict[str, Any]:
    upath = _usage_path(bucket)
    if not upath.exists():
        return {}
    try:
        return json.loads(upath.read_text())
    except json.JSONDecodeError:
        return {}


def _save_usage(bucket: Path, data: Dict[str, Any]) -> None:
    upath = _usage_path(bucket)
    upath.write_text(json.dumps(data, indent=2))


def _record_usage(context: RepoContext, name: str) -> None:
    data = _load_usage(context.bucket)
    entry = data.get(name, {})
    entry["last_used"] = datetime.now(timezone.utc).isoformat()
    entry["count"] = int(entry.get("count", 0)) + 1
    data[name] = entry
    _save_usage(context.bucket, data)


def _load_metadata(bucket: Path) -> Optional[Dict[str, Any]]:
    meta_path = _metadata_path(bucket)
    if not meta_path.exists():
        return None
    try:
        return json.loads(meta_path.read_text())
    except json.JSONDecodeError:
        return None


def _canonicalise_name(raw: str) -> Dict[str, str]:
    branch_fragment = _sanitize_component(raw, allow_slash=True)
    dir_fragment = branch_fragment.replace("/", "__")
    return {"branch": branch_fragment, "dir": dir_fragment}


def _worktree_dir(context: RepoContext, fragments: Dict[str, str]) -> Path:
    return context.bucket / fragments["dir"]


def _branch_exists(repo_root: Path, branch_name: str) -> bool:
    return (
        _run_git(
            repo_root,
            ["rev-parse", "--verify", branch_name],
            check=False,
        ).returncode
        == 0
    )


def _resolve_start_point(
    context: RepoContext,
    branch_name: str,
    start_override: Optional[str],
) -> Dict[str, Optional[str]]:
    if start_override:
        return {"start": start_override, "track": False}

    track_remote = False
    start_point: Optional[str] = None
    try:
        remote_result = _run_git(
            context.repo_root,
            ["ls-remote", "--heads", "origin", branch_name],
            check=False,
        )
        if remote_result.returncode == 0 and remote_result.stdout.strip():
            start_point = f"origin/{branch_name}"
            track_remote = True
    except CwError:
        track_remote = False
        start_point = None
    return {"start": start_point, "track": track_remote}


def _create_worktree(
    context: RepoContext,
    fragments: Dict[str, str],
    *,
    branch_name: str,
    start_override: Optional[str],
    force: bool,
    allow_track: bool,
) -> Path:
    worktree_dir = _worktree_dir(context, fragments)
    if worktree_dir.exists():
        raise CwError(
            f"worktree directory already exists: {worktree_dir}. "
            "Use a different name or remove the worktree first."
        )

    branch_exists = _branch_exists(context.repo_root, branch_name)
    start_info = _resolve_start_point(context, branch_name, start_override)
    start_point = start_info["start"]
    track_remote = bool(start_info["track"]) and allow_track

    git_args: List[str] = ["worktree", "add"]
    if force:
        git_args.append("--force")
    if not branch_exists:
        if track_remote:
            git_args.append("--track")
        git_args.extend(["-b", branch_name])
    git_args.append(str(worktree_dir))
    if branch_exists:
        git_args.append(branch_name)
    elif start_point:
        git_args.append(start_point)

    _run_git(context.repo_root, git_args)
    print(
        f"created {worktree_dir} [branch {branch_name}]",
        flush=True,
    )
    return worktree_dir


def _ensure_worktree(
    context: RepoContext,
    fragments: Dict[str, str],
    *,
    branch_name: str,
    start_override: Optional[str],
    force: bool,
    allow_track: bool,
) -> Path:
    _maybe_update_main_branch(context.repo_root)
    worktree_dir = _worktree_dir(context, fragments)
    if not worktree_dir.exists():
        worktree_dir = _create_worktree(
            context,
            fragments,
            branch_name=branch_name,
            start_override=start_override,
            force=force,
            allow_track=allow_track,
        )
    _share_dependency_dirs(context, worktree_dir)
    try:
        _copy_env_files(context, worktree_dir)  # best-effort; ignores errors
    except NameError:
        # Backward-compatibility in case function is not present
        pass
    return worktree_dir


def _clean_extra(extra: Optional[Sequence[str]]) -> List[str]:
    if not extra:
        return []
    cleaned = list(extra)
    if cleaned and cleaned[0] == "--":
        cleaned = cleaned[1:]
    return cleaned


def _ensure_symlink(source: Path, target: Path) -> None:
    try:
        if target.is_symlink():
            try:
                if os.path.samefile(source, target):
                    return
            except FileNotFoundError:
                target.unlink(missing_ok=False)
            except OSError as exc:
                print(
                    f"cw: unable to inspect existing symlink {target}: {exc}",
                    file=sys.stderr,
                )
                return
        elif target.exists():
            try:
                if os.path.samefile(source, target):
                    return
            except OSError:
                pass
            print(
                f"cw: skipping dependency link for {target} (already exists).",
                file=sys.stderr,
            )
            return
        target.symlink_to(source, target_is_directory=source.is_dir())
    except OSError as exc:
        print(
            f"cw: failed to link {target} -> {source}: {exc}",
            file=sys.stderr,
        )


def _share_dependency_dirs(context: RepoContext, worktree_dir: Path) -> None:
    link_setting = os.environ.get("CW_LINK_NODE_MODULES", "1").lower()
    if link_setting in {"0", "false", "off"}:
        return

    node_modules = context.repo_root / "node_modules"
    if node_modules.exists():
        _ensure_symlink(node_modules, worktree_dir / "node_modules")


def _copy_env_files(context: RepoContext, worktree_dir: Path) -> None:
    """Copy .env files from repo root into the worktree, even if gitignored.

    Config via env vars:
      - CW_COPY_ENV: enable/disable (default: 1)
      - CW_ENV_PATTERNS: CSV patterns (default: ".env,.env.*")
      - CW_ENV_RECURSIVE: search recursively (default: 0)
      - CW_ENV_OVERWRITE: overwrite existing targets (default: 0)
      - CW_ENV_EXCLUDES: CSV directories to skip when recursive
                         (default: .git,node_modules,dist,build,.next,out,target,venv,.venv)
    """
    if os.environ.get("CW_COPY_ENV", "1").lower() in {"0", "false", "off"}:
        return

    pattern_csv = os.environ.get("CW_ENV_PATTERNS", ".env,.env.*")
    patterns = [p.strip() for p in pattern_csv.split(",") if p.strip()]
    recursive = os.environ.get("CW_ENV_RECURSIVE", "0").lower() in {"1", "true", "on"}
    overwrite = os.environ.get("CW_ENV_OVERWRITE", "0").lower() in {"1", "true", "on"}
    excludes_csv = os.environ.get(
        "CW_ENV_EXCLUDES",
        ".git,node_modules,dist,build,.next,out,target,venv,.venv",
    )
    excludes = {e.strip() for e in excludes_csv.split(",") if e.strip()}

    source_root = context.repo_root

    def is_excluded(path: Path) -> bool:
        rel = path.relative_to(source_root)
        return any(part in excludes for part in rel.parts)

    candidates: List[Path] = []
    if recursive:
        for pat in patterns:
            candidates.extend([p for p in source_root.rglob(pat) if p.is_file()])
    else:
        for pat in patterns:
            candidates.extend([p for p in source_root.glob(pat) if p.is_file()])

    seen: set[str] = set()
    for src in candidates:
        try:
            if is_excluded(src):
                continue
            rel = src.relative_to(source_root)
            dst = worktree_dir / rel
            key = str(rel)
            if key in seen:
                continue
            seen.add(key)
            if dst.exists() and not overwrite:
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print(f"cw: copied env file {rel} -> {dst}", file=sys.stderr)
        except Exception as exc:
            print(f"cw: failed to copy env file '{src}': {exc}", file=sys.stderr)


def _editor_command_tokens(
    worktree_dir: Path,
    cmd_override: Optional[str],
) -> List[str]:
    specs: List[str] = []
    if cmd_override:
        specs.append(cmd_override)
    else:
        env_spec = os.environ.get("CW_EDITOR_CMD", "").strip()
        if env_spec:
            specs.append(env_spec)
        else:
            specs.extend(["cursor {path}", "edit {path}", "code {path}"])

    attempted: List[str] = []
    for spec in specs:
        tokens = shlex.split(spec)
        if not tokens:
            continue
        tokens = [
            str(worktree_dir) if token in {"{path}", "{cwd}"} else token
            for token in tokens
        ]
        executable = tokens[0]
        if not _command_exists(executable):
            attempted.append(executable)
            continue
        if "{path}" not in spec and "{cwd}" not in spec:
            if len(tokens) == 1 or all(token.startswith("-") for token in tokens[1:]):
                tokens.append(str(worktree_dir))
        return tokens

    if cmd_override or os.environ.get("CW_EDITOR_CMD"):
        detail = ", ".join(specs)
        raise CwError(
            f"editor command not available: {detail}. Check --cmd or $CW_EDITOR_CMD."
        )
    if attempted:
        detail = ", ".join(attempted)
        raise CwError(
            f"no supported editor command found (looked for: {detail}). "
            "Install 'cursor', 'edit', or 'code', or set $CW_EDITOR_CMD."
        )
    raise CwError(
        "no editor command candidates resolved. Set --cmd or $CW_EDITOR_CMD."
    )


def _launch_editor(
    worktree_dir: Path,
    *,
    cmd_override: Optional[str],
    extra: Optional[Sequence[str]],
) -> int:
    base_tokens = _editor_command_tokens(worktree_dir, cmd_override)
    extra_tokens = _clean_extra(extra)
    cmd_tokens = base_tokens + extra_tokens
    print(
        f"Launching editor in {worktree_dir}:\n  "
        f"{' '.join(shlex.quote(t) for t in cmd_tokens)}",
        file=sys.stderr,
    )
    completed = subprocess.run(cmd_tokens, cwd=worktree_dir)
    return completed.returncode


def _launch_codex(
    worktree_dir: Path,
    *,
    cmd_override: Optional[str],
    no_defaults: bool,
    extra: Optional[Sequence[str]],
) -> int:
    default_cmd = cmd_override or os.environ.get(
        "CW_CODEX_CMD",
        "codex --dangerously-bypass-approvals-and-sandbox",
    )
    base_tokens = shlex.split(default_cmd)
    if not base_tokens:
        raise CwError("Codex command is empty; check --cmd or $CW_CODEX_CMD")
    extra_tokens = _clean_extra(extra)
    if no_defaults:
        cmd_tokens = base_tokens[:1] + extra_tokens
    else:
        cmd_tokens = base_tokens + extra_tokens

    print(
        f"Launching codex in {worktree_dir}:\n  {' '.join(shlex.quote(t) for t in cmd_tokens)}",
        file=sys.stderr,
    )
    completed = subprocess.run(cmd_tokens, cwd=worktree_dir)
    return completed.returncode


def _launch_codex_with_prompt(
    worktree_dir: Path,
    prompt: str,
    *,
    cmd_override: Optional[str],
    no_defaults: bool,
    extra: Optional[Sequence[str]],
) -> int:
    """Attempt to start Codex and feed an initial prompt via stdin.

    Not all Codex CLI builds accept stdin for the initial message. If this
    fails, prefer launching without feeding and show the prompt file path.
    """
    default_cmd = cmd_override or os.environ.get(
        "CW_CODEX_CMD",
        "codex --dangerously-bypass-approvals-and-sandbox",
    )
    base_tokens = shlex.split(default_cmd)
    if not base_tokens:
        raise CwError("Codex command is empty; check --cmd or $CW_CODEX_CMD")
    extra_tokens = _clean_extra(extra)
    if no_defaults:
        cmd_tokens = base_tokens[:1] + extra_tokens
    else:
        cmd_tokens = base_tokens + extra_tokens

    print(
        f"Launching codex with preloaded prompt in {worktree_dir}:\n  "
        f"{' '.join(shlex.quote(t) for t in cmd_tokens)}",
        file=sys.stderr,
    )
    try:
        proc = subprocess.Popen(
            cmd_tokens,
            cwd=worktree_dir,
            stdin=subprocess.PIPE,
            text=True,
        )
    except OSError as exc:
        raise CwError(f"failed to launch codex: {exc}") from exc
    try:
        assert proc.stdin is not None
        proc.stdin.write(prompt)
        if not prompt.endswith("\n"):
            proc.stdin.write("\n")
        proc.stdin.flush()
    except Exception as exc:
        print(f"cw: failed to feed prompt to codex stdin: {exc}", file=sys.stderr)
    # Hand control to the Codex process interactively.
    return proc.wait()


def _run_codex_exec(
    worktree_dir: Path,
    prompt: str,
    *,
    cmd_override: Optional[str],
    no_defaults: bool,
    extra: Optional[Sequence[str]],
) -> int:
    """Run Codex non-interactively with `exec` and a single prompt.

    This tries to respect $CW_CODEX_CMD for flags like approvals. If the
    provided command already contains an `exec` subcommand, it is preserved;
    otherwise we insert `exec` immediately after the executable.
    """
    base_spec = cmd_override or os.environ.get(
        "CW_CODEX_CMD",
        "codex --dangerously-bypass-approvals-and-sandbox",
    )
    tokens = shlex.split(base_spec)
    if not tokens:
        raise CwError("Codex command is empty; check --cmd or $CW_CODEX_CMD")

    exec_already = any(t == "exec" for t in tokens)
    if no_defaults:
        # Minimal form: `codex exec` (plus user extra tokens), then the prompt.
        executable = tokens[0]
        cmd_tokens = [executable, "exec"]
    else:
        if exec_already:
            cmd_tokens = tokens[:]
        else:
            cmd_tokens = [tokens[0], "exec", *tokens[1:]]

    # Strip flags not supported by `codex exec` based on CW_CODEX_EXEC_STRIP.
    strip_env = os.environ.get("CW_CODEX_EXEC_STRIP", "")
    strip_flags = {s.strip() for s in strip_env.replace(";", ",").split(",") if s.strip()}
    # Keep the executable and subcommand positions; filter flags afterwards.
    preserved_head = cmd_tokens[:2]
    remainder = [t for t in cmd_tokens[2:] if t not in strip_flags]
    cmd_tokens = preserved_head + remainder

    extra_tokens = _clean_extra(extra)
    cmd_tokens = [*cmd_tokens, *extra_tokens, prompt]

    print(
        f"Running codex exec in {worktree_dir}:\n  "
        f"{' '.join(shlex.quote(t) for t in cmd_tokens)}",
        file=sys.stderr,
    )
    completed = subprocess.run(cmd_tokens, cwd=worktree_dir)
    return completed.returncode


def _current_branch(path: Path) -> Optional[str]:
    out = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "--abbrev-ref", "HEAD"],
        text=True,
        capture_output=True,
    )
    if out.returncode == 0:
        return out.stdout.strip()
    return None


def _run_in_worktree(
    worktree_dir: Path,
    *,
    argv: Sequence[str],
) -> int:
    if not argv:
        raise CwError("no command provided to run in worktree")
    print(
        f"Running in {worktree_dir}:\n  {' '.join(shlex.quote(t) for t in argv)}",
        file=sys.stderr,
    )
    completed = subprocess.run(list(argv), cwd=worktree_dir)
    return completed.returncode


def _branch_for_name(name_fragment: str, branch_override: Optional[str]) -> str:
    if branch_override:
        return _sanitize_component(branch_override, allow_slash=True)
    prefix = os.environ.get("CW_BRANCH_PREFIX", "codex/")
    if prefix and not prefix.endswith(("/", "-")):
        prefix = prefix + "-"
    if prefix.endswith("/") and name_fragment.startswith("/"):
        branch = prefix + name_fragment[1:]
    else:
        branch = prefix + name_fragment
    return _sanitize_component(branch, allow_slash=True)


def _is_relative_to(path: Path, base: Path) -> bool:
    try:
        path.relative_to(base)
        return True
    except ValueError:
        return False


def _parse_worktree_porcelain(output: str) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    current: Dict[str, Any] = {}
    for line in output.splitlines():
        line = line.rstrip()
        if not line:
            continue
        if line.startswith("worktree "):
            if current:
                records.append(current)
                current = {}
            current["path"] = line.split(" ", 1)[1]
        elif line.startswith("HEAD "):
            current["head"] = line.split(" ", 1)[1]
        elif line.startswith("branch "):
            ref = line.split(" ", 1)[1]
            if ref.startswith("refs/heads/"):
                ref = ref[len("refs/heads/") :]
            current["branch"] = ref
        elif line == "detached":
            current["detached"] = True
        elif line.startswith("locked"):
            current["locked"] = line
        elif line.startswith("prunable"):
            current["prunable"] = line
    if current:
        records.append(current)
    return records


def _shorten_sha(sha: Optional[str]) -> str:
    if not sha:
        return ""
    return sha[:8]


def cmd_create(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    _ensure_base_dir(base_dir)
    context = _repo_context(base_dir, args.repo)

    if len(args.names) > 1 and (args.branch or args.start):
        raise CwError("--branch/--start cannot be combined with multiple names")

    _maybe_update_main_branch(context.repo_root)

    for raw_name in args.names:
        fragments = _canonicalise_name(raw_name)
        branch_name = _branch_for_name(fragments["branch"], args.branch)
        worktree_dir = _create_worktree(
            context,
            fragments,
            branch_name=branch_name,
            start_override=args.start,
            force=args.force,
            allow_track=not args.no_track,
        )
        _share_dependency_dirs(context, worktree_dir)
        try:
            _copy_env_files(context, worktree_dir)
        except Exception:
            pass


def cmd_remove(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    context = _repo_context(base_dir, args.repo)
    if not args.names:
        raise CwError("specify at least one worktree name to remove")

    for raw_name in args.names:
        fragments = _canonicalise_name(raw_name)
        worktree_dir = _worktree_dir(context, fragments)
        if not worktree_dir.exists():
            raise CwError(f"worktree directory does not exist: {worktree_dir}")
        git_args = ["worktree", "remove"]
        if args.force:
            git_args.append("--force")
        git_args.append(str(worktree_dir))
        _run_git(context.repo_root, git_args)
        print(f"removed {worktree_dir}", flush=True)


def cmd_auto(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    _ensure_base_dir(base_dir)
    context = _repo_context(base_dir, args.repo)
    fragments = _canonicalise_name(args.name)
    branch_name = _branch_for_name(fragments["branch"], args.branch)

    target_dir = _worktree_dir(context, fragments)
    existed = target_dir.exists()
    worktree_dir = _ensure_worktree(
        context,
        fragments,
        branch_name=branch_name,
        start_override=args.start,
        force=args.force,
        allow_track=not args.no_track,
    )
    if existed:
        print(f"reusing worktree {worktree_dir}", file=sys.stderr)

    exit_code = _launch_codex(
        worktree_dir,
        cmd_override=args.cmd,
        no_defaults=args.no_defaults,
        extra=getattr(args, "extra", []),
    )
    _record_usage(context, fragments["dir"])
    sys.exit(exit_code)


def cmd_edit(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    _ensure_base_dir(base_dir)
    context = _repo_context(base_dir, args.repo)
    fragments = _canonicalise_name(args.name)
    branch_name = _branch_for_name(fragments["branch"], args.branch)

    target_dir = _worktree_dir(context, fragments)
    existed = target_dir.exists()
    worktree_dir = _ensure_worktree(
        context,
        fragments,
        branch_name=branch_name,
        start_override=args.start,
        force=args.force,
        allow_track=not args.no_track,
    )
    if existed:
        print(f"reusing worktree {worktree_dir}", file=sys.stderr)

    exit_code = _launch_editor(
        worktree_dir,
        cmd_override=args.cmd,
        extra=getattr(args, "extra", []),
    )
    _record_usage(context, fragments["dir"])
    sys.exit(exit_code)


def cmd_exec(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    _ensure_base_dir(base_dir)
    context = _repo_context(base_dir, args.repo)
    fragments = _canonicalise_name(args.name)
    branch_name = _branch_for_name(fragments["branch"], args.branch)

    target_dir = _worktree_dir(context, fragments)
    existed = target_dir.exists()
    worktree_dir = _ensure_worktree(
        context,
        fragments,
        branch_name=branch_name,
        start_override=args.start,
        force=args.force,
        allow_track=not args.no_track,
    )
    if existed:
        print(f"reusing worktree {worktree_dir}", file=sys.stderr)

    cmd_tokens = _clean_extra(getattr(args, "extra", []))
    exit_code = _run_in_worktree(worktree_dir, argv=cmd_tokens)
    _record_usage(context, fragments["dir"])
    sys.exit(exit_code)


def _list_for_repo(
    base_dir: Path,
    repo_root: Path,
    slug: str,
) -> List[Dict[str, Any]]:
    bucket = base_dir / slug
    if not bucket.exists():
        return []
    result = _run_git(repo_root, ["worktree", "list", "--porcelain"])
    rows = []
    for record in _parse_worktree_porcelain(result.stdout):
        path = Path(record["path"]).resolve()
        if not _is_relative_to(path, bucket):
            continue
        name = path.relative_to(bucket).as_posix()
        branch = record.get("branch", "")
        head = _shorten_sha(record.get("head"))
        flags: List[str] = []
        if record.get("detached"):
            flags.append("detached")
        if record.get("locked"):
            flags.append("locked")
        if record.get("prunable"):
            flags.append("prunable")
        status = ",".join(flags)
        rows.append(
            {
                "name": name,
                "branch": branch,
                "head": head,
                "path": str(path),
                "status": status,
            }
        )
    return rows


def _detect_default_main_branch(repo_root: Path) -> str:
    # Try to resolve origin/HEAD to get default branch
    result = _run_git(
        repo_root,
        ["rev-parse", "--abbrev-ref", "origin/HEAD"],
        check=False,
    )
    if result.returncode == 0:
        ref = result.stdout.strip()  # e.g., 'origin/main'
        if ref.startswith("origin/"):
            return ref.split("/", 1)[1]
        if ref:
            return ref
    # Fallbacks
    for candidate in ("main", "master"):
        check = _run_git(
            repo_root,
            ["show-ref", "--verify", f"refs/remotes/origin/{candidate}"],
            check=False,
        )
        if check.returncode == 0:
            return candidate
    return "main"


def _worktree_is_dirty(path: Path) -> bool:
    res = subprocess.run(
        ["git", "-C", str(path), "status", "--porcelain"],
        text=True,
        capture_output=True,
    )
    return bool(res.stdout.strip())


def _worktree_not_merged_to_main(path: Path, main_branch: str) -> Optional[bool]:
    # Returns True if HEAD has commits not contained in origin/<main_branch>.
    # Returns None if origin/<main_branch> is unavailable.
    origin_ref = f"origin/{main_branch}"
    have_origin = subprocess.run(
        ["git", "-C", str(path), "show-ref", "--verify", f"refs/remotes/{origin_ref}"],
        text=True,
        capture_output=True,
    ).returncode == 0
    if not have_origin:
        return None
    check = subprocess.run(
        ["git", "-C", str(path), "merge-base", "--is-ancestor", "HEAD", origin_ref],
        text=True,
        capture_output=True,
    )
    # 0 => ancestor (merged), 1 => not ancestor (not merged), others => error
    if check.returncode == 0:
        return False
    if check.returncode == 1:
        return True
    return None


def _worktree_ahead_of_upstream(path: Path) -> Optional[bool]:
    # Returns True if HEAD is ahead of its upstream; None when no upstream.
    has_upstream = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "--abbrev-ref", "@{u}"],
        text=True,
        capture_output=True,
    )
    if has_upstream.returncode != 0:
        return None
    cnt = subprocess.run(
        ["git", "-C", str(path), "rev-list", "--left-right", "--count", "@{u}...HEAD"],
        text=True,
        capture_output=True,
    )
    if cnt.returncode != 0 or not cnt.stdout.strip():
        return None
    left, right = cnt.stdout.strip().split()
    try:
        ahead = int(right)
    except ValueError:
        return None
    return ahead > 0


def _unfinished_for_repo(
    base_dir: Path,
    repo_root: Path,
    slug: str,
    *,
    main_branch: Optional[str] = None,
) -> List[Dict[str, Any]]:
    rows = _list_for_repo(base_dir, repo_root, slug)
    if not rows:
        return []
    main = main_branch or _detect_default_main_branch(repo_root)
    results: List[Dict[str, Any]] = []
    for row in rows:
        path = Path(row["path"])  # type: ignore[index]
        reasons: List[str] = []
        if _worktree_is_dirty(path):
            reasons.append("dirty")
        nm = _worktree_not_merged_to_main(path, main)
        if nm is True:
            reasons.append(f"not-merged-to-origin/{main}")
        elif nm is None:
            reasons.append("no-origin-main")
        ao = _worktree_ahead_of_upstream(path)
        if ao is True:
            reasons.append("ahead-of-upstream")
        if reasons:
            results.append(
                {
                    "name": row["name"],
                    "branch": row["branch"],
                    "head": row["head"],
                    "path": row["path"],
                    "reasons": ",".join(reasons),
                }
            )
    return results


@contextlib.contextmanager
def _unfinished_output_stream(args: argparse.Namespace) -> TextIO:
    if getattr(args, "json", False):
        yield sys.stdout
        return
    if getattr(args, "no_pager", False):
        yield sys.stdout
        return
    if not sys.stdout.isatty():
        yield sys.stdout
        return
    pager_cmd = os.environ.get("CW_UNFINISHED_PAGER", "more -S").strip()
    if not pager_cmd:
        yield sys.stdout
        return
    try:
        parts = shlex.split(pager_cmd)
    except ValueError:
        yield sys.stdout
        return
    if not parts:
        yield sys.stdout
        return
    if not _command_exists(parts[0]):
        yield sys.stdout
        return
    proc = subprocess.Popen(parts, stdin=subprocess.PIPE, text=True)
    try:
        if proc.stdin is None:
            yield sys.stdout
        else:
            yield proc.stdin
    finally:
        if proc.stdin is not None:
            proc.stdin.close()
        proc.wait()


def _render_unfinished(rows: List[Dict[str, Any]], out: TextIO) -> None:
    if not rows:
        print("  (no unfinished worktrees)", file=out)
        return
    header = ["NAME", "BRANCH", "HEAD", "PATH", "REASONS"]
    table = [header]
    for row in rows:
        table.append([
            row["name"],
            row["branch"],
            row["head"],
            row["path"],
            row["reasons"],
        ])
    widths = [max(len(entry[i]) for entry in table) for i in range(4)]
    for idx, entry in enumerate(table):
        line = "  ".join(
            [
                entry[0].ljust(widths[0]),
                entry[1].ljust(widths[1]),
                entry[2].ljust(widths[2]),
                entry[3],
            ]
        )
        if idx == 0:
            print(line, file=out)
            print("-" * len(line), file=out)
        else:
            suffix = f"  [{entry[4]}]" if entry[4] else ""
            print(f"{line}{suffix}", file=out)


def cmd_unfinished(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    if args.json:
        payload: Dict[str, Any] = {}
    else:
        payload = {}

    printed_any = False

    with _unfinished_output_stream(args) as out:

        def _emit(repo_label: str, repo_root: Path, rows: List[Dict[str, Any]]) -> None:
            if args.json:
                payload[repo_label] = {"repo_root": str(repo_root), "worktrees": rows}
                return
            nonlocal printed_any
            if not rows:
                return
            printed_any = True
            print(f"Repo: {repo_label}", file=out)
            print(f"Root: {_pretty_path(repo_root)}", file=out)
            printable = []
            for r in rows:
                printable.append({**r, "path": _pretty_path(Path(r["path"]))})
            _render_unfinished(printable, out)
            print(file=out)

        if args.all:
            seen_any = False
            if base_dir.exists():
                for child in sorted(base_dir.iterdir()):
                    if not child.is_dir():
                        continue
                    meta = _load_metadata(child)
                    if not meta:
                        continue
                    repo_root = Path(meta["repo_root"])
                    slug = meta.get("slug", child.name)
                    main = args.main or None
                    rows = _unfinished_for_repo(base_dir, repo_root, slug, main_branch=main)
                    label = _friendly_repo_name(repo_root, meta.get("remote"))
                    _emit(label, repo_root, rows)
                    seen_any = True
            if args.json:
                print(json.dumps(payload, indent=2), file=out)
            elif not seen_any or not printed_any:
                print("No unfinished worktrees.", file=out)
            return

        # Current repo only
        context = _repo_context(base_dir, args.repo)
        rows = _unfinished_for_repo(base_dir, context.repo_root, context.slug, main_branch=args.main)
        label = _friendly_repo_name(context.repo_root, context.remote)
        _emit(label, context.repo_root, rows)
        if not args.json and not rows:
            print("No unfinished worktrees.", file=out)
        if args.json:
            print(json.dumps(payload, indent=2), file=out)


def _render_table(rows: List[Dict[str, Any]]) -> None:
    if not rows:
        print("  (no cw-managed worktrees)")
        return
    header = ["NAME", "BRANCH", "HEAD", "PATH", "STATUS"]
    table = [header]
    for row in rows:
        table.append([
            row["name"],
            row["branch"],
            row["head"],
            row["path"],
            row["status"],
        ])
    widths = [max(len(entry[i]) for entry in table) for i in range(4)]
    for idx, entry in enumerate(table):
        line = "  ".join(
            [
                entry[0].ljust(widths[0]),
                entry[1].ljust(widths[1]),
                entry[2].ljust(widths[2]),
                entry[3],
            ]
        )
        if idx == 0:
            print(line)
            print("-" * len(line))
        else:
            suffix = f"  [{entry[4]}]" if entry[4] else ""
            print(f"{line}{suffix}")


def cmd_list(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    if args.json:
        payload: Dict[str, Any] = {}
    else:
        payload = {}

    def _emit(repo_label: str, repo_root: Path, rows: List[Dict[str, Any]]) -> None:
        if args.json:
            payload[repo_label] = {"repo_root": str(repo_root), "worktrees": rows}
        else:
            print(f"Repo: {repo_label}")
            print(f"Root: {_pretty_path(repo_root)}")
            printable = []
            for r in rows:
                printable.append({**r, "path": _pretty_path(Path(r["path"]))})
            _render_table(printable)
            print()

    if args.all:
        base_dir = base_dir if base_dir.exists() else base_dir
        seen_any = False
        if base_dir.exists():
            for child in sorted(base_dir.iterdir()):
                if not child.is_dir():
                    continue
                meta = _load_metadata(child)
                if not meta:
                    continue
                repo_root = Path(meta["repo_root"])
                slug = meta.get("slug", child.name)
                if not repo_root.exists():
                    rows: List[Dict[str, Any]] = []
                else:
                    rows = _list_for_repo(base_dir, repo_root, slug)
                label = _friendly_repo_name(repo_root, meta.get("remote"))
                _emit(label, repo_root, rows)
                seen_any = True
        if args.json:
            print(json.dumps(payload, indent=2))
        elif not seen_any:
            print("No cw-managed worktrees found.")
        return

    try:
        context = _repo_context(base_dir, args.repo)
    except CwError as exc:
        if args.repo:
            raise
        if args.json:
            print(json.dumps(payload, indent=2))
            return
        print(f"{exc}", file=sys.stderr)
        print("Falling back to --all listing.\n")
        args.all = True
        cmd_list(args)
        return
    # Single repo path
    rows = _list_for_repo(base_dir, context.repo_root, context.slug)
    label = _friendly_repo_name(context.repo_root, context.remote)
    _emit(label, context.repo_root, rows)
    if args.json:
        print(json.dumps(payload, indent=2))


def cmd_path(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    context = _repo_context(base_dir, args.repo)
    fragments = _canonicalise_name(args.name)
    worktree_dir = _worktree_dir(context, fragments)
    if not worktree_dir.exists():
        raise CwError(f"worktree not found: {worktree_dir}")
    print(str(worktree_dir))


def cmd_launch(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    context = _repo_context(base_dir, args.repo)
    fragments = _canonicalise_name(args.name)
    worktree_dir = _worktree_dir(context, fragments)
    if not worktree_dir.exists():
        raise CwError(f"worktree not found: {worktree_dir}")
    try:
        _copy_env_files(context, worktree_dir)
    except Exception:
        pass
    exit_code = _launch_codex(
        worktree_dir,
        cmd_override=args.cmd,
        no_defaults=args.no_defaults,
        extra=getattr(args, "extra", []),
    )
    # Launching Codex directly implies user intent to work here
    context = _repo_context(_resolve_base_dir(args.base_dir), args.repo)
    fragments = _canonicalise_name(args.name)
    _record_usage(context, fragments["dir"])
    sys.exit(exit_code)


def cmd_names(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    try:
        context = _repo_context(base_dir, args.repo)
    except CwError:
        return
    rows = _list_for_repo(base_dir, context.repo_root, context.slug)
    usage = _load_usage(context.bucket)

    def recency_ts(row: Dict[str, Any]) -> float:
        name = row["name"]
        entry = usage.get(name)
        if entry and isinstance(entry, dict) and entry.get("last_used"):
            try:
                return datetime.fromisoformat(entry["last_used"]).timestamp()
            except Exception:
                pass
        # Fallback: last commit time in this worktree
        path = Path(row["path"])  # resolved path string
        out = subprocess.run(
            ["git", "-C", str(path), "log", "-1", "--format=%ct"],
            text=True,
            capture_output=True,
        )
        if out.returncode == 0 and out.stdout.strip().isdigit():
            try:
                return float(out.stdout.strip())
            except Exception:
                pass
        # Fallback: directory mtime
        try:
            return path.stat().st_mtime
        except Exception:
            return 0.0

    rows.sort(key=recency_ts, reverse=True)
    for row in rows:
        print(row["name"])


def cmd_acp2(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    context = _repo_context(base_dir, args.repo)
    fragments = _canonicalise_name(args.name)
    worktree_dir = _worktree_dir(context, fragments)
    if not worktree_dir.exists():
        raise CwError(f"worktree not found: {worktree_dir}")

    repo_label = _friendly_repo_name(context.repo_root, context.remote)
    current = _current_branch(worktree_dir) or "(unknown)"
    target_main = (
        args.target
        if args.target
        else _detect_default_main_branch(context.repo_root)
    )

    prompt = (
        f"""You are in the Codex CLI inside: {worktree_dir}
Repository: {repo_label}
Current branch: {current}
Target main branch: {target_main}

Goal: Review pending changes, commit them with a clear Conventional Commits message,
then sync with origin/{target_main} and push to {target_main}.

Do the following steps using the shell:
1) Inspect status and staged changes:
   - git status -sb
   - If nothing to commit, say so and stop.
2) Stage intended changes (assume all):
   - git add -A
   - Show a concise summary: git status -sb
3) Craft a Conventional Commits message (type, optional scope, subject; body lines with bullets), focusing on why more than what. Keep subject <= 72 chars.
   - Then commit: git commit -m "<subject>" -m "<body>"
4) Sync with target main branch safely:
   - git fetch origin {target_main}
   - If on a feature branch, rebase it: git rebase origin/{target_main}
   - If on {target_main}, simply pull with rebase: git pull --rebase origin {target_main}
   - If conflicts arise, stop and ask before taking destructive steps.
5) Push to origin/{target_main} via fast-forward only and avoid force pushes:
   - If current branch == {target_main}: git push origin {target_main}
   - Else fast-forward merge the feature into {target_main}:
       git checkout {target_main}
       git pull --ff-only origin {target_main}
       git merge --ff-only {current}
       git push origin {target_main}
   - If fast-forward is not possible, stop and ask.
6) Post-push summary:
   - git branch --show-current
   - git log --oneline -n 5
   - git status -sb
   - git remote -v

Policies:
- Ask before any force push or history rewrite.
- Do not use 'git reset --hard'.
- Keep output concise and readable."""
    )

    prompt_path = worktree_dir / ".cw-acp-prompt.txt"
    try:
        prompt_path.write_text(prompt)
        print(
            f"Prepared auto-commit-push prompt at {prompt_path}", file=sys.stderr
        )
    except Exception as exc:
        print(f"cw: failed to write prompt file: {exc}", file=sys.stderr)

    _record_usage(context, fragments["dir"])

    if getattr(args, "feed", False):
        # Interactive mode with stdin feed (best-effort)
        exit_code = _launch_codex_with_prompt(
            worktree_dir,
            prompt,
            cmd_override=getattr(args, "cmd", None),
            no_defaults=getattr(args, "no_defaults", False),
            extra=getattr(args, "extra", []),
        )
    else:
        # Non-interactive, single-run execution
        try:
            exit_code = _run_codex_exec(
                worktree_dir,
                prompt,
                cmd_override=getattr(args, "cmd", None),
                no_defaults=getattr(args, "no_defaults", False),
                extra=getattr(args, "extra", []),
            )
        except CwError as exc:
            print(f"cw: codex exec failed: {exc}", file=sys.stderr)
            print(
                "Falling back to interactive Codex; copy the prompt from: "
                f"{prompt_path}",
                file=sys.stderr,
            )
            exit_code = _launch_codex(
                worktree_dir,
                cmd_override=getattr(args, "cmd", None),
                no_defaults=getattr(args, "no_defaults", False),
                extra=getattr(args, "extra", []),
            )
    sys.exit(exit_code)
def cmd_acp(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    context = _repo_context(base_dir, args.repo)
    fragments = _canonicalise_name(args.name)
    worktree_dir = _worktree_dir(context, fragments)
    if not worktree_dir.exists():
        raise CwError(f"worktree not found: {worktree_dir}")

    repo_label = _friendly_repo_name(context.repo_root, context.remote)
    current = _current_branch(worktree_dir) or "(unknown)"
    target_main = (
        args.target
        if args.target
        else _detect_default_main_branch(context.repo_root)
    )

    # Compose the guidance prompt for Codex
    prompt_lines = [
        f"You are in the Codex CLI inside: {worktree_dir}",
        f"Repository: {repo_label}",
        f"Current branch: {current}",
        f"Target main branch: {target_main}",
        "",
        "Goal: Review pending changes, commit them with a clear Conventional Commits message,",
        f"then sync with origin/{target_main} and push to {target_main}.",
        "",
        """Do the following steps using the shell:
1) Inspect status and staged changes:
   - git status -sb
   - If nothing to commit, say so and stop.
2) Stage intended changes (assume all):
   - git add -A
   - Show a concise summary: git status -sb
3) Craft a Conventional Commits message (type, optional scope, subject; body lines with bullets), focusing on why more than what. Keep subject <= 72 chars.
   - Then commit: git commit -m "<subject>" -m "<body>"
4) Sync with target main branch safely:
   - git fetch origin {target_main}
   - If on a feature branch, rebase it: git rebase origin/{target_main}
   - If on {target_main}, simply pull with rebase: git pull --rebase origin {target_main}
   - If conflicts arise, stop and ask before taking destructive steps.
5) Push to origin/{target_main} via fast-forward only and avoid force pushes:
   - If current branch == {target_main}: git push origin {target_main}
   - Else fast-forward merge the feature into {target_main}:
       git checkout {target_main}
       git pull --ff-only origin {target_main}
       git merge --ff-only {current}
       git push origin {target_main}
   - If fast-forward is not possible, stop and ask.
6) Post-push summary:
   - git branch --show-current
   - git log --oneline -n 5
   - git status -sb
   - git remote -v""",
        "",
        """Policies:
- Ask before any force push or history rewrite.
- Do not use 'git reset --hard'.
- Keep output concise and readable.""",
    ]
    prompt = "\n".join(prompt_lines)

    # Save for reference in the worktree
    prompt_path = worktree_dir / ".cw-acp-prompt.txt"
    try:
        prompt_path.write_text(prompt)
        print(
            f"Prepared auto-commit-push prompt at {prompt_path}", file=sys.stderr
        )
    except Exception as exc:
        print(f"cw: failed to write prompt file: {exc}", file=sys.stderr)

    # Record usage for recency sorting
    _record_usage(context, fragments["dir"])

    if args.feed:
        exit_code = _launch_codex_with_prompt(
            worktree_dir,
            prompt,
            cmd_override=args.cmd,
            no_defaults=args.no_defaults,
            extra=getattr(args, "extra", []),
        )
    else:
        print(
            "Opening Codex in the worktree. Copy/paste the prepared prompt "
            f"from {prompt_path} to kick off the workflow.",
            file=sys.stderr,
        )
        exit_code = _launch_codex(
            worktree_dir,
            cmd_override=args.cmd,
            no_defaults=args.no_defaults,
            extra=getattr(args, "extra", []),
        )
    sys.exit(exit_code)


def cmd_config(args: argparse.Namespace) -> None:
    base_dir = _resolve_base_dir(args.base_dir)
    print(
        json.dumps(
            {
                "base_dir": str(base_dir),
                "branch_prefix": os.environ.get("CW_BRANCH_PREFIX", "codex/"),
                "codex_cmd": os.environ.get(
                    "CW_CODEX_CMD",
                    "codex --dangerously-bypass-approvals-and-sandbox",
                ),
                "codex_exec_strip": os.environ.get("CW_CODEX_EXEC_STRIP", ""),
            },
            indent=2,
        )
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cw",
        description="Codex worktree helper",
    )

    subparsers = parser.add_subparsers(dest="command")

    def add_common_options(p: argparse.ArgumentParser) -> None:
        p.add_argument(
            "--repo",
            help="Path to the git repository (defaults to current working tree).",
        )
        p.add_argument(
            "--base",
            dest="base_dir",
            help="Override the cw base directory.",
        )

    auto = subparsers.add_parser(
        "auto",
        aliases=["open", "up", "run"],
        help="Ensure a worktree exists then launch Codex inside it.",
    )
    add_common_options(auto)
    auto.add_argument("name", help="Worktree name to create/reuse and launch.")
    auto.add_argument(
        "-b",
        "--branch",
        help="Explicit branch name for the worktree.",
    )
    auto.add_argument(
        "--start",
        help="Starting point for the branch (default: HEAD or origin/<branch>).",
    )
    auto.add_argument(
        "--force",
        action="store_true",
        help="Pass --force to git worktree add when creating.",
    )
    auto.add_argument(
        "--no-track",
        action="store_true",
        help="Disable automatic tracking of origin/<branch> when creating a new branch.",
    )
    auto.add_argument(
        "--cmd",
        help="Override the command used to invoke Codex (default: $CW_CODEX_CMD).",
    )
    auto.add_argument(
        "--no-defaults",
        action="store_true",
        help="Ignore default Codex options; run only the binary plus any extra args.",
    )
    auto.set_defaults(func=cmd_auto)

    edit = subparsers.add_parser(
        "edit",
        aliases=["cursor"],
        help="Ensure a worktree exists then open it in your editor.",
    )
    add_common_options(edit)
    edit.add_argument("name", help="Worktree name to create/reuse and open in the editor.")
    edit.add_argument(
        "-b",
        "--branch",
        help="Explicit branch name for the worktree.",
    )
    edit.add_argument(
        "--start",
        help="Starting point for the branch (default: HEAD or origin/<branch>).",
    )
    edit.add_argument(
        "--force",
        action="store_true",
        help="Pass --force to git worktree add when creating.",
    )
    edit.add_argument(
        "--no-track",
        action="store_true",
        help="Disable automatic tracking of origin/<branch> when creating a new branch.",
    )
    edit.add_argument(
        "--cmd",
        help=(
            "Override the command used to launch the editor (default: auto-detected or $CW_EDITOR_CMD)."
        ),
    )
    edit.set_defaults(func=cmd_edit)

    execp = subparsers.add_parser(
        "exec",
        help="Ensure a worktree exists then run a command inside it.",
    )
    add_common_options(execp)
    execp.add_argument("name", help="Worktree name to create/reuse and run in.")
    execp.add_argument(
        "-b",
        "--branch",
        help="Explicit branch name for the worktree.",
    )
    execp.add_argument(
        "--start",
        help="Starting point for the branch (default: HEAD or origin/<branch>).",
    )
    execp.add_argument(
        "--force",
        action="store_true",
        help="Pass --force to git worktree add when creating.",
    )
    execp.add_argument(
        "--no-track",
        action="store_true",
        help="Disable automatic tracking of origin/<branch> when creating a new branch.",
    )
    execp.set_defaults(func=cmd_exec)

    create = subparsers.add_parser(
        "create",
        help="Create one or more worktrees for Codex.",
    )
    add_common_options(create)
    create.add_argument("names", nargs="+", help="Worktree names to create.")
    create.add_argument(
        "-b",
        "--branch",
        help="Explicit branch name (only with a single worktree name).",
    )
    create.add_argument(
        "--start",
        help="Starting point for the branch (default: HEAD or origin/<branch>).",
    )
    create.add_argument(
        "--force",
        action="store_true",
        help="Pass --force to git worktree add.",
    )
    create.add_argument(
        "--no-track",
        action="store_true",
        help="Disable automatic tracking of origin/<branch> when creating a new branch.",
    )
    create.set_defaults(func=cmd_create)

    remove = subparsers.add_parser(
        "remove",
        aliases=["rm"],
        help="Remove one or more worktrees.",
    )
    add_common_options(remove)
    remove.add_argument("names", nargs="+", help="Worktree names to remove.")
    remove.add_argument(
        "--force",
        action="store_true",
        help="Force remove the worktree directory.",
    )
    remove.set_defaults(func=cmd_remove)

    list_parser = subparsers.add_parser(
        "list",
        help="List worktrees for the current repo or all repos.",
    )
    add_common_options(list_parser)
    list_parser.add_argument(
        "--all",
        action="store_true",
        help="List worktrees across every repo bucket.",
    )
    list_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON output.",
    )
    list_parser.set_defaults(func=cmd_list)

    list_all_parser = subparsers.add_parser(
        "list-all",
        help="Alias of 'list --all' to scan every repo.",
    )
    add_common_options(list_all_parser)
    list_all_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON output.",
    )
    # Force --all behavior
    list_all_parser.set_defaults(func=cmd_list, all=True)

    path_parser = subparsers.add_parser(
        "path",
        help="Resolve the filesystem path for a worktree.",
    )
    add_common_options(path_parser)
    path_parser.add_argument("name", help="Worktree name to resolve.")
    path_parser.set_defaults(func=cmd_path)

    launch = subparsers.add_parser(
        "launch",
        aliases=["codex"],
        help="Launch Codex inside a worktree.",
    )
    add_common_options(launch)
    launch.add_argument("name", help="Worktree name to launch Codex in.")
    launch.add_argument(
        "--cmd",
        help="Override the command used to invoke Codex (default: $CW_CODEX_CMD).",
    )
    launch.add_argument(
        "--no-defaults",
        action="store_true",
        help="Ignore default Codex options; run only the binary plus any extra args.",
    )
    launch.set_defaults(func=cmd_launch)

    config = subparsers.add_parser(
        "config",
        help="Show cw configuration (base dir, defaults).",
    )
    add_common_options(config)
    config.set_defaults(func=cmd_config)

    names = subparsers.add_parser(
        "names",
        help=argparse.SUPPRESS,
    )
    add_common_options(names)
    names.set_defaults(func=cmd_names)

    unfinished = subparsers.add_parser(
        "unfinished",
        help="List worktrees with uncommitted changes or not merged to main.",
    )
    add_common_options(unfinished)
    unfinished.add_argument(
        "--all",
        action="store_true",
        help="Check worktrees across every repo bucket.",
    )
    unfinished.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON output.",
    )
    unfinished.add_argument(
        "--main",
        help="Override default main branch name (e.g., 'main' or 'master').",
    )
    unfinished.add_argument(
        "--no-pager",
        action="store_true",
        help="Print directly to stdout without launching the pager.",
    )
    unfinished.add_argument(
        "--fetch",
        action="store_true",
        help=argparse.SUPPRESS,  # reserved; fetch not performed by default
    )
    unfinished.set_defaults(func=cmd_unfinished)

    unfinished_all = subparsers.add_parser(
        "unfinished-all",
        help="Alias of 'unfinished --all' across every repo.",
    )
    add_common_options(unfinished_all)
    unfinished_all.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON output.",
    )
    unfinished_all.add_argument(
        "--main",
        help="Override default main branch name (e.g., 'main' or 'master').",
    )
    unfinished_all.add_argument(
        "--no-pager",
        action="store_true",
        help="Print directly to stdout without launching the pager.",
    )
    unfinished_all.set_defaults(func=cmd_unfinished, all=True)

    # auto-commit-push (acp): launch Codex with a prepared prompt to review,
    # commit, rebase/pull main, and push to origin/<target>.
    acp = subparsers.add_parser(
        "auto-commit-push",
        aliases=["acp"],
        help=(
            "Open Codex in the worktree with a preloaded prompt to review, "
            "commit, rebase with origin/<target> (default: main), and push."
        ),
    )
    add_common_options(acp)
    acp.add_argument("name", help="Worktree name to operate on.")
    acp.add_argument(
        "--target",
        default=None,
        help="Target main branch to rebase against and push to (default: detect).",
    )
    acp.add_argument(
        "--cmd",
        help="Override the command used to invoke Codex (default: $CW_CODEX_CMD).",
    )
    acp.add_argument(
        "--no-defaults",
        action="store_true",
        help="Ignore default Codex options; run only the binary plus any extra args.",
    )
    acp.add_argument(
        "--feed",
        action="store_true",
        help=(
            "Attempt to feed the prompt to Codex via stdin. If your Codex CLI "
            "doesn't accept stdin for the first message, omit this option."
        ),
    )
    acp.set_defaults(func=cmd_acp2)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = build_parser()
    args, extra = parser.parse_known_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return
    commands_with_extra = {"auto", "launch", "edit", "exec"}
    if args.command in commands_with_extra:
        setattr(args, "extra", extra)
    elif extra:
        parser.error(f"unrecognized arguments: {' '.join(extra)}")
    else:
        setattr(args, "extra", [])
    try:
        args.func(args)
    except CwError as exc:
        print(f"cw: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
