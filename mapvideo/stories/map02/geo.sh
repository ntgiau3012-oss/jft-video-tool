#!/usr/bin/env bash
set -e; python3 -c "import shapely" 2>/dev/null || pip install -q shapely; python3 ../geo/hcm.py; python3 ../geo/spot.py 139.55 35.68 東京都
