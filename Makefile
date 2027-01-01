export CPATH := $(CURDIR)/common

# Folder with the tests, available in /opt/testbed in the containers
TEST_PATH ?= $(CURDIR)/examples

all: aqmt schedulers

aqmt:
	$(MAKE) -C aqmt
	$(MAKE) -C aqmt/ta

# Builds and loads the schedulers, needed after each boot
schedulers:
	set -e; for dir in schedulers/*/; do \
		$(MAKE) -C $$dir; \
		$(MAKE) -C $$dir unload; \
		$(MAKE) -C $$dir load; \
	done

aqmt_docker:
	$(MAKE) -C docker

start_docker:
	TEST_PATH="$$(realpath "$(TEST_PATH)")" docker compose -f docker/docker-compose.yml up

ssh_aqm:
	cd docker && ./ssh.sh aqm

clean:
	$(MAKE) -C aqmt clean
	$(MAKE) -C aqmt/ta clean
	for dir in schedulers/*/; do $(MAKE) -C $$dir clean; done

.PHONY: all aqmt schedulers aqmt_docker start_docker ssh_aqm clean
