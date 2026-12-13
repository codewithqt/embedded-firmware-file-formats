# DWARF Debug Information

**Embedded firmware engineering | Beginner to advanced**

Companion to [HEX](HEX.md) and [ELF](ELF.md). Baseline: 32-bit ARM Cortex-M, GNU tools, illustrative flash application base 0x08004000. No board-specific partition is implied.

## Learning objectives

Understand the format or mechanism, interpret addresses and data, use the relevant tools, and identify integration errors.

## Contents

1. Purpose
2. Debug sections
3. DIE hierarchy
4. Source line mapping
5. Variable locations
6. Call frames
7. Optimization and inlining
8. Separate debug files
9. Practical lab

## 1. Purpose

![Purpose](diagrams/DWARF1.svg)

DWARF describes source-level concepts for a debugger. ELF is a container; DWARF is a debug representation often stored in ELF sections. The examples use DWARF 5 as a fixed teaching baseline.

## 2. Debug sections

![Debug sections](diagrams/DWARF2.svg)

Typical DWARF 5 sections include .debug_info, .debug_abbrev, .debug_line, .debug_str, .debug_loclists and .debug_rnglists. Not every file contains every section. Earlier DWARF versions use different representations.

## 3. DIE hierarchy

![DIE hierarchy](diagrams/DWARF3.svg)

Debugging information entries describe compilation units, functions, variables and types. Tags identify the entry kind; attributes carry names, types, ranges or references. Abbreviation tables describe entry layouts.

## 4. Source line mapping

![Source line mapping](diagrams/DWARF4.svg)

The line program produces address-to-source mappings. Multiple instructions may share a line, and optimized code can reorder or eliminate source statements. A source line is not a guaranteed single instruction.

## 5. Variable locations

![Variable locations](diagrams/DWARF5.svg)

A variable may live in a register, memory, a constant value or different places over its lifetime. Location lists associate descriptions with instruction ranges; an optimized variable may be unavailable.

## 6. Call frames

![Call frames](diagrams/DWARF6.svg)

Call frame information describes how to recover caller state, using a canonical frame address and register rules. .debug_frame and .eh_frame have related but distinct conventions; ARM may also use EHABI unwind tables.

## 7. Optimization and inlining

![Optimization and inlining](diagrams/DWARF7.svg)

With optimization, the debugger may show inlined call sites, noncontiguous ranges or optimized-out values. -Og can improve debugging but is not equivalent to production optimization. Debug the exact production build when diagnosing field failures.

## 8. Separate debug files

![Separate debug files](diagrams/DWARF8.svg)

Keep an exact matching unstripped ELF or separate debug file for every released image. A build ID or hash helps associate artifacts. Removing debug-only sections normally does not remove loadable instructions, but verify the exported flash image.

## 9. Practical lab

```sh
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -Og -gdwarf-5 -c main.c -o main.o
arm-none-eabi-readelf --debug-dump=info firmware.elf
arm-none-eabi-readelf --debug-dump=decodedline firmware.elf
arm-none-eabi-addr2line -e firmware.elf -f -C 0x08004100
arm-none-eabi-objcopy --only-keep-debug firmware.elf firmware.debug
```
Use the actual linked instruction address, not the example address blindly. For a stacked PC, verify the fault frame and exact build before resolving it. Exercise: compare -Og and -O2 using the same source.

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
