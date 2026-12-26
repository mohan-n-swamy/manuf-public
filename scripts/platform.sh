#!/usr/bin/env bash
# Portable BSD-style stat interface for Darwin and Linux.
rig_stat() {
  if [ "$(uname -s)" = Darwin ]; then command stat "$@"; return; fi
  if [ "${1:-}" = -f ]; then
    case "${2:-}" in
      %m) shift 2; command stat -c %Y "$@" ;;
      %z) shift 2; command stat -c %s "$@" ;;
      %B) shift 2; command stat -c %W "$@" | awk '{ if ($1 > 0) print $1; else exit 1 }' ;;
      *) return 2 ;;
    esac
  else command stat "$@"; fi
}
export -f rig_stat
