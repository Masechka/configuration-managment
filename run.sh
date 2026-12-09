#!/bin/sh
set -eu
project=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$project${PYTHONPATH:+:$PYTHONPATH}"
case "${1:-}" in
    asm) shift; exec python3 -m src.assembler "$@" ;;
    vm) shift; exec python3 -m src.interpreter "$@" ;;
    demo)
        cd "$project"
        mkdir -p build/demo
        python3 -m src.assembler examples/spec.asm build/demo/spec.bin --ir --test
        python3 -m src.assembler examples/copy.asm build/demo/copy.bin
        python3 -m src.interpreter build/demo/copy.bin build/demo/copy.xml 100 112
        cat build/demo/copy.xml
        printf '\n'
        ;;
    test) shift; cd "$project"; exec python3 -m unittest discover -s tests -v "$@" ;;
    *) echo "Использование: $0 {asm|vm|test|demo} [аргументы]" >&2; exit 2 ;;
esac
