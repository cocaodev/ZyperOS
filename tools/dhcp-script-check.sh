#!/bin/sh
# make check-dhcp-script: Wi-Fi and a phone on the USB cable at once, and which
# has the internet (plastron's /usr/share/udhcpc/default.script), on stand-ins
# for ip and ifconfig that keep their routes and rules in files. The phone
# first whichever came first and whoever renews, Wi-Fi when it goes, and what
# is under way stays on its own link. Runs with the computer's sh; the
# devices' is busybox 1.37's ash.
set -u
SCRIPT=$PWD/plastron/buildroot/board/px2/rootfs-overlay/usr/share/udhcpc/default.script
T=$(mktemp -d "${TMPDIR:-/tmp}/dhcp-script-check.XXXXXX")
trap 'rm -rf "$T"' EXIT
fails=0
export T
mkdir "$T/bin" "$T/net"
export PATH="$T/bin:$PATH" RESOLV_CONF="$T/resolv.conf" NET_DIR="$T/net"
: > "$T/routes"; : > "$T/rules"; : > "$T/calls"

# routes: "TABLE DEST [via R] dev IF [metric N]", as the kernel lists them,
# the lowest metric first and of two alike the one added last
cat > "$T/bin/ip" <<'EOF'
#!/bin/sh
echo "$*" >> "$T/calls"
what=$1 do=$2
shift 2
# A kernel with no tables: no rules, and every table is the main one
if [ -e "$T/no-tables" ]; then
	[ "$what" != rule ] || { echo "ip: RTNETLINK answers: Operation not supported" >&2; exit 2; }
fi
case "$what $do" in
"route add" | "route del" | "route show" | "route flush")
	dest= via= dev= metric= table=main
	case $1 in dev | table | via) ;; *) dest=$1; shift ;; esac
	while [ $# -gt 0 ]; do
		case $1 in
		via) via=$2 ;; dev) dev=$2 ;; metric) metric=$2 ;; table) table=$2 ;;
		*) echo "ip: $1?" >&2; exit 1 ;;
		esac
		shift 2
	done
	[ ! -e "$T/no-tables" ] || [ "$do" != add ] || table=main
	line="$table $dest${via:+ via $via} dev $dev${metric:+ metric $metric}"
	case $do in
	add)
		grep -qxF "$line" "$T/routes" && { echo "ip: File exists" >&2; exit 2; }
		{ echo "$line"; cat "$T/routes"; } > "$T/new" && mv "$T/new" "$T/routes" ;;
	del)
		n=$(grep -nE "^$table $dest${via:+ via $via} dev $dev( |\$)" "$T/routes" | head -1 | cut -d: -f1)
		[ -n "$n" ] || { echo "ip: No such process" >&2; exit 2; }
		sed "${n}d" "$T/routes" > "$T/new" && mv "$T/new" "$T/routes" ;;
	show) grep "^$table .*dev $dev" "$T/routes" | cut -d' ' -f2- ;;
	flush) grep -v "^$table " "$T/routes" > "$T/new"; mv "$T/new" "$T/routes" ;;
	esac ;;
"rule add") echo "$6: from $2 lookup $4" >> "$T/rules" ;;
"rule del")
	n=$(grep -n "lookup $2\$" "$T/rules" | head -1 | cut -d: -f1)
	[ -n "$n" ] || exit 2
	sed "${n}d" "$T/rules" > "$T/new" && mv "$T/new" "$T/rules" ;;
"rule show") cat "$T/rules" ;;
*) echo "ip: $what $do?" >&2; exit 1 ;;
esac
exit 0
EOF
# An address of the same interface again is nothing new; 0.0.0.0 takes the
# interface's routes with it, out of every table
cat > "$T/bin/ifconfig" <<'EOF'
#!/bin/sh
if [ "$2" = 0.0.0.0 ]; then
	grep -v " dev $1" "$T/routes" > "$T/new"; mv "$T/new" "$T/routes"
fi
exit 0
EOF
chmod +x "$T/bin/ip" "$T/bin/ifconfig"

wifi() { env interface=wlan0 ip=192.168.1.7 subnet=255.255.255.0 mask=24 broadcast=192.168.1.255 router=192.168.1.1 dns='192.168.1.1 1.1.1.1' domain=lan "$SCRIPT" "$1" || fail "the script on Wi-Fi's $1"; }
phone() { env interface=phone0 ip=192.168.42.9 subnet=255.255.255.0 mask=24 router=192.168.42.129 dns=192.168.42.129 "$SCRIPT" "$1" || fail "the script on the phone's $1"; }
there() { mkdir -p "$T/net/$1"; echo 1 > "$T/net/$1/carrier"; }
# the interface out of the system: its routes go, its client says nothing
unplug() { rm "$T/net/$1/carrier"; rmdir "$T/net/$1"; ifconfig "$1" 0.0.0.0; }
fail() { echo "  FAIL $1"; fails=$((fails + 1)); }
same() { if [ "$2" = "$3" ]; then echo "  ok   $1"; else fail "$1: '$2', not '$3'"; fi; }
# the link that has the internet: the default route of the lowest metric, none
# being 0, and of two alike the first listed
first() { grep '^main default' "$T/routes" | sed 's/.* dev \([^ ]*\)\( metric \)*\(.*\)/\3 \1/; s/^ /0 /' | sort -s -n | head -1 | cut -d' ' -f2; }
defaults() { grep -c '^main default' "$T/routes"; }
servers() { sed -n 's/^nameserver \([^ ]*\).*/\1/p' "$T/resolv.conf" | tr '\n' ' '; }

