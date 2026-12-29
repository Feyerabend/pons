#!/bin/sh
# Build the working paper with tectonic.
set -e
cd "$(dirname "$0")"
doc=${1:-meaning-the-same}
tectonic -X compile "$doc.tex" --keep-logs >/dev/null 2>&1 || true
tectonic -X compile "$doc.tex" --keep-logs
grep -c 'Overfull .hbox' "$doc.log" | sed 's/^/overfull hboxes: /' || true
grep -c 'Overfull .vbox' "$doc.log" | sed 's/^/overfull vboxes: /' || true
pdfinfo "$doc.pdf" | sed -n 's/^Pages:[[:space:]]*/pages: /p'
