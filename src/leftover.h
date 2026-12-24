/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef ZYPEROS_LEFTOVER_H
#define ZYPEROS_LEFTOVER_H
/* A leftover (a part, a temporary) removed only when it cannot be its file's
 * own data. On FAT and exFAT a rename that the power cut off can leave both
 * names on one data, and removing either of them, or writing over it, then
 * frees the other's. Every sweep of leftovers on a card asks here.
 *
 * Renaming one of the two names frees nothing, so a twin is renamed aside and
 * never removed. Only the card's own check and Repair separate two names. */
#include "safemove.h"

#include <limits.h>

/* `left` in the folder `dir`, and `name` in the folder `ndir` (names, not
 * paths). 1: `left` had `name`'s size and time, so it may be the same data,
 * or `name` is empty, and it is renamed to a hidden .`left`.zyperos-kept, which no sweep looks at.
 * 0: it is not `name`'s twin, or is not there, and is as it was. -1: not
 * known, and it stays. Asked before a file is renamed onto `left` */
static inline int leftover_spare_at(int dir, const char *left, int ndir, const char *name)
{
	struct stat l, n;
	char kept[NAME_MAX + 1];
	int i;

	if (fstatat(dir, left, &l, AT_SYMLINK_NOFOLLOW)) return errno == ENOENT ? 0 : -1;
	/* No bytes of its own, so none to free */
	if (!S_ISREG(l.st_mode) || !l.st_size) return 0;
	if (fstatat(ndir, name, &n, AT_SYMLINK_NOFOLLOW)) return errno == ENOENT ? 0 : -1;
	/* An empty `name` too: a card check keeps a twin's data under one of the
	 * two names and empties the other, and `left` may be the one */
	if (n.st_size && (l.st_size != n.st_size || l.st_mtime != n.st_mtime)) return 0;
	for (i = 1; i <= 9; i++) {
		char nth[2] = { i > 1 ? (char)('0' + i) : '\0', '\0' };

		if (snprintf(kept, sizeof kept, ".%s.zyperos-kept%s", left, nth) >= (int)sizeof kept) {
			errno = ENAMETOOLONG;
			return -1;
		}
		if (!fstatat(dir, kept, &n, AT_SYMLINK_NOFOLLOW)) continue;
		if (errno != ENOENT) return -1;
		return safemove_at(dir, left, dir, kept) < 0 ? -1 : 1;
	}
	errno = EEXIST;
	return -1;
}

/* `left`, a leftover of `name` (a part, a temporary), gone before it is
 * written over: removed, or kept aside when it may be `name`'s own data.
 * 0: `left` is free. -1: it stays where it is, and is not to be written */
static inline int leftover_drop_at(int dir, const char *left, int ndir, const char *name)
{
	int r = leftover_spare_at(dir, left, ndir, name);

	if (r) return r < 0 ? -1 : 0;
	return unlinkat(dir, left, 0) && errno != ENOENT ? -1 : 0;
}
#endif
