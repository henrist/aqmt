# Schedulers

Linux schedulers changed to report queue delay and drops to aqmt.

| Folder | Name in `tc` | Kernel module |
| --- | --- | --- |
| [`dualpi2`](./dualpi2) | `dualpi2` | `sch_dualpi2` |
| [`fq-codel`](./fq-codel) | `fq_codel` | `sch_fq_codel` |
| [`pfifo`](./pfifo) | `pfifo_aqmt` | `sch_fifo` |
| [`pie`](./pie) | `pie` | `sch_pie` |

Each folder has the file from the kernel, unmodified, and our changes to it in
`aqmt.patch`. They are combined in `build/` when building. The files are from
Linux v7.4-rc4, and need a kernel close to that.

`pfifo_aqmt` also needs a patch to `tc`, which the Docker image includes
([`pfifo-aqmt.patch`](../docker/container/iproute2-patches/pfifo-aqmt.patch)).

For DualPI2, see `man tc-dualpi2` for the parameters and
[RFC 9332](https://www.rfc-editor.org/rfc/rfc9332) for how it works. The version
from before it was part of Linux is found in the Git history.

## Using

`make schedulers` in the root of the repository builds and loads all of them.
Do this after each boot. Otherwise the kernel silently uses its own DualPI2,
FQ-CoDel and PIE, which don't report anything.

For a single scheduler:

```bash
cd schedulers/pie
make
make unload  # fails if it is not loaded, which is fine
make load
```

A scheduler in use can't be unloaded. `aqmt-reset-testbed` in the AQM container
removes them from the testbed. `fq_codel` is often in use on the host as well,
which is why the [virtual machine](../vm/README.md) has another default
(`net.core.default_qdisc`).

## Changing a scheduler

Edit the file in `build/`, test it, and store the changes in `aqmt.patch`:

```bash
make patch
```

## Updating to a new kernel

```bash
cd schedulers/pie
curl -fO https://raw.githubusercontent.com/torvalds/linux/v7.4/net/sched/sch_pie.c
make
```

If our changes no longer apply, the conflicts are marked in the file in
`build/`. Resolve them there. Finish with `make patch`.

## Using another scheduler

The scheduler doesn't have to be in this repository. To get queue delay and
drops from it, build it with [`common`](../common) in `CPATH` and use
[`testbed.h`](../common/testbed.h):

- Keep a `struct testbed_metrics` in the private data of the qdisc, and call
  `testbed_metrics_init` on it in `init`.
- Call `__net_timestamp(skb)` when a packet is enqueued.
- Call `testbed_inc_drop_count` before each packet that is dropped.
- Call `testbed_add_metrics` on each packet leaving the queue.

[`pie/aqmt.patch`](./pie/aqmt.patch) is a short example. The information is sent
in the ID field of the IPv4 header, so it only works for IPv4.
