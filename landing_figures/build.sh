#!/bin/bash
# Regenerate the landing page figures: standalone SVGs in standalone/, doc-ready SVGs in web/.
set -e
cd "$(dirname "$0")"
mkdir -p standalone web
python overview.py
V=1 python overview.py
python example.py
V=1 python example.py
python export.py standalone/overview.svg web/benchopt_overview.svg
python export.py standalone/overview_v.svg web/benchopt_overview_v.svg
python export_inline.py standalone/example.svg web/benchopt_add_method.svg bo-add
python export_inline.py standalone/example_v.svg web/benchopt_add_method_v.svg bo-add-v -v
