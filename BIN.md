# Raw Binary Firmware

**Embedded firmware engineering | Beginner to advanced**

Companion to [HEX](HEX.md) and [ELF](ELF.md). Baseline: 32-bit ARM Cortex-M, GNU tools, illustrative flash application base 0x08004000. No board-specific partition is implied.

## Learning objectives

Understand the format or mechanism, interpret addresses and data, use the relevant tools, and identify integration errors.

## Contents

1. From ELF to BIN
2. Offsets and addresses
3. Byte order
4. Gaps and padding
5. Vector table
6. Export and inspection
7. Firmware packaging
8. Bootloader workflow
9. Practical lab

## 1. From ELF to BIN

![From ELF to BIN](diagrams/BIN1.svg)

A raw binary is a sequence of bytes, not a container with an address table. The linker determines placement; the conversion exports loadable contents. The programming tool must know the intended base address independently.

## 2. Offsets and addresses

![Offsets and addresses](diagrams/BIN2.svg)

For a contiguous image starting at 0x08004000, byte offset 0x24 maps to 0x08004024. A file offset is not a CPU address until the base is supplied. A wrong base can destroy another flash partition.

## 3. Byte order

![Byte order](diagrams/BIN3.svg)

The bytes 00 00 02 20 encode 0x20020000 when interpreted as a little-endian 32-bit word. BIN itself has no endianness marker; the target and data type determine interpretation.

## 4. Gaps and padding

![Gaps and padding](diagrams/BIN4.svg)

Two four-byte load ranges at offsets 0 and 16 require a 20-byte flat image if both are exported. The twelve intervening bytes are padding, not necessarily meaningful firmware. Use an explicit fill policy; 0xFF often matches erased flash but is not universal.

## 5. Vector table

![Vector table](diagrams/BIN5.svg)

On Cortex-M, the first vector word is normally the initial MSP and the second is the reset-handler address with Thumb bit set. An application at a nonzero flash offset may require vector relocation by the bootloader. Validate stack range, executable range and alignment against the actual target.

## 6. Export and inspection

![Export and inspection](diagrams/BIN6.svg)

Use objcopy and inspect the result before flashing. The lowest copied load address defines the beginning of the binary; it need not equal the beginning of physical flash.

## 7. Firmware packaging

![Firmware packaging](diagrams/BIN7.svg)

A manifest can carry target ID, base, length, version, hash and signature. Those fields are external to an ordinary raw binary. A CRC detects accidental errors but does not authenticate firmware.

## 8. Bootloader workflow

![Bootloader workflow](diagrams/BIN8.svg)

Validate metadata and permitted address range before erase. Authenticate the image, program according to device rules, read back or verify, and commit only when the update policy succeeds. Preserve recovery after power loss.

## 9. Practical lab

```sh
arm-none-eabi-objcopy -O binary --gap-fill 0xFF firmware.elf firmware.bin
arm-none-eabi-objdump -h firmware.elf
xxd -g1 -l64 firmware.bin
```
On Windows without xxd, use `Format-Hex -Path firmware.bin`. Confirm the lowest exported LMA and file length; do not flash until the partition base is known. Exercise: create two load ranges 16 bytes apart and verify the padding.

## Review questions

1. What information is supplied by the file or mechanism, and what must come from the target configuration?
2. How would an incorrect address or memory assumption be detected before deployment?
3. Which tool output or runtime measurement would independently verify the result?

## References

- [GNU Binutils objcopy](https://sourceware.org/binutils/docs/binutils/objcopy.html)
- [GNU linker documentation](https://sourceware.org/binutils/docs/ld.html)
- [DWARF 5 standard](https://dwarfstd.org/dwarf5std.html)

## Validation scope

Examples are illustrative, not hardware-tested or captured tool output. Commands require a suitable ARM GNU toolchain, linked firmware and matching startup code. Verify device memory and erase geometry against vendor documentation.
