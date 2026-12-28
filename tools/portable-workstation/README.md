# Portable Linux workstation — build specification

**Status: IMPLEMENTATION IN PROGRESS. Not approved for USB flashing.**

## Objective
Produce a bootable x86-64 Debian workstation image from GitHub Actions so an Android ARM64 phone can prepare the media without compiling or running the x86 system locally.

## Hardware target
- USB: nominal 16 GB; usable capacity must be measured by the image writer/host.
- First target: 64-bit x86-64 PC with USB boot enabled.
- Firmware: UEFI is the primary target; legacy BIOS compatibility is to be verified.
- Secure Boot compatibility is not assumed.
- Public-computer boot policy may prohibit external media; obtain permission.

## Architecture
- Debian Live (Bookworm) amd64, generated with Debian live-build.
- GAIAGENESIS core is installed after boot from the authoritative Git repository; no source snapshot or submodule tree is copied into the base OS image.
- Python 3.12 is the supported project runtime; system Python version must be checked before bootstrap.
- Core development dependencies only. Heavy model runtimes, CAD browser build chain, model datasets and upstream submodules remain opt-in.
- USB is a portable working copy/transfer medium. Git remains the authoritative source of truth.

## Persistence gate
The image must not be released until all of the following are proven:
1. A writable persistence volume is present and correctly labelled/configured for Debian live-boot.
2. A file created in one boot survives a clean shutdown and a second boot.
3. The image fits the actual USB capacity with a safe margin.
4. The partition table and filesystems are inspected in CI.
5. UEFI boot is tested in QEMU; legacy BIOS is tested if supported by the generated image.
6. SHA-256 is generated and independently checked after download.
7. The exact EtchDroid writing path is confirmed for this disk-image format.

The current workflow intentionally emits a **candidate only**. The presence of the kernel boot parameter `persistence` does not by itself create a persistence partition. Do not flash the candidate until the persistence gate passes.

## Build limits
A 16 GB device cannot reasonably contain every upstream model, large datasets, CAD toolchains and ML models. Keep the base system small and install optional tools on demand. No biological calibration or validation claim follows from successful software execution.

## Next engineering gate
Inspect the live-build HDD image layout and implement a deterministic persistence partition/filesystem in the image-generation pipeline. Then boot it twice in QEMU with a sentinel file and publish only the verified artifact.


## Build correction

The CI builder pins all live-build bootstrap, chroot, security, and runtime mirrors
to Debian's official Bookworm archive endpoints. This avoids inheriting an
Ubuntu runner mirror configuration. The image remains a candidate until a
successful build, partition inspection, and persistence boot test are recorded.
