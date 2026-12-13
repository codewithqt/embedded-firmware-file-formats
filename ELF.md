# ELF File Analysis

**Embedded firmware engineering • Beginner to advanced**

Examples use byte-addressed ARM Cortex-M firmware and GNU tools. Addresses are illustrative, not a board-specific flash partition.

## Contents

1. Build lifecycle
2. ELF identification
3. File layout
4. ELF header fields
5. Sections and C source
6. Sections versus segments
7. VMA and LMA
8. Startup and vector table
9. Linker script
10. Symbol tables and relocation
11. Debug information
12. Memory budget
13. Practical GNU tool commands
14. Generating flash images
15. Linux versus bare metal
16. Engineering verification checklist

## 1. Build lifecycle

![Build lifecycle](diagrams/ELF1.svg)

An ELF file is a binary container for machine code and metadata. Compilers create relocatable ELF objects; a linker resolves references and places sections into memory. A linked ELF can be used by a debugger or converted to a flashing image. ELF is not restricted to Linux; bare-metal ARM firmware commonly uses it too.

## 2. ELF identification

![ELF identification](diagrams/ELF2.svg)

The first 16 bytes are `e_ident`. Magic is `7F 45 4C 46`. EI_CLASS = 1 for ELF32, 2 for ELF64; EI_DATA = 1 little-endian, 2 big-endian. EI_VERSION is normally 1. The remaining identification bytes include ABI and padding. The ELF header is normally 52 bytes in ELF32 and 64 in ELF64. Never interpret a file using host-native struct layout without checking class, byte order and bounds.

## 3. File layout

![File layout](diagrams/ELF3.svg)

The ELF header points to program and section header tables through file offsets. Section contents and tables need not appear in the diagram’s order. A relocatable object may have no program headers; an executable can be usable without section headers. `.bss` typically has type SHT_NOBITS and occupies memory but no corresponding payload bytes.

## 4. ELF header fields

![ELF header fields](diagrams/ELF4.svg)

| Field | ELF32 bytes | Purpose |
|---|---:|---|
| e_ident | 16 | Identification |
| e_type, e_machine | 2 each | Kind and architecture |
| e_version | 4 | Version |
| e_entry | 4 | Entry address |
| e_phoff, e_shoff | 4 each | Table file offsets |
| e_flags | 4 | Architecture flags |
| e_ehsize, e_phentsize, e_phnum | 2 each | Header sizes/count |
| e_shentsize, e_shnum, e_shstrndx | 2 each | Section table metadata |

`ET_REL` is relocatable, `ET_EXEC` executable, `ET_DYN` shared object or PIE, and `ET_CORE` core dump. EM_ARM is 40.

## 5. Sections and C source

![Sections and C source](diagrams/ELF5.svg)

```c
const unsigned magic = 0x12345678;
unsigned counter = 5;
unsigned errors;
void increment(void) { counter++; }
```
Typically `magic` is in `.rodata`, `counter` in `.data`, `errors` in `.bss`, and `increment` in `.text`. Optimizers may remove or merge objects, and linker scripts may rename or combine sections. Automatic local variables generally use registers or stack, not a permanent ELF section per variable.

## 6. Sections versus segments

![Sections versus segments](diagrams/ELF6.svg)

Sections organize linking and inspection. Program headers describe segments for loading. A PT_LOAD segment can contain several sections. ELF32 program headers are normally 32 bytes and section headers 40 bytes; ELF64 sizes are 56 and 64. `p_offset` is a file offset, `p_vaddr` is a virtual/run address, `p_paddr` has platform-dependent meaning, `p_filesz` is the file-backed extent, `p_memsz` the memory extent. For PT_LOAD, file size cannot exceed memory size.

## 7. VMA and LMA

![VMA and LMA](diagrams/ELF7.svg)

VMA is where a section is accessed at runtime. LMA is where its initial contents are stored/loaded in the GNU linker model. In typical Cortex-M firmware `.data` has RAM VMA 0x20000000 and flash LMA 0x08004400. The startup code copies initial bytes to RAM. `objdump -h` shows VMA and LMA; `readelf -l` helps inspect segment mappings, but do not universally equate p_paddr with LMA.

## 8. Startup and vector table

![Startup and vector table](diagrams/ELF8.svg)

Cortex-M reset normally obtains the initial MSP and reset handler address from the active vector table. This is not the same mechanism as a Linux loader using `e_entry`. Startup initializes `.data`, zeros `.bss`, performs platform/runtime initialization and calls `main`. A bootloader jumping to an application must obey the MCU-specific vector table, interrupt and stack handoff requirements.

## 9. Linker script

