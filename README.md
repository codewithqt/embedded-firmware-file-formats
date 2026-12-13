# Embedded Firmware File Formats

A visual engineering guide to firmware build artifacts, linker configuration, memory layout, debugging and programming. Examples use GNU tools and ARM Cortex-M; addresses are illustrative and must be checked against the target device.

## 1. Firmware build and conversion pipeline

![Firmware build and conversion pipeline showing source, object files, memory layout, linker script, MAP, ELF, DWARF, BIN, HEX and SREC](diagrams/firmware-build-pipeline.svg)

*Firmware build and conversion pipeline. DWARF information is optional and depends on compiler and linker settings.*

The compiler and assembler generate relocatable object files. The linker combines them according to the linker script, which is designed around the target memory layout. It produces the linked ELF and, when requested, a MAP report. DWARF debug information may be retained in the ELF or stored separately. GNU objcopy can export the firmware payload as BIN, Intel HEX or Motorola S-Record. A compatible programmer may also accept ELF directly.

## 2. What each artifact does

| Topic | Artifact | Main purpose | Address information | Direct programming input? |
|---|---|---|---|---|
| [Memory layout](MEMORY_LAYOUT.md) | Target memory map | Defines available regions and partitions | Physical address ranges | No |
| [Linker script](LINKER_SCRIPT.md) | .ld | Controls section placement | Region definitions, VMA/LMA rules | No |
| [ELF](ELF.md) | .elf | Linked code, data and metadata | Section/segment addresses | Tool-dependent |
| [MAP](MAP.md) | .map | Reports linker allocation and symbols | Linker-reported addresses | No |
| [DWARF](DWARF.md) | Debug sections / separate debug file | Source-level debugging | Code ranges and location descriptions | No |
| [BIN](BIN.md) | .bin | Raw firmware payload | Base address supplied externally | Yes, with correct base |
| [Intel HEX](HEX.md) | .hex | Addressed ASCII firmware records | Record addresses and extended bases | Yes, if supported |
| [Motorola S-Record](SREC.md) | .srec / .s19 / .s28 / .s37 | Addressed ASCII firmware records | Record addresses | Yes, if supported |

HEX and SREC record checksums detect certain accidental errors; they do not authenticate firmware. A raw BIN file has no intrinsic address or checksum metadata. A production update needs a target-specific validation and authentication policy.

## 3. Recommended learning order

1. [Embedded memory layout](MEMORY_LAYOUT.md) — Flash, SRAM, stack, heap and partitions.
2. [GNU linker scripts](LINKER_SCRIPT.md) — How sections are placed into memory.
3. [ELF file analysis](ELF.md) — Linked firmware structure, sections and segments.
4. [Linker MAP file analysis](MAP.md) — Trace memory usage to symbols and objects.
5. [DWARF debug information](DWARF.md) — Connect machine instructions to source code.
6. [Raw binary firmware](BIN.md) — Understand flat images and external base addresses.
7. [Intel HEX file analysis](HEX.md) — Decode addressed records and checksums.
8. [Motorola S-Record](SREC.md) — Understand an alternative addressed firmware format.

## 4. Practical toolchain overview

Given an existing linked ARM firmware ELF:

```sh
arm-none-eabi-readelf -h -l -S firmware.elf
arm-none-eabi-objdump -h firmware.elf
arm-none-eabi-size -A firmware.elf
arm-none-eabi-nm -S --size-sort firmware.elf
arm-none-eabi-objcopy -O binary firmware.elf firmware.bin
arm-none-eabi-objcopy -O ihex firmware.elf firmware.hex
arm-none-eabi-objcopy -O srec firmware.elf firmware.srec
```

Generate a MAP report during linking with `-Wl,-Map=firmware.map,--cref` when using the GCC driver. Enable debug information during compilation (for example, `-g`).

## 5. Example and diagrams

- [Sample Intel HEX file](example.hex)
- [Educational Python HEX validator](validate_hex.py) — run `python validate_hex.py example.hex`; restricted to record types 00, 01 and 04.
- [SVG diagram directory](diagrams/) — vector illustrations referenced by the Markdown tutorials.

Keep the diagrams directory beside the Markdown files when downloading the repository. GitHub and SVG-compatible Markdown previews can display them directly.

## 6. Engineering precautions

Always verify the actual device memory map, flash erase geometry, application base, load ranges and startup behavior before flashing. Example addresses, linker fragments and command output in these tutorials are educational; they are not a substitute for target compilation, hardware testing or vendor documentation.

## Companion guide: USB

[USB — Embedded Software Engineering Guide](usb/README.md) — USB 2.0, USB 3.x, Type-C, Power Delivery, Renesas and STM32.
