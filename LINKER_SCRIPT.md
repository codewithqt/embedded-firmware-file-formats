# GNU Linker Scripts

**Embedded firmware engineering | Beginner to advanced**

Companion to [HEX](HEX.md) and [ELF](ELF.md). Baseline: 32-bit ARM Cortex-M, GNU tools, illustrative flash application base 0x08004000. No board-specific partition is implied.

## Learning objectives

Understand the format or mechanism, interpret addresses and data, use the relevant tools, and identify integration errors.

## Contents

1. Role of the linker script
2. MEMORY regions
3. SECTIONS mapping
4. VMA and LMA
5. BSS and NOLOAD
6. Vector table and roots
7. Stack and heap
8. Verification
9. Practical lab

## 1. Role of the linker script

![Role of the linker script](diagrams/LINKER_SCRIPT1.svg)

The script turns input sections into output sections and assigns addresses. It does not itself execute startup copies or clear RAM.

## 2. MEMORY regions

![MEMORY regions](diagrams/LINKER_SCRIPT2.svg)

MEMORY defines named address ranges with ORIGIN and LENGTH. Attributes help select regions for orphan sections; they are not hardware MPU permissions. A region overflow should fail the link.

## 3. SECTIONS mapping

![SECTIONS mapping](diagrams/LINKER_SCRIPT3.svg)

The location counter dot tracks output placement. Wildcards collect input sections. ALIGN rounds the location to an alignment boundary. Symbols can mark section boundaries without allocating storage themselves.

## 4. VMA and LMA

![VMA and LMA](diagrams/LINKER_SCRIPT4.svg)

Use > RAM AT> FLASH for initialized writable data. ADDR returns the runtime address and LOADADDR returns its load address. Startup code copies the bytes using linker symbols.

## 5. BSS and NOLOAD

![BSS and NOLOAD](diagrams/LINKER_SCRIPT5.svg)

BSS normally has no stored initialization payload and is cleared by startup. NOLOAD is a linker section attribute, not an instruction to preserve RAM automatically. A noinit section must be excluded from startup clearing.

## 6. Vector table and roots

![Vector table and roots](diagrams/LINKER_SCRIPT6.svg)

KEEP(*(.isr_vector)) retains the vector section under garbage collection. The actual vector base and alignment must match the MCU and boot scheme. ENTRY sets ELF entry metadata; reset hardware reads the vector table.

## 7. Stack and heap

![Stack and heap](diagrams/LINKER_SCRIPT7.svg)

Reserve stack space and define bounds rather than relying on a single top-of-RAM symbol. A heap may use a fixed region or allocator-specific policy. Link-time assertions catch static overlaps, not runtime exhaustion.

## 8. Verification

![Verification](diagrams/LINKER_SCRIPT8.svg)

Inspect ELF section and program headers, map addresses and linker symbols. Test a deliberate overflow to ensure the build fails. Check orphan sections, unwind tables, constructor arrays and startup requirements for the actual toolchain.

## 9. Practical lab

Illustrative minimal C-only linker fragment, not a complete vendor script:
```ld
ENTRY(Reset_Handler)
MEMORY {
 FLASH (rx) : ORIGIN = 0x08004000, LENGTH = 240K
 RAM (rwx) : ORIGIN = 0x20000000, LENGTH = 128K
}
SECTIONS {
 .isr_vector : { KEEP(*(.isr_vector)) } > FLASH
 .text : { *(.text .text.*) *(.rodata .rodata.*) } > FLASH
 .ARM.extab : { *(.ARM.extab*) } > FLASH
 .ARM.exidx : { *(.ARM.exidx*) } > FLASH
 .data : { . = ALIGN(4); _sdata = .; *(.data .data.*) . = ALIGN(4); _edata = .; } > RAM AT> FLASH
 _sidata = LOADADDR(.data);
 .bss (NOLOAD) : { . = ALIGN(4); _sbss = .; *(.bss .bss.*) *(COMMON) . = ALIGN(4); _ebss = .; } > RAM
 _estack = ORIGIN(RAM) + LENGTH(RAM);
 _stack_limit = _estack - 2048;
 ASSERT(_ebss <= _stack_limit, "RAM overlaps reserved stack")
}
```
Supply matching startup and vendor-specific vector alignment, constructor sections, heap policy and orphan handling before use. The assertion is a static check, not a runtime guard. Exercise: reduce RAM length and verify overflow.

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
