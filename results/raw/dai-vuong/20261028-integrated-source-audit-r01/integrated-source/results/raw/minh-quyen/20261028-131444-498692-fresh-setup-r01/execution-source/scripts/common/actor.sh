#!/usr/bin/env bash
# Source this file; actor return codes are preserved, including expected denial.
hdperm_actor() {
  local actor=${1:?actor required}
  shift
  case "$actor" in
    hdperm_alice|hdperm_bob|hdperm_outside) ;;
    *) echo 'Unknown demo actor' >&2; return 2 ;;
  esac
  (( $# > 0 )) || return 2
  sudo -n -u "$actor" -- id >&2 || return 2
  sudo -n -u "$actor" -- "$@"
}
