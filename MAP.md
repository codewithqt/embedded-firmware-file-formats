# Linker MAP File Analysis

**Embedded firmware engineering | Beginner to advanced**

Companion to [HEX](HEX.md) and [ELF](ELF.md). Baseline: 32-bit ARM Cortex-M, GNU tools, illustrative flash application base 0x08004000. No board-specific partition is implied.

## Learning objectives

Understand the format or mechanism, interpret addresses and data, use the relevant tools, and identify integration errors.

## Contents

1. Why a map matters
2. Memory configuration
3. Input versus output sections
4. VMA and LMA
5. Worked budget
6. Symbols and libraries
7. Garbage collection
8. Regression analysis
9. Practical lab

## 1. Why a map matters

![Why a map matters](diagrams/MAP1.svg)

A map is a linker report, not a flashable image. It explains which input objects contributed to output sections, addresses and sizes. Its syntax depends on linker and options.

## 2. Memory configuration

![Memory configuration](diagrams/MAP2.svg)

An illustrative application region starts at 0x08004000 and spans 240 KiB; RAM starts at 0x20000000 and spans 128 KiB. End addresses are exclusive. Actual MCU regions and boot reservations must be verified.

## 3. Input versus output sections

![Input versus output sections](diagrams/MAP3.svg)

The linker collects input sections such as .text.foo from foo.o into an output section .text. A map exposes the contribution and its address; it may also show alignment gaps.

## 4. VMA and LMA

![VMA and LMA](diagrams/MAP4.svg)

A .data output section can run in RAM but have initial bytes in flash. Map reports often show a load address when different. Count these bytes once in each respective memory budget.

## 5. Worked budget

![Worked budget](diagrams/MAP5.svg)

If .text occupies 0x400, .rodata 0x100, .data 0x40 and .bss 0x100, the simplified flash payload is 0x540 (1344 bytes) and static RAM is 0x140 (320 bytes). Alignment, vectors and reserved regions may increase totals.

## 6. Symbols and libraries

![Symbols and libraries](diagrams/MAP6.svg)

Search for a symbol and its defining object. Archive members are generally extracted to satisfy unresolved references; options such as whole-archive alter this. Compare map with nm and ELF section tables.

## 7. Garbage collection

![Garbage collection](diagrams/MAP7.svg)

Compile with function/data sections and link with --gc-sections to allow unreachable sections to be removed. KEEP protects roots such as vector tables; discarded sections are not necessarily errors.

## 8. Regression analysis

![Regression analysis](diagrams/MAP8.svg)

Compare maps from matching toolchains and configurations. Attribute growth to sections and object contributions. Check linker fill, alignment and duplicated libraries before blaming source code.

## 9. Practical lab

```sh
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -T firmware.ld -Wl,-Map=firmware.map,--cref -o firmware.elf startup.o main.o
arm-none-eabi-size -A firmware.elf
arm-none-eabi-nm -S --size-sort firmware.elf
```
Illustrative report (not captured output):
```text
.text   0x08004000  0x400
.rodata 0x08004400  0x100
.data   0x20000000  0x40 load address 0x08004500
.bss    0x20000040  0x100
```
Exercise: introduce a used 512-byte static buffer and explain the RAM change.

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
