CHECKS += check-dhcp-script
#| Wi-Fi and a phone on the USB cable at once (plastron's `/usr/share/udhcpc/default.script`, on
#| every handheld), on stand-ins for ip and ifconfig: the phone has the internet whichever came
#| first and whoever renews its lease, its name server is asked first, and Wi-Fi has it at once when
#| the phone goes; what began on Wi-Fi goes on over Wi-Fi (its own table and rule); a renewal that
#| changes nothing touches no route; the server's own routes (RFC 3442); a link with no rank as
#| Buildroot's script does it; and the TrimUI ones' images get it as well

check-dhcp-script:
	@sh tools/dhcp-script-check.sh
