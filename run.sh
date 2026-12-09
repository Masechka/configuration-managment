#!/bin/sh
set -eu
project=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$project${PYTHONPATH:+:$PYTHONPATH}"
case "${1:-}" in
    asm) shift; exec python3 -m src.assembler "$@" ;;
    test) shift; cd "$project"; exec python3 -m unittest discover -s tests -v "$@" ;;
    *) echo "Использование: $0 {asm|test} [аргументы]" >&2; exit 2 ;;
esac
