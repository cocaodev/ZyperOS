CHECKS += check-r36s-boardreport
#| the R36S's board report, `zyperos-board.txt` on `R36SBOOT`: `boardreport` run on stand-in sysfs
#| and proc (the board picked, the tree, ADC inputs 0 and 2 five times each, the
#| memory's lines from setuplog's last start, the parts on the MMC buses), the whole text line by line,
#| so no serial number, Wi-Fi name, address or file name; the same report not written twice, nothing to read and a read-only card no
#| failure; setuplog saving it before the copy and the card's log having it; and no
#| R36S tree or kernel patch reading the panel's ID, which leaves a silent panel dark. Host
#| shell, no device

# What an R36S's board says about itself (tools/r36s-boardreport-check.sh)
check-r36s-boardreport:
	@sh tools/r36s-boardreport-check.sh
