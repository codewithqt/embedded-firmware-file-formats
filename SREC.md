# Motorola S-Record

**Embedded firmware engineering | Beginner to advanced**

Companion to [HEX](HEX.md) and [ELF](ELF.md). Baseline: 32-bit ARM Cortex-M, GNU tools, illustrative flash application base 0x08004000. No board-specific partition is implied.

## Learning objectives

Understand the format or mechanism, interpret addresses and data, use the relevant tools, and identify integration errors.

## Contents

1. Purpose
2. Record anatomy
3. Record families
4. Checksum example
5. Address interpretation
6. Sparse images
7. Termination and count
8. Parser design
9. Practical lab

## 1. Purpose

![Purpose](diagrams/SREC1.svg)

S-Record is ASCII-encoded addressed binary data. Unlike BIN, it carries record addresses and a per-record checksum. It does not inherently provide authentication.

## 2. Record anatomy

![Record anatomy](diagrams/SREC2.svg)

Each line starts with S and a type digit, followed by a byte count, address, data and checksum. The count includes address, data and checksum bytes, excluding the S/type and count byte itself.

## 3. Record families

![Record families](diagrams/SREC3.svg)

S0 carries header data; S1, S2 and S3 carry data with 2, 3 and 4 address bytes respectively. S5/S6 optionally count data records using 2/3 address bytes; S7/S8/S9 terminate with 4/3/2-byte start addresses. S4 is reserved.

## 4. Checksum example

![Checksum example](diagrams/SREC4.svg)

S3090800400001020304A4 contains count 09, address 08004000, data 01 02 03 04, checksum A4. The sum before checksum is 0x5B; the ones complement is 0xA4. Including checksum gives low byte FF.

## 5. Address interpretation

![Address interpretation](diagrams/SREC5.svg)

An S3 record at 0x08004000 with four data bytes maps them to 0x08004000 through 0x08004003. Unlike Intel HEX extended addressing, the complete 32-bit address is in that record.

## 6. Sparse images

![Sparse images](diagrams/SREC6.svg)

Records can describe separated address ranges without encoding all the intervening bytes. Do not silently program holes or overlaps. Define whether overlaps are rejected and whether gaps remain untouched.

## 7. Termination and count

![Termination and count](diagrams/SREC7.svg)

The optional S5/S6 count is the number of data records, not the number of data bytes. A termination record gives an execution-start address where applicable; it does not automatically select the Cortex-M reset vector.

## 8. Parser design

![Parser design](diagrams/SREC8.svg)

Validate ASCII, type, byte count, required address width, checksum, permitted ranges, overflow, count and termination policy before programming. Reject unsupported types explicitly.

## 9. Practical lab

```sh
arm-none-eabi-objcopy -O srec --srec-forceS3 firmware.elf firmware.srec
```
Worked minimal example:
```text
S3090800400001020304A4
S5030001FB
S70508004000B2
```
Exercise: change 04 to 05 without adjusting A4; the checksum must fail. Start address here is illustrative and not a validated executable reset handler.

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
