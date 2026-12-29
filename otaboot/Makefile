CFLAGS ?= -std=c11 -O1 -g -Wall -Wextra

otaboot: otaboot.c

asan: otaboot.c
	$(CC) $(CFLAGS) -fsanitize=address,undefined -o otaboot-asan otaboot.c

clean:
	rm -f otaboot otaboot-asan

.PHONY: asan clean
