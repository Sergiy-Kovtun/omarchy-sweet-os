#!/system/bin/sh
MODDIR=${0%/*}
MODPATH="$MODDIR/system/lib/modules"

# Wait for Wi-Fi HAL and overlayfs to settle
sleep 45

if [ -d "$MODPATH" ]; then
  for mod in "$MODPATH"/*.ko; do
    [ -f "$mod" ] && insmod "$mod" 2>/dev/null
  done
fi
