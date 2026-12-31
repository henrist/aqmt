# Virtual machine for running the tests

The schedulers are kernel modules, and `fq_codel` is normally in use on the
host. This VM lets us replace them, and run another kernel, without touching
the host. It needs Docker, KVM, `curl` and `unzip`. QEMU runs inside a
container.

```bash
vm/start.sh   # boot
vm/setup.sh   # first time only: install the kernel and Docker, then reboot
vm/ssh.sh     # log in
vm/ssh.sh sudo poweroff
```

Inside the VM, follow https://github.com/henrist/aqmt-example.
Load the schedulers again after each boot
(`make sch_fq_codel sch_pfifo sch_pie sch_dualpi2`). Otherwise the kernel uses
its own versions, which don't report queue delay and drops.

The host can disturb the results: we have seen several of the CPUs stand still
for up to 4 seconds. It does not show as `steal` in `top`, but as gaps in the
plots or a TCP flow starting over. Repeat tests that stand out.

The kernel is the latest build from https://github.com/L4STeam/linux-net-next,
which has DualPI2, AccECN and TCP Prague. They replace the published build on
every push, so keep a copy of `dl/l4s-kernel.zip` if you need to repeat a test.
Last tested with `7.4.0-rc4-1734f8e4dfdd-net-next-169`.

The disk, downloads and SSH key are kept in `~/.local/share/aqmt-vm`
(override with `AQMT_VM_DIR`). SSH listens on localhost port 2222
(override with `AQMT_VM_PORT`).
