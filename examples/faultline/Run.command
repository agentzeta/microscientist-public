#!/bin/bash
cd "$(dirname "$0")" || exit 1
echo "Faultline | 1 = offline review, 2 = Savant smoke, 3 = Savant demo, 4 = Savant large"
read -rp "Confirm your console pricing before a live call. Select: " size
case "$size" in
1) python3 faultline.py --open ;;
2) python3 faultline.py --size smoke --live --open ;;
3) python3 faultline.py --size demo --live --open ;;
4) python3 faultline.py --size large --live --open ;;
*) exit 1 ;;
esac
read -rp "Press Return to close."
