CC ?= gcc
CFLAGS ?= -O3 -march=native
PROGS = enum bprobs bprobsn evalb evaln evalT evalc anneal mc gs lbsweep lbanneal

all: $(PROGS)

%: %.c bidir.h bidirnull.h
	$(CC) $(CFLAGS) -o $@ $< -lm

clean:
	rm -f $(PROGS)

.PHONY: all clean
