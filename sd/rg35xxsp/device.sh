#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# The RG35XX SP's part of ZyperOS's card script: sourced by launch.sh
# (sd/zyperos/launch.sh) before anything else, never run. mk/payload.sh puts
# it beside launch.sh as ZyperOS/device.sh.
#
# The Pixel 2's system with what this board is: a built-in radio (RTL8821CS on
# SDIO, rtw88) and no Bluetooth, a USB-C port that is both charger and data,
# a panel that is not turned, and a d-pad with no sticks. Its payload carries
# zyhome and the updater (src/device/rg35xxsp_build.c), and nothing built for
# the Pixel 2's ports.

export USERDATA_PATH=$SDCARD/.userdata/rg35xxsp

HAS_PORTS=0        # port scripts are bash, and this image has none
HAS_PORTMASTER=0   # its files are in the Pixel 2's payload only
HAS_PORTKEYS=0     # not in its payload (src/device/rg35xxsp_build.c)
HAS_PORT_STILL=0   # a port's loading screen has nothing to hold here
HAS_PORT_TURN=0    # its panel is not turned
HAS_ZYHOME=1       # MENU+START held: zyhome knows its keys (tools/zyhome.c)
HAS_USBDRIVE=0     # Flash Drive: its OTG port as a USB device is untried
HAS_OFF_PENDING=1  # its power-off has the Pixel 2's last step (plastron's lastoff)
# The equalizer over a port's sound sits on the same H616 dmix every program
# mixes into (plastron's /etc/asound.conf), and a USB-C DAC on "usb".
EQ_SLAVE=mixed
EQ_SLAVE_USB=usb

# The boot partition, read-only, for what ZyperOS Installer left there for a
# card's first start (launch.sh: your PICO-8)
device_boot_mount() {
	mkdir -p /tmp/zyperos-boot &&
		mount -t vfat -o ro,noatime,nosuid,nodev /dev/mmcblk0p1 /tmp/zyperos-boot 2> /dev/null &&
		BOOT_DIR=/tmp/zyperos-boot
}
device_boot_unmount() { umount /tmp/zyperos-boot 2> /dev/null; }

# This boot's facts in its log: the model, the kernel's line (its slot, its
# panel's root), the memory, the kernel's lines on the panel, the power chip
# and the card, the input devices and the power supplies. In the background,
# so nothing waits on it.
device_log() {
	{
		echo "rg35xxsp: model $(tr -d '\0' < /proc/device-tree/model 2> /dev/null)"
		echo "rg35xxsp: cmdline $(cat /proc/cmdline 2> /dev/null)"
		grep -E '^(MemTotal|MemAvailable):' /proc/meminfo 2> /dev/null | sed 's/^/rg35xxsp: /'
		dmesg 2> /dev/null | grep -iE 'panel|drm|axp|mmc[0-9]|dcdc|rtw|gpio-keys|frame buffer device' |
			sed 's/^/kernel: /'
		grep -E '^(N|H):' /proc/bus/input/devices 2> /dev/null | sed 's/^/rg35xxsp: input /'
		for f in /sys/class/power_supply/*/uevent; do
			sed "s|^|rg35xxsp: $(basename "$(dirname "$f")") |" "$f"
		done 2> /dev/null
	} >> "$LOG" 2>&1 &
}

WIFI_DOWN="the radio did not come up"

# The radio is built in, so it is there at every start; what is not is whether
# it should be up (boot.env, read again, as ZyperOS rewrites it when the
# setting changes). Brought up once the splash ends, as on the Brick: loading
# the driver and firmware beside ZyperOS's startup made the shelf later, and
# a splash that never ends holds it 20 s at most.
radios_after_splash() {
	i=0
	while [ $i -lt 200 ] && pidof splash > /dev/null; do
		sleep 0.1
		i=$((i + 1))
	done
	[ "$WIFI" = 1 ] && wifi_on &
}
device_radios() { [ "$WIFI" = 1 ] && radios_after_splash; }

# The mini-HDMI port (src/device/rg35xxsp_hdmi.h). SDL in the launcher and
# Diatom each take the first connected display with a mode, so there is only one usable output:
# the TV with the panel forced off, or the panel. The panel has no hotplug
# pin: once forced off, "detect" leaves it disconnected, and "on" is what
# gives it back. Its light goes with it.
BL_POWER=/sys/class/backlight/backlight/bl_power
device_display() {
	local c hdmi= card panel= st= was= mode= want=on light=0 power=
	for c in /sys/class/drm/card[0-9]*-HDMI-A-[0-9]*; do
		[ -e "$c/status" ] && { hdmi=$c; break; }
	done
	[ -n "$hdmi" ] || { echo "display: no HDMI connector in this kernel" >> "$LOG"; return 0; }
	card=${hdmi##*/}
	card=${card%%-*}
	for c in /sys/class/drm/"$card"-*; do
		case ${c##*/} in *-HDMI-A-*|*-Writeback-*) continue ;; esac
		[ -e "$c/status" ] && { panel=$c; break; }
	done
	[ -n "$panel" ] || return 0
	if ! echo detect > "$hdmi/status" 2>> "$LOG" || ! read -r st < "$hdmi/status"; then
		st=unknown
	fi
	read -r was < "$panel/status" || return 1
	# A connected TV may have no modes. Leave the only usable display on.
	if [ "$st" = connected ]; then
		if IFS= read -r mode 2>/dev/null < "$hdmi/modes"; then
			case $mode in *[![:space:]]*) ;; *) mode= ;; esac
		else
			mode=
		fi
		if [ -n "$mode" ]; then
			want=off
			light=4
		else
			echo "display: HDMI connected with no modes, keeping the panel" >> "$LOG"
		fi
	fi
	case $want:$was in
	on:connected|off:disconnected) ;;
	*)
		echo "$want" > "$panel/status" 2>> "$LOG" || return 1
		;;
	esac
	read -r was < "$panel/status" || return 1
	case $want:$was in
	on:connected|off:disconnected) ;;
	*) echo "display: the panel did not take the requested state ($want)" >> "$LOG"; return 1 ;;
	esac
	# The light may be out of step even if the connector is already right.
	if ! read -r power 2>> "$LOG" < "$BL_POWER"; then
		echo "display: could not read the panel's light" >> "$LOG"
		return 1
	fi
	if [ "$power" != "$light" ]; then
		if ! echo "$light" > "$BL_POWER" 2>> "$LOG"; then
			echo "display: could not set the panel's light ($light)" >> "$LOG"
			return 1
		fi
		if ! read -r power 2>> "$LOG" < "$BL_POWER" || [ "$power" != "$light" ]; then
			echo "display: the panel's light did not take the requested state ($light)" >> "$LOG"
			return 1
		fi
	fi
	echo "display: HDMI $st, the panel ${panel##*/} $was" >> "$LOG"
	DISPLAY_ROUTE=$want
}
