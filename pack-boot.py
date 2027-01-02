#!/usr/bin/env python3
"""Pack an Android boot image (header v0) for OPPO A57 / lk2nd fastboot boot.

Usage: pack-boot.py Image.gz-dtb ramdisk.cpio.gz boot.img [cmdline]
Params from A57 BoardConfig: base 0x80000000, pagesize 2048,
kernel offset 0x8000, ramdisk offset 0x1000000, tags offset 0x100.
"""
import hashlib, struct, sys

def pad(f, page):
    n = f.tell() % page
    if n:
        f.write(b"\0" * (page - n))

def main():
    kernel = open(sys.argv[1], "rb").read()
    ramdisk = open(sys.argv[2], "rb").read()
    out = sys.argv[3]
    cmdline = (sys.argv[4] if len(sys.argv) > 4 else
               "console=tty0 loglevel=8 earlyprintk ignore_loglevel printk.devkmsg=on").encode()
    base, page = 0x80000000, 2048
    kaddr, raddr, saddr, taddr = base+0x8000, base+0x1000000, 0, base+0x100
    sha = hashlib.sha1()
    for blob in (kernel, ramdisk, b""):
        sha.update(blob); sha.update(struct.pack("<I", len(blob)))
    header = struct.pack(
        "<8s10I16s512s32s1024s",
        b"ANDROID!", len(kernel), kaddr, len(ramdisk), raddr,
        0, saddr, taddr, page, 0, 0,          # second, tags, page, hdr_ver, os_ver
        b"oppo-a57", cmdline, sha.digest() + b"\0"*12, b"")
    assert len(header) == 1632, len(header)
    with open(out, "wb") as f:
        f.write(header); pad(f, page)
        f.write(kernel); pad(f, page)
        f.write(ramdisk); pad(f, page)
    print(f"{out}: kernel={len(kernel)} ramdisk={len(ramdisk)}")

if __name__ == "__main__":
    main()
