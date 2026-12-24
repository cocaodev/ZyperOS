#!/bin/sh
# The R36S's board report (docs/devices/r36s.md, "What a board says about
# itself"): its script (plastron's board/r36s boardreport) run on this
# computer against stand-in sysfs and proc, and no R36S reading its panel's
# ID, from the patches and the trees as they are.
set -u
cd "$(dirname "$0")/.."
B=plastron/buildroot/board
R=$PWD/$B/r36s/rootfs-overlay/usr/sbin/boardreport
fails=0
ok() { echo "  ok   $1"; }
bad() { echo "  FAIL $1"; fails=$((fails + 1)); }
T=${TMPDIR:-/tmp}/r36s-boardreport-check.$$
trap 'chmod -R u+w "$T"; rm -rf "$T"' EXIT
mkdir -p "$T/boot"

# A stand-in unit: a clone with an eMMC and a Wi-Fi chip
root() {
	rm -rf "$T/root"
	mkdir -p "$T/root/proc/device-tree" "$T/root/usr/share/zyperos/card/ZyperOS" \
		"$T/root/sys/bus/iio/devices/iio:device0" "$T/root/sys/bus/mmc/devices/mmc0:aaaa" \
		"$T/root/sys/bus/mmc/devices/mmc1:0001" "$T/root/sys/bus/mmc/devices/mmc2:0001/mmc2:0001:1"
	printf 'Game Console R36S Clone\0' > "$T/root/proc/device-tree/model"
	echo 'root=/dev/mmcblk0p2 zyperos.slot=a   zyperos.board=k36p1 androidboot.serialno=secret6 quiet' > "$T/root/proc/cmdline"
	echo 9.9.9 > "$T/root/usr/share/zyperos/card/ZyperOS/VERSION"
	echo 165 > "$T/root/sys/bus/iio/devices/iio:device0/in_voltage0_raw"
	echo 1023 > "$T/root/sys/bus/iio/devices/iio:device0/in_voltage2_raw"
	echo SD > "$T/root/sys/bus/mmc/devices/mmc0:aaaa/type"
	echo SC32G > "$T/root/sys/bus/mmc/devices/mmc0:aaaa/name"
	echo MMC > "$T/root/sys/bus/mmc/devices/mmc1:0001/type"
	echo AJTD4R > "$T/root/sys/bus/mmc/devices/mmc1:0001/name"
	echo SDIO > "$T/root/sys/bus/mmc/devices/mmc2:0001/type"
	echo 0x0296 > "$T/root/sys/bus/mmc/devices/mmc2:0001/mmc2:0001:1/vendor"
	echo 0x5347 > "$T/root/sys/bus/mmc/devices/mmc2:0001/mmc2:0001:1/device"
	# What must never be in it: each of these has "secret" in it
	for d in mmc0:aaaa mmc1:0001 mmc2:0001; do
		echo 0xsecret1 > "$T/root/sys/bus/mmc/devices/$d/serial"
		echo secret2 > "$T/root/sys/bus/mmc/devices/$d/cid"
	done
	mkdir -p "$T/root/sys/class/net/wlan0" "$T/root/proc/device-tree" "$T/root/Roms/NES"
	echo secret3 > "$T/root/sys/class/net/wlan0/address"
	echo secret4 > "$T/root/proc/device-tree/serial-number"
	echo x > "$T/root/Roms/NES/secret5.nes"
}
run() { BOARDREPORT_ROOT=$T/root sh "$R" "$@"; }
want() { grep -qxF "$2" "$1" && ok "$3" || bad "$3: no \"$2\" in: $(tr '\n' '|' < "$1")"; }

cat > "$T/log" <<'E2'
=== ZyperOS setup log, start 1 ===
memory: 100 MB
DDR: DDR4 (old), PX30S: no
=== ZyperOS update log, start 2 ===
wlan0: associated with secret7 (secret8)
copying Roms/NES/secret9.nes
memory: 988 MB
DDR: DDR3 (OS_REG2 0x6281, OS_REG3 0x2), PX30S: no
E2

