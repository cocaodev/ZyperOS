/* SPDX-License-Identifier: GPL-3.0-only */
#include "phoneclient.h"

#include <dirent.h>
#include <fcntl.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

#include "phonelink.h"
#include "spawn.h"

/* Where they are on the handheld; tools/phoneclient-check.c has its own */
#ifndef PHONECLIENT_RUN
#define PHONECLIENT_RUN    "/var/run"
#define PHONECLIENT_PROC   "/proc"
#define PHONECLIENT_NET    "/sys/class/net"
#define PHONECLIENT_RESOLV "/etc/resolv.conf"
#define PHONECLIENT_DHCP   "/sbin/udhcpc"
#endif

/* The client's pid file, "udhcpc.phone0.7.pid": 7 the interface's index. One
 * for each, as a client that ends removes its own, and the one before a
 * replug may end after this one has written its */
#define PID_HEAD "udhcpc." PHONELINK_IF "."

/* A small file whole, ended; false for none or empty */
static bool read_file(const char *path, char *buf, size_t n)
{
	int fd = open(path, O_RDONLY | O_CLOEXEC);
	ssize_t got;

	if (fd < 0) return false;
	got = read(fd, buf, n - 1);
	close(fd);
	if (got < 0) got = 0;
	buf[got] = '\0';
	return got > 0;
}

/* The pid in `path`, while it is a DHCP client's: a pid is given again once
 * its process has ended, so its number alone may be any other program's */
static pid_t client_pid(const char *path)
{
	char buf[32] = "", comm[64];
	pid_t pid;

	if (!read_file(path, buf, sizeof buf) || (pid = (pid_t)atoi(buf)) <= 1) return 0;
	snprintf(comm, sizeof comm, PHONECLIENT_PROC "/%d/comm", (int)pid);
	return read_file(comm, buf, sizeof buf) && !strcmp(buf, "udhcpc\n") ? pid : 0;
}

/* Every client of a phone's network ended but the one of index `keep` (0 for
 * none): true when that one runs */
static bool clients_end(int keep)
{
	DIR *d = opendir(PHONECLIENT_RUN);
	struct dirent *e;
	bool runs = false;

	while (d && (e = readdir(d))) {
		char path[320];
		pid_t pid;

		if (strncmp(e->d_name, PID_HEAD, strlen(PID_HEAD))) continue;
		snprintf(path, sizeof path, PHONECLIENT_RUN "/%s", e->d_name);
		pid = client_pid(path);
		if (keep > 0 && atoi(e->d_name + strlen(PID_HEAD)) == keep) {
			runs = pid > 0;
			continue;
		}
		if (pid) {
			kill(pid, SIGTERM);
			fprintf(stderr, "usb: the phone's network went\n");
		}
		unlink(path);
	}
	if (d) closedir(d);
	return runs;
}

static void setting(const char *family, const char *ifname, const char *name)
{
	char path[160];
	int fd;

	snprintf(path, sizeof path, PHONECLIENT_PROC "/sys/net/%s/conf/%s/%s", family, ifname, name);
	/* No such file: a kernel with no IPv6 (the TrimUI ones') */
	if ((fd = open(path, O_WRONLY | O_CLOEXEC)) < 0) return;
	if (write(fd, "1\n", 2) != 2) fprintf(stderr, "usb: %s not written\n", path);
	close(fd);
}

void phoneclient_prepare(const char *ifname)
{
	setting("ipv4", ifname, "ignore_routes_with_linkdown");
	setting("ipv6", ifname, "disable_ipv6");
}

static void client_start(const char *ifname, int index)
{
	char file[96];
	pid_t pid;

	snprintf(file, sizeof file, PHONECLIENT_RUN "/" PID_HEAD "%d.pid", index);
	if ((pid = fork()) < 0) return;
	if (pid == 0) {
		if (fork() == 0) {
			char *argv[] = { PHONECLIENT_DHCP, "-i", (char *)ifname, "-S", "-t", "10", "-T", "3",
			                 "-b", "-p", file, NULL };
			int null = open("/dev/null", O_RDWR);

			if (null >= 0) { dup2(null, 1); dup2(null, 2); }
			execv(argv[0], argv);
			_exit(127);
		}
		_exit(0);
	}
	waitpid(pid, NULL, 0);
	fprintf(stderr, "usb: the phone's network %s: asking it for an address\n", ifname);
}

void phoneclient_follow(const char *ifname)
{
	char path[128], buf[16];
	int index;

	snprintf(path, sizeof path, PHONECLIENT_NET "/%s/ifindex", ifname);
	if (!read_file(path, buf, sizeof buf) || (index = atoi(buf)) <= 0) return;
	if (!clients_end(index)) client_start(ifname, index);
}

void phoneclient_gone(void)
{
	char resolv[1024];

	clients_end(0);
	if (read_file(PHONECLIENT_RESOLV, resolv, sizeof resolv) && phonelink_left(resolv)) {
		char *argv[] = { "/bin/sh", PHONELINK_GONE, "deconfig", NULL };

		fprintf(stderr, "usb: the phone's name server taken out (%d)\n", spawn_capture(argv, NULL, 0, 3));
	}
}
