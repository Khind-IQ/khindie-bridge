#!/bin/sh
cd "$(dirname "$0")" || exit 1
sh installer/install.sh
echo
printf 'Press Return to close this window. '
read -r _
