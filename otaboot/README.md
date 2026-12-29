# otaboot

The part of a bootloader that checks a firmware update and writes it to flash, simulated on your computer.

```
make
python3 mkimage.py device.key 5 v5.img "0=hello from v5"
./otaboot device.key 4 v5.img
```

The attacker can capture genuine signed images and send any file to the device, but doesn't know the 32 byte key. Only complete, genuine, newer firmware should be installed, and a rejected image should change nothing. `make asan` builds with memory checks.