root
run save "$T/boot" "$T/log"
F=$T/boot/zyperos-board.txt
if [ -f "$F" ]; then
	want "$F" "ZyperOS: 9.9.9" "the version"
	want "$F" "board picked: k36p1" "the board picked, from the command line"
	want "$F" "tree: Game Console R36S Clone" "the tree that booted"
	want "$F" "adc 0: 165 165 165 165 165" "ADC input 0, five times"
	want "$F" "adc 2: 1023 1023 1023 1023 1023" "ADC input 2, five times"
	want "$F" "memory: 988 MB" "the memory's size, of the log's last start"
	want "$F" "DDR: DDR3 (OS_REG2 0x6281, OS_REG3 0x2), PX30S: no" "the memory's type, of the log's last start"
	want "$F" "mmc0: SD SC32G" "the card"
	want "$F" "mmc1: MMC AJTD4R" "an eMMC"
	want "$F" "mmc2: SDIO 0x0296:0x5347" "an SDIO chip by its vendor and device"
	grep -q secret "$F" && bad "it holds what it must not: $(grep secret "$F" | tr '\n' '|')" ||
		ok "no serial number, Wi-Fi name, address or file name"
	# The whole text: a new line is looked at here before it is in a file
	# people put on a public page
	cat > "$T/whole" <<'E3'
ZyperOS board report
ZyperOS: 9.9.9
board picked: k36p1
tree: Game Console R36S Clone
adc 0: 165 165 165 165 165
adc 2: 1023 1023 1023 1023 1023
memory: 988 MB
DDR: DDR3 (OS_REG2 0x6281, OS_REG3 0x2), PX30S: no
mmc0: SD SC32G
mmc1: MMC AJTD4R
mmc2: SDIO 0x0296:0x5347
E3
	cmp -s "$F" "$T/whole" && ok "and no other line" || bad "another line: $(diff "$F" "$T/whole" | tr '\n' '|')"
else
	bad "boardreport save wrote no zyperos-board.txt"
fi

# The same again writes nothing; another board picked does
touch -t 202001010000 "$F"
run save "$T/boot" "$T/log"
[ -z "$(find "$F" -newermt 2021-01-01 2> /dev/null)" ] && ok "the same report is not written again" ||
	bad "the same report was written again"
echo 'zyperos.board=k36p4' > "$T/root/proc/cmdline"
run save "$T/boot" "$T/log"
want "$F" "board picked: k36p4" "another board picked writes it again"

# A poor card's name: any bytes, kept to plain ones
printf 'S\033[2J\377D1\n' > "$T/root/sys/bus/mmc/devices/mmc0:aaaa/name"
run > "$T/bytes"
want "$T/bytes" "mmc0: SD S2JD1" "a card's odd name in plain letters"

# Nothing to read: each value says so, and it still ends well
rm -rf "$T/root/sys" "$T/root/proc/cmdline"
run > "$T/none" && ok "nothing to read is no failure" || bad "boardreport failed with nothing to read"
want "$T/none" "board picked: none" "no board picked"
want "$T/none" "adc 0: -" "no ADC"

# A boot partition that takes no write
if [ "$(id -u)" != 0 ]; then
	mkdir -p "$T/ro"
	chmod 555 "$T/ro"
	run save "$T/ro" "$T/log" 2> "$T/err" && [ ! -s "$T/err" ] && ok "a read-only card: no failure, nothing said" ||
		bad "a read-only card: $(cat "$T/err")"
fi

# setuplog runs it before the copy's loop, only where a system has it
S=$B/px2/rootfs-overlay/usr/sbin/setuplog
awk '/^\t\[ -x "\$BOARDREPORT" \] && "\$BOARDREPORT" save "\$MNT" \$LOG$/ { r = NR } /^\tput_all$/ && r { p = NR } /^\tloop </ { l = NR }
	END { exit !(r && p > r && l > p) }' "$S" &&
	ok "setuplog saves it before the copy, where the system has one" || bad "setuplog no longer saves the report before its loop"
grep -q '/usr/sbin/boardreport | sed' sd/r36s/device.sh &&
	ok "the card's log has it at each start" || bad "sd/r36s/device.sh no longer logs boardreport"

# The panel's ID is not read: with no answer the display controller sends
# nothing more, and the screen stays dark (the R36S-V21, its panel held in
# reset). px2's patches are this board's kernel too.
o=$(grep -rlE 'read-panel-id|dcs_read\(dsi, (0xd[abc]|0x04|MIPI_DCS_GET_DISPLAY_ID)' "$B/r36s" "$B/px2")
[ -z "$o" ] && ok "no tree and no kernel patch of this board reads the panel's ID" ||
	bad "the panel's ID is read again, which leaves a silent panel dark: $o"

[ $fails = 0 ] && echo "check-r36s-boardreport: all good" || { echo "check-r36s-boardreport: $fails failed"; exit 1; }
