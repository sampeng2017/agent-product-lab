#!/bin/sh
# Run as: sh capture.sh /existing/output/parent [verify arguments...]
usage() {
    printf '%s\n' \
        'usage: capture.sh ABSOLUTE_OUTPUT_PARENT [verify arguments...]' \
        '       capture.sh -h | --help' \
        '' \
        'Run from the project containing the intended proofrun.toml.' \
        'Choose an existing absolute private output parent outside Git.' \
        'Requires POSIX sh, mktemp and proofrun on PATH for capture.' \
        'Creates a unique result/log directory and prints its path.' \
        'Returns the original verification exit code; does not upload or gate freshness.' \
        'Help does not invoke verification or create files.'
}
case "${1-}" in
    -h|--help) usage; exit 0 ;;
esac
if [ "$#" -lt 1 ]; then
    usage >&2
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
