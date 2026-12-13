# Embedded Memory Layout

**Embedded firmware engineering | Beginner to advanced**

Companion to [HEX](HEX.md) and [ELF](ELF.md). Baseline: 32-bit ARM Cortex-M, GNU tools, illustrative flash application base 0x08004000. No board-specific partition is implied.

## Learning objectives

Understand the format or mechanism, interpret addresses and data, use the relevant tools, and identify integration errors.

## Contents

1. Address space
2. Flash partitions
3. Code and constants
4. Initialized and zero data
5. Stack and heap
6. Alignment and padding
7. MPU and access policy
8. Memory engineering checklist
9. Practical lab

## 1. Address space

![Address space](diagrams/MEMORY_LAYOUT1.svg)

CPU addresses identify locations in a target-specific address map. Flash, SRAM, peripheral registers and system regions are different resources. A mapped address is not necessarily backed by physical RAM.

## 2. Flash partitions

![Flash partitions](diagrams/MEMORY_LAYOUT2.svg)

An illustrative 256 KiB flash region at 0x08000000 reserves 16 KiB for a bootloader and 240 KiB for an application. Real erase-sector boundaries, configuration storage and update slots must determine partition sizes.

## 3. Code and constants

![Code and constants](diagrams/MEMORY_LAYOUT3.svg)

Vectors, executable code and read-only constants typically live in flash on Cortex-M. Some code may run from SRAM for timing or flash programming restrictions, requiring explicit placement and startup copying.

## 4. Initialized and zero data

![Initialized and zero data](diagrams/MEMORY_LAYOUT4.svg)

An initialized global has stored initial bytes and a runtime address. A zero-initialized global usually consumes RAM without a corresponding stored payload. Startup copies .data and clears .bss before C code relies on them.

## 5. Stack and heap

![Stack and heap](diagrams/MEMORY_LAYOUT5.svg)

Stacks hold call state and automatic objects; the heap serves dynamic allocation. On Cortex-M the usual stack grows toward lower addresses. RTOS tasks can have separate stacks; static limits and runtime measurements are both needed.

## 6. Alignment and padding

![Alignment and padding](diagrams/MEMORY_LAYOUT6.svg)

A 4-byte object at an unaligned address may incur penalties or faults depending on instruction and memory type. Aligning sections or structures can introduce padding. Never infer a packed layout from source member sizes alone.

## 7. MPU and access policy

![MPU and access policy](diagrams/MEMORY_LAYOUT7.svg)

Linker placement is not protection. An MPU can enforce configured access and execute permissions if supported and enabled. DMA accessibility and cache behavior depend on the actual SoC and memory region.

## 8. Memory engineering checklist

![Memory engineering checklist](diagrams/MEMORY_LAYOUT8.svg)

Budget flash payload, RAM statics, heap, all task stacks, interrupt nesting and margins. Use map/ELF analysis for static costs and stress measurements for runtime peaks. Verify reset, update and low-power retention behavior on hardware.

## 9. Practical lab

```c
#include <stdint.h>
const uint32_t limit = 100U;
uint32_t counter = 5U;
uint32_t errors;
```
Typical placement: limit in .rodata (if emitted), counter in .data, errors in .bss. Inspect with `arm-none-eabi-nm -S firmware.elf` and `arm-none-eabi-objdump -h firmware.elf`. Compiler elimination and custom attributes can change placement. Exercise: calculate the application end (exclusive 0x08040000) and verify that an image of 0x3C001 bytes exceeds the partition.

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
