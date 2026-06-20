#!/bin/sh
# install-romtoolchain.sh — fetch the native romhacking binaries into the worker
# image. Invoked from Dockerfile.worker when --build-arg INSTALL_TOOLCHAIN=1.
#
# Pinned versions live here so worker images are reproducible. These are
# placeholders for early bring-up; fill in real release URLs/checksums before
# enabling in staging/production.
set -eu

echo "install-romtoolchain: this is a scaffold. Wire in real release URLs:"
echo "  - asar         (65816 assembler)      https://github.com/RPGHacker/asar"
echo "  - superfamiconv (CHR <-> PNG)         https://github.com/Optiroc/SuperFamiconv"
echo "  - flips        (.bps patcher)         https://github.com/Alcaro/Flips"
echo "  - Ghidra+PyGhidra (static RE)         https://github.com/NationalSecurityAgency/ghidra"
echo "install-romtoolchain: no binaries installed (placeholder)."
