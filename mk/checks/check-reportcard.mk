CHECKS += check-reportcard
#| Report a Bug's logs on the card: in `ZyperOS/logs`, whole or not at all on a full card or one taken out, and the pack an older version or an update left elsewhere moved there, the newest kept, no other file touched
check-reportcard: build-native/reportcard-check
	@./build-native/reportcard-check

build-native/reportcard-check: tools/reportcard-check.c src/reportcard.c src/reportcard.h src/atomic.c src/atomic.h FORCE
	@mkdir -p build-native
	$(CC) -std=gnu11 -Wall -Wextra -Werror -D_GNU_SOURCE -O1 -g -pthread \
	      -o $@ tools/reportcard-check.c src/reportcard.c src/atomic.c
