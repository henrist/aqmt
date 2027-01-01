# Builds the kernel's file with aqmt.patch applied, see README.md

export CPATH := $(CURDIR)/../../common

all: build/$(MODULE).c
	echo 'obj-m := $(MODULE).o' >build/Kbuild
	$(MAKE) -C /lib/modules/$(shell uname -r)/build M=$(CURDIR)/build modules

build/$(MODULE).c: $(MODULE).c aqmt.patch
	mkdir -p build
	patch --merge -o $@ $^

patch:
	test -f build/$(MODULE).c
	diff -u --label a/$(MODULE).c --label b/$(MODULE).c $(MODULE).c build/$(MODULE).c >aqmt.patch || [ $$? = 1 ]

load:
	sudo insmod build/$(MODULE).ko

unload:
	-sudo rmmod $(MODULE)

clean:
	rm -rf build

.PHONY: all patch load unload clean