there wlan0
wifi deconfig
wifi bound
same "Wi-Fi alone has the internet" "$(first)" wlan0
same "and its name servers, as it gave them" "$(servers)" "192.168.1.1 1.1.1.1 "

there phone0
phone deconfig
phone bound
same "a phone that comes after Wi-Fi goes before it" "$(first)" phone0
same "its name server first" "$(servers)" "192.168.42.129 192.168.1.1 1.1.1.1 "
same "what began on Wi-Fi goes on over Wi-Fi" \
	"$(grep -c '^120: from 192.168.1.7 lookup 120$' "$T/rules") $(grep '^120 default' "$T/routes")" \
	"1 120 default via 192.168.1.1 dev wlan0"
same "Wi-Fi's own network is in its table" "$(grep '^120 192' "$T/routes")" "120 192.168.1.0/24 dev wlan0"

: > "$T/calls"
wifi renew
same "Wi-Fi's renewal leaves the phone first" "$(first)" phone0
same "and touches no route" "$(grep -c ' add \| del \| flush ' "$T/calls")" 0
phone renew
same "the phone's too" "$(first) $(defaults)" "phone0 2"
same "the name servers in their order, each once" "$(servers)" "192.168.42.129 192.168.1.1 1.1.1.1 "

unplug phone0
same "the phone unplugged: Wi-Fi has the internet at once" "$(first)" wlan0
wifi renew
same "and the phone's name server goes" "$(servers)" "192.168.1.1 1.1.1.1 "

# the phone first, Wi-Fi after it, and a new address from a new router
wifi deconfig
there phone0
phone bound
wifi bound
same "Wi-Fi that comes after a phone goes behind it" "$(first)" phone0
same "its name servers too" "$(servers)" "192.168.42.129 192.168.1.1 1.1.1.1 "
env interface=wlan0 ip=10.0.0.5 subnet=255.255.254.0 mask=23 router=10.0.1.1 dns=10.0.1.1 "$SCRIPT" renew
same "a renewal with another router takes it, and one route each" \
	"$(grep '^main default.*wlan0' "$T/routes") $(defaults)" "main default via 10.0.1.1 dev wlan0 metric 120 2"
same "one rule each, for the address now" "$(sort "$T/rules" | tr '\n' '|')" \
	"110: from 192.168.42.9 lookup 110|120: from 10.0.0.5 lookup 120|"
same "a network that is not a /24" "$(grep '^120 10' "$T/routes")" "120 10.0.0.0/23 dev wlan0"
wifi deconfig
same "Wi-Fi off: its rule and its table go" "$(grep -c 120 "$T/rules") $(grep -c '^120' "$T/routes") $(first)" "0 0 phone0"

# RFC 3442's routes instead of the router; a second lease adds none twice
env interface=wlan0 ip=192.168.1.7 subnet=255.255.255.0 mask=24 router=192.168.1.1 \
	staticroutes='10.8.0.0/16 192.168.1.2 169.254.169.254/32 0.0.0.0 0.0.0.0/0 192.168.1.1' "$SCRIPT" bound
same "the server's own routes, its default among them, by the rank" \
	"$(grep '^main .*wlan0' "$T/routes" | sort | tr '\n' '|')" \
	"main 0.0.0.0/0 via 192.168.1.1 dev wlan0 metric 120|main 10.8.0.0/16 via 192.168.1.2 dev wlan0 metric 120|main 169.254.169.254/32 dev wlan0 metric 120|"

# a link with no rank (QEMU's eth0): Buildroot's behavior, no table and no rule
: > "$T/routes"; : > "$T/rules"; printf '# mine\nnameserver 9.9.9.9\n' > "$T/resolv.conf"; there eth0
env interface=eth0 ip=10.0.2.15 subnet=255.255.255.0 mask=24 router=10.0.2.2 dns=10.0.2.3 "$SCRIPT" bound
same "a link with no rank: a plain route" "$(cat "$T/routes" "$T/rules")" "main default via 10.0.2.2 dev eth0"
same "a line that is no link's stays, first" "$(tr '\n' '|' < "$T/resolv.conf")" "# mine|nameserver 9.9.9.9|nameserver 10.0.2.3 # eth0|"

# a kernel with no tables (the QEMU image's): the order holds, and no route
# without a metric goes before it
: > "$T/routes"; : > "$T/resolv.conf"; : > "$T/no-tables"; there phone0
wifi bound
phone bound
wifi renew
same "a kernel with no tables: the phone first" "$(first) $(defaults)" "phone0 2"
same "each route by its rank" "$(grep '^main default' "$T/routes" | sort | tr '\n' '|')" \
	"main default via 192.168.1.1 dev wlan0 metric 120|main default via 192.168.42.129 dev phone0 metric 110|"
: > "$T/calls"
phone renew
same "a renewal touches no route there either" "$(grep -c 'route add\|route del' "$T/calls")" 0

[ -x "$SCRIPT" ] || fail "udhcpc can't run it"
grep -q 'udhcpc/default.script"' plastron/buildroot/board/brick/post-build.sh ||
	fail "the TrimUI ones' images don't get it (board/brick/post-build.sh)"
[ $fails = 0 ] || { echo "dhcp-script-check: $fails failed"; exit 1; }
echo "dhcp-script-check: all passed"