![Linker script](diagrams/ELF9.svg)

Illustrative GNU ld fragment (not a complete board linker script):
```ld
MEMORY {
 FLASH (rx) : ORIGIN = 0x08004000, LENGTH = 112K
 RAM (rwx) : ORIGIN = 0x20000000, LENGTH = 64K
}
SECTIONS {
 .text : { KEEP(*(.isr_vector)) *(.text*) *(.rodata*) } > FLASH
 .data : { _sdata = .; *(.data*) _edata = .; } > RAM AT> FLASH
 _sidata = LOADADDR(.data);
 .bss (NOLOAD) : { _sbss = .; *(.bss*) *(COMMON) _ebss = .; } > RAM
}
```
Startup uses these symbols for copy/zero loops. A production script must also handle alignment, stack, heap, unwind tables, constructors and board-specific memory requirements.

## 10. Symbol tables and relocation

![Symbol tables and relocation](diagrams/ELF10.svg)

A symbol associates a name with a value, size, binding, type and section reference. `.symtab` and `.strtab` support linking and inspection; `.dynsym` is used for dynamic linking where applicable. A relocation tells the linker how to adjust a reference once its destination is resolved. `.rel.*` encodes implicit addends; `.rela.*` stores explicit addends. ARM relocation formulas depend on the relocation type and instruction encoding.

## 11. Debug information

![Debug information](diagrams/ELF11.svg)

DWARF sections such as `.debug_info`, `.debug_line` and `.debug_abbrev` allow mapping machine code to source, types and scopes. They normally do not consume target flash. `-g` enables debug information, and optimization can still make variables unavailable. Preserve the exact unstripped ELF corresponding to a shipped firmware build.

## 12. Memory budget

![Memory budget](diagrams/ELF12.svg)

Illustrative sizes: code/read-only = 1024 bytes, initialized data = 64 bytes, BSS = 256 bytes. Minimum payload in flash is roughly 1088 bytes; static RAM is 320 bytes. Alignment, vectors, metadata, other sections, stack, heap and reserved areas can increase actual usage. ELF disk size includes headers and debug metadata and is not flash usage. Use the linker map and memory regions for the authoritative budget.

## 13. Practical GNU tool commands

![Practical GNU tool commands](diagrams/ELF13.svg)

```sh
arm-none-eabi-readelf -h firmware.elf
arm-none-eabi-readelf -S -W firmware.elf
arm-none-eabi-readelf -l -W firmware.elf
arm-none-eabi-readelf -s -W firmware.elf
arm-none-eabi-objdump -h firmware.elf
arm-none-eabi-objdump -d -S firmware.elf
arm-none-eabi-nm -S --size-sort firmware.elf
arm-none-eabi-size -A firmware.elf
arm-none-eabi-addr2line -e firmware.elf -f 0x08004100
```
Use `-Wl,-Map=firmware.map` when linking. Compare disassembly, symbols and section placement; a crash PC is meaningful only against the matching firmware build. Commands require the GNU Arm toolchain.

## 14. Generating flash images

![Generating flash images](diagrams/ELF14.svg)

```sh
arm-none-eabi-objcopy -O ihex firmware.elf firmware.hex
arm-none-eabi-objcopy -O binary firmware.elf firmware.bin
```
GNU objcopy binary output starts at the lowest copied section load address and can include gaps. It discards symbols and relocation information. HEX stores addressed bytes. Do not assume the ELF entry address is the binary base. Check the actual copied sections and resulting ranges before deployment.

## 15. Linux versus bare metal

![Linux versus bare metal](diagrams/ELF15.svg)

Linux typically loads PT_LOAD segments into virtual memory and initializes the zero-filled portion, potentially using a dynamic interpreter. Bare-metal Cortex-M boots through its vector table and startup code, with physical flash/RAM configured by the linker and hardware. The ELF container is shared, but execution environments differ.

## 16. Engineering verification checklist

![Engineering verification checklist](diagrams/ELF16.svg)

Check ELF magic, class, byte order, architecture, section and segment bounds, expected flash/RAM regions, vector table placement, initial stack and reset handler, load-address overlaps, memory budget and matching debug artifacts. For an external ELF parser, validate offsets/count multiplication without overflow, support or reject extended numbering explicitly, and do not trust malformed file contents. These examples are conceptual; no board-specific firmware build or hardware test was performed.

## References

- [System V ELF gABI](https://gabi.xinuos.com/)
- [GNU Binutils](https://sourceware.org/binutils/docs/binutils/)
- [GNU ld manual](https://sourceware.org/binutils/docs/ld/)
- [Arm ABI specifications](https://github.com/ARM-software/abi-aa)