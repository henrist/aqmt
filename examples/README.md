# Examples

| Test | What it shows | Number of tests |
| --- | --- | --- |
| [`basic.py`](./basic.py) | CUBIC with and without ECN on PIE, FQ-CoDel and pfifo | 18 |
| [`prague-vs-cubic.py`](./prague-vs-cubic.py) | TCP Prague and CUBIC sharing a link on DualPI2, PIE and FQ-CoDel | 18 |
| [`overload-udp.py`](./overload-udp.py) | More UDP traffic than the link can carry | 96 |
| [`overload-mixed.py`](./overload-mixed.py) | The same, together with TCP traffic | 564 |
| [`threshold.py`](./threshold.py) | DCTCP with different marking thresholds in DualPI2 | 118 |

Start with `basic.py`. Results from some of the others are found in
[docs](../docs).

## Getting started using Docker

The schedulers need a matching kernel, currently Linux 7.4, and its headers.
They replace the kernel's own, which must not be in use. Most distributions use
`fq_codel` by default. The easiest way is to use the
[virtual machine](../vm/README.md), where all of this is taken care of.
Otherwise:

Follow https://docs.docker.com/engine/installation/linux/ubuntu/
to install Docker CE.

Follow https://docs.docker.com/compose/install/ to install Docker Compose v2.

Follow https://docs.docker.com/engine/installation/linux/linux-postinstall/
to be able to use Docker without sudo. (Note that this is similar to having
full sudo access all time for that user.)

```bash
sudo apt install \
  g++ \
  libpcap-dev \
  make \
  patch
```

### Building

Build the programs used by the framework, and build and load the schedulers:

```bash
git clone https://github.com/henrist/aqmt.git
cd aqmt
make
```

As we are going to use Docker, also run:

```bash
make aqmt_docker
```

This might take some time, as it will build the Docker image including our
needed packages, compile iproute2, and add other utilities.

### Run Docker containers and connect to AQM container

Start the Docker containers in a seperate terminal:

```bash
make start_docker
```

If everything goes well, you will now have 6 running Docker containers.
Go back to your first terminal.

SSH into the AQM container:

```bash
make ssh_aqm
```

You are now inside the Docker container! This folder with examples is available
in `/opt/testbed`, and you should be at that directory. The whole repository is
available in `/opt/aqmt`, and you should have access to all the programs and
variables we are using. Note that files you add outside of these directories
will not be visible to you outside Docker!

You can try this by:

```bash
echo $IP_CLIENTA
aqmt-show-setup
```

### Running a test

While you are connected with SSH to the AQM container, start tmux, which
is a terminal multiplexer allowing us to have multiple terminals:

```bash
tmux
```

You can now run the example test. For fun, we run it interactivly so we
can look what is going on. This is why we need tmux.

```bash
TEST_INTERACTIVE=1 ./basic.py
```

Accept to start the test.

When the test is finished, you can have a look inside `results/basic`
directory which will contain all the test data, as well as plottings
from the test!

Starting a test again after an interruption skips the parts already done. Press
Ctrl+C twice to stop, as pressing it once stores the test you interrupted.

### Your own tests

Feel free to edit the example and design your own tests. They don't have to be
in this repository:

```bash
make start_docker TEST_PATH=/path/to/your/tests
```

### The results

Here is an image showing you a test in progress:

![Test in progress](test-in-progress.png)

Graph comparing the tests:

![Comparison of tests](test-comparison.png)

And to be able to get an understanding of what happened during a test,
all tests generate a flow plot. Here is the one for fq_codel with
50 Mbps and 50 ms base RTT:

![Flow plot of fq_codel 50 mbit and 50 ms base RTT](test-fq-codel-50-50.png)
