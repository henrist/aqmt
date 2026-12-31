FROM ubuntu:26.04 AS iproute2

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
         bison \
         build-essential \
         ca-certificates \
         flex \
         git \
         libcap-dev \
         libelf-dev \
         libmnl-dev \
         pkg-config

COPY container/iproute2-patches /opt/iproute2-patches
RUN git clone --depth=1 --branch=v7.4.0 https://git.kernel.org/pub/scm/network/iproute2/iproute2.git /opt/iproute2 \
    && cd /opt/iproute2 \
    && find /opt/iproute2-patches -name "*.patch" -print0 | sort -z | \
         xargs --no-run-if-empty -0 -n1 patch -p1 -f --fuzz=3 -i \
    && make \
    && make install DESTDIR=/out SBINDIR=/usr/sbin


FROM ubuntu:26.04
LABEL maintainer="Henrik Steen <henrist@henrist.net>"

# set up ssh and custom packages
ADD container/speedometer.patch /opt/
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
         bc \
         ca-certificates \
         ethtool \
         gnuplot-nox \
         inotify-tools \
         iproute2 \
         iputils-ping \
         iperf \
         iperf3 \
         iptraf-ng \
         ipython3 \
         less \
         net-tools \
         netcat-openbsd \
         nmap \
         openssh-server \
         patch \
         pcp \
         procps \
         psmisc \
         python3-numpy \
         python3-plumbum \
         speedometer \
         sudo \
         tcpdump \
         tmux \
         vim \
         wget \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /run/sshd \
    \
    && patch /usr/bin/speedometer /opt/speedometer.patch \
    \
    # dont check host keys when connecting
    && sed -i 's/#   StrictHostKeyChecking .*/    StrictHostKeyChecking no/' /etc/ssh/ssh_config \
    \
    # optimize ssh connection by persisting connection
    && echo "Host 10.25.0.*" >>/etc/ssh/ssh_config \
    && echo "    ControlMaster auto" >>/etc/ssh/ssh_config \
    && echo "    ControlPersist yes" >>/etc/ssh/ssh_config \
    && echo "    ControlPath ~/.ssh/socket-%r@%h:%p" >>/etc/ssh/ssh_config \
    && echo "    AddressFamily inet" >>/etc/ssh/ssh_config \
    \
    && echo ". /aqmt-vars.sh" >>/etc/bash.bashrc \
    && echo "cd /opt/testbed" >>/etc/bash.bashrc \
    && echo ". /aqmt-vars.sh" >>/etc/profile.d/aqmt.sh \
    && echo 'PATH="/opt/aqmt/bin:$PATH"' >>/etc/bash.bashrc \
    && echo 'export PYTHONPATH="/opt/aqmt:$PYTHONPATH"' >>/etc/bash.bashrc \
    \
    # set up greedy
    && wget -nv -O /usr/bin/greedy https://github.com/henrist/greedy/releases/download/v0.1/greedy \
    && chmod +x /usr/bin/greedy

# replaces the packaged tc and ip with our patched build
COPY --from=iproute2 /out/ /

# create a file that can be used to identify we are in Docker
RUN touch /.dockerenv

ADD container/entrypoint.sh /entrypoint.sh

EXPOSE 22
ENTRYPOINT ["/entrypoint.sh"]
CMD ["/usr/sbin/sshd", "-D"]
