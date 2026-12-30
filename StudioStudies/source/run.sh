#!/bin/zsh
set -eu
f="$HOME/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/AURA Editorial Review.lua"
if [[ -f "$f" ]] && ! grep -q '^-- AURA Editorial 5' "$f";then exit 1;fi
{ echo '-- AURA Editorial 5'; printf 'local root=[[%s/]]\n' "$PWD"; echo 'local r=resolve or Resolve(); local pm=r:GetProjectManager(); local p=pm:GetCurrentProject()'; cat "$1"; } > "$f"
if [[ $# -eq 1 ]];then
osascript -e 'tell application "System Events" to tell process "Resolve" to click menu item "AURA Editorial Review" of menu 1 of menu item "Scripts" of menu "Workspace" of menu bar 1'
fi
