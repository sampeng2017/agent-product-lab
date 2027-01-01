#!/bin/sh
# Run as: sh capture.sh /existing/output/parent [verify arguments...]
if [ "$#" -lt 1 ]; then
    printf '%s\n' 'usage: capture.sh ABSOLUTE_OUTPUT_PARENT [verify arguments...]' >&2
    exit 2
fi
case "$1" in
    /*) output_parent=$1 ;;
    *) printf '%s\n' 'Choose an existing absolute output parent outside Git.' >&2; exit 2 ;;
esac
shift
capture_dir=$(mktemp -d "$output_parent/proofrun-json.XXXXXX") || exit 2
if proofrun verify --json "$@" > "$capture_dir/result.json" 2> "$capture_dir/check.log"; then
    verify_exit=0
else
    verify_exit=$?
fi
printf '%s\n' "$capture_dir"
exit "$verify_exit"
