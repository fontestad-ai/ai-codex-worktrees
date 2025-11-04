# cw - Codex worktree helper shell wrapper

if [ -n "${ZSH_VERSION:-}" ]; then
  _cw_source=${(%):-%N}
else
  _cw_source=${BASH_SOURCE[0]}
fi
_cw_dir=$(cd "$(dirname "$_cw_source")" && pwd)
unset _cw_source

: "${CW_PYTHON_BIN:=python3}"
: "${CW_PYTHON_IMPL:=${_cw_dir}/cw.py}"

cw() {
  if [ $# -eq 0 ]; then
    "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" --help
    return
  fi

  local cmd="$1"
  shift || true

  # Convenience: allow `cw <name> cd` to cd into the worktree.
  # A subshell/script cannot change the parent shell's cwd, so this must live here.
  if [ "$cmd" != "cd" ] && [ $# -eq 1 ] && [ "$1" = "cd" ]; then
    local dest
    dest=$("$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" path "$cmd") || return $?
    if [ -z "$dest" ]; then
      echo "cw: unable to resolve worktree path" >&2
      return 1
    fi
    builtin cd "$dest" || return $?
    return 0
  fi

  # Convenience: allow `cw <name> acp` / `cw <name> auto-commit-push`
  if [ "$cmd" != "acp" ] && [ "$cmd" != "auto-commit-push" ] && [ $# -eq 1 ]; then
    if [ "$1" = "acp" ] || [ "$1" = "auto-commit-push" ]; then
      "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" acp "$cmd"
      return $?
    fi
  fi

  case "$cmd" in
    cd)
      local dest
      dest=$("$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" path "$@") || return $?
      if [ -z "$dest" ]; then
        echo "cw: unable to resolve worktree path" >&2
        return 1
      fi
      builtin cd "$dest" || return $?
      ;;
    help|--help|-h)
      "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" --help
      ;;
    edit|cursor)
      "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" edit "$@"
      ;;
    auto|open|up|run)
      "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" auto "$@"
      ;;
    unfinished|unfinished-all)
      "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" "$cmd" "$@"
      ;;
    names)
      "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" names "$@"
      ;;
    list|list-all|create|remove|rm|path|launch|codex|config)
      "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" "$cmd" "$@"
      ;;
    auto-commit-push|acp)
      "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" "$cmd" "$@"
      ;;
    *)
      if [ $# -gt 0 ]; then
        "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" exec "$cmd" "$@"
      else
        "$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" auto "$cmd"
      fi
      ;;
  esac
}

if [ -n "${ZSH_VERSION:-}" ] && command -v compdef >/dev/null 2>&1; then
  _cw_complete() {
    local curcontext="$curcontext" state
    typeset -A opt_args

    _arguments -C \
      '1:command:->command' \
      '*::arg:->args' || return 0

    case $state in
      command)
        # Show worktree names first (recency-sorted), then subcommands
        local -a names
        names=("${(@f)$("$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" names 2>/dev/null)}")
        compadd -a names
        local -a subcommands
        subcommands=(auto open up run exec unfinished unfinished-all prune-stale edit cursor create remove rm list list-all path launch codex cd auto-commit-push acp config help)
        _describe 'command' subcommands
        ;;
      args)
        local subcmd=${words[1]}
        case $subcmd in
          cd|path|launch|codex|auto|open|up|run|exec|edit|cursor|remove|rm)
            local -a names
            names=("${(@f)$("$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" names 2>/dev/null)}")
            compadd -a names
            ;;
          auto-commit-push|acp)
            local -a names
            names=("${(@f)$("$CW_PYTHON_BIN" "$CW_PYTHON_IMPL" names 2>/dev/null)}")
            compadd -a names
            ;;
          list|list-all)
            compadd -- --all --json --repo --base
            ;;
          unfinished|unfinished-all)
            compadd -- --all --json --repo --base --main --fetch
            ;;
          prune-stale)
            compadd -- --days --yes --all --main --verbose --force --repo --base
            ;;
          create)
            compadd -- --branch --start --force --no-track --repo --base
            ;;
          auto|open|up|run)
            compadd -- --branch --start --force --no-track --cmd --no-defaults --repo --base
            ;;
          exec)
            compadd -- --branch --start --force --no-track --repo --base --
            ;;
          edit|cursor)
            compadd -- --branch --start --force --no-track --cmd --repo --base
            ;;
          launch|codex)
            compadd -- --cmd --no-defaults --repo --base
            ;;
          config)
            compadd -- --repo --base
            ;;
        esac
        ;;
    esac
  }
  compdef _cw_complete cw
  # Keep cw completion order as provided by `cw names` (most-recent first)
  if command -v zstyle >/dev/null 2>&1; then
    zstyle ':completion:*:*:cw:*' sort false
  fi
fi
