# Comparison with the 2017 thesis

In December 2026 we repeated the tests from the evaluation part of *Destruction
Testing: Ultra-Low Delay using Dual Queue Coupled Active Queue Management* (2017,
https://hdl.handle.net/10852/57424) on a current kernel.

| Test | Chapter | Number of tests |
| --- | --- | --- |
| [`overload-udp.py`](../examples/overload-udp.py) | 12.1 Response to simple overloading | 96 |
| [`overload-mixed.py`](../examples/overload-mixed.py) | 12.2 Impact of overload in existing traffic | 564 |
| [`threshold.py`](../examples/threshold.py) | 13 Ultra-low queueing delay threshold | 118 |

## Setup

The tests ran in the [virtual machine](../vm/README.md) on kernel
`7.4.0-rc4-1734f8e4dfdd-net-next-169`. The host was itself a virtual machine,
shared with other work. The thesis ran the same tests in Docker on a mostly idle
server.

- Several CPUs sometimes stood still at the same time. Tests were repeated when
  a CPU stood still for more than 0.3 seconds.
- The VM forwards only 420-445 Mbit/s of 500 Mbit/s. Results above 200 Mbit/s
  are uncertain.

## Changes since the thesis

- DualPI2 is now the version in Linux. The options have new names:
  `dc_dualq dc_ecn` is `any_ect`, `k` is `coupling_factor`, `l_thresh` is
  `step_thresh` and `l_drop 100` is `drop_on_overload`. `alpha` and `beta` used
  to be divided by 16 and by `k`, so `alpha 5 beta 50` is
  `alpha 0.15625 beta 1.5625`.
- The step threshold did not mark a packet leaving the low latency queue empty.
  `min_qlen_step 1` is the closest we get: it does not mark a packet arriving
  to an empty queue.
- The time-shifted priority scheduler (`t_shift 30ms`) no longer exists.
  DualPI2 now gives the classic queue at least 10 % of the capacity when both
  queues have packets.
- `dctcp` from Linux replaces the separate `dctcp-drop` module.

## Only UDP traffic (chapter 12.1)

800 Mbit/s UDP into a 500 Mbit/s link, as in the figures:

| Figure | Scheduler | Compared with the thesis |
| --- | --- | --- |
| 12.1 | PIE, limit 10 000 | The on/off pattern is gone. After the first peak the probability stays at 81-85 %. |
| 12.2 | PIE, limit 1 000 | Same: the queue is full while the probability slowly rises. It takes about 28 seconds, 21 in the thesis. |
| 12.3 | DualPI2, limit 1 000 | Same, but settles at 67 %, 60 % in the thesis. |
| 12.4 | DualPI2, limit 10 000 | Same: one peak, then 15 ms queueing delay. Settles at 69 %, 61 % in the thesis. |
| 12.5 | DualPI2, limit 1 000, ECT(1) | Same: the delay falls when the probability reaches 50 %. |

As the VM does not reach 500 Mbit/s, more has to be dropped than in the thesis.

## UDP together with TCP traffic (chapter 12.2)

With UDP in the classic queue (figure 12.6 and 12.7) the results are nearly the
same:

- At 120 Mbit/s UDP and one DCTCP flow, the probability in DualPI2 is 43 %
  (45 % in the thesis). It is squared for the classic queue, where 18 % of the
  packets are dropped.
- The overload mechanism starts at about 130 Mbit/s, and earlier with more
  flows.
- The ECN traffic has 0.1 ms average queueing delay, also during overload.
- Once the overload mechanism starts, all ECN packets that are not dropped are
  marked. In the thesis nearly none were. The thesis explains it with their low
  queueing delay, but DualPI2 from 2017 also turned off marking based on
  probability during overload.

With UDP in the L4S queue (figure 12.8 and 12.9) DualPI2 is now stable:

- The classic traffic waits about 1 ms, while the L4S queue is kept at 15 ms. In
  the thesis the classic traffic waited 15-40 ms and the probability went up and
  down. The likely reason is the new scheduler between the queues, which the
  thesis pointed to as worth investigating.
- The TCP traffic still gets almost no capacity.

PIE has changed too:

- The probability no longer varies as much as in the thesis.
- The reported probability is higher than the share of dropped packets, e.g.
  28 % and 17 % at 120 Mbit/s. Since 2019 PIE spaces out its drops:
  it never drops before the sum of probabilities since the last drop is 0.85.
  This predicts 18 %.

## Threshold (chapter 13)

Average utilization in percent with one DCTCP flow, over all RTTs from 1 ms to
30 ms (25 ms for 400 Mbit/s):

| Link rate | 1 ms threshold | 5 ms threshold |
| --- | --- | --- |
| 10 Mbit/s | 90-100 | 100 |
| 50 Mbit/s | 91-100 | 100 |
| 100 Mbit/s | 90-99 | 100 |
| 200 Mbit/s | 88-99 | 93-100 |
| 400 Mbit/s | 34-80 | 68-93 |

The conclusion is the same: a threshold of 1 ms gives lower utilization, and
5 ms solves it up to 200 Mbit/s. The loss with 1 ms is smaller than in the
thesis, where utilization fell to about 65 % at 100 Mbit/s and 40 % at
200 Mbit/s (figure 13.1). At 400 Mbit/s it is lower than in the thesis with 5 ms
as well. We don't know why. It may be a limit in the VM.
