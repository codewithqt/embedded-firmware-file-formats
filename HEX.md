# Intel HEX File Analysis

**Embedded firmware engineering • Beginner to advanced**

Examples use byte-addressed ARM Cortex-M firmware and GNU tools. Addresses are illustrative, not a board-specific flash partition.

## Contents

1. From source to firmware
2. Record anatomy
3. Checksum calculation
4. All six record types
5. 32-bit linear addressing
6. Segment addressing
7. Sparse memory and gaps
8. Complete worked example
9. Bootloader validation pipeline
10. Automotive diagnostic flashing
11. HEX versus BIN versus ELF
12. Hands-on inspection

## 1. From source to firmware

![From source to firmware](diagrams/HEX1.svg)

The compiler translates C into object files; the linker resolves symbols and assigns addresses. `objcopy -O ihex firmware.elf firmware.hex` exports loadable contents as ASCII records. HEX is not a CPU executable container: the programmer decodes it into bytes before programming flash. Two ASCII characters represent one byte: `A5` is stored as characters 0x41 and 0x35, but flash receives 0xA5.

## 2. Record anatomy

![Record anatomy](diagrams/HEX2.svg)

A complete valid record is `:0440000001020304B2`.

| Field | Value | Meaning |
|---|---|---|
| Start | `:` | Record delimiter |
| Count | `04` | Four payload bytes |
| Address | `4000` | 16-bit offset |
| Type | `00` | Data |
| Payload | `01020304` | Four bytes |
| Checksum | `B2` | Two’s complement |

A record has 11 + 2N characters excluding line endings, where N is the payload size (0–255). Address fields are written most-significant byte first; this does not change the order of payload bytes.

## 3. Checksum calculation

![Checksum calculation](diagrams/HEX3.svg)

Add decoded bytes, not ASCII codes: 0x04 + 0x40 + 0 + 0 + 1 + 2 + 3 + 4 = 0x4E. The checksum is `(-sum) & 0xFF = 0xB2`. Including the checksum yields 0x100, whose low byte is zero. A checksum detects many accidental errors but is not authentication and does not detect every corruption.

## 4. All six record types

![All six record types](diagrams/HEX4.svg)

| Type | Meaning | Payload length |
|---|---|---:|
| 00 | Data | 0–255 |
| 01 | End of file | 0 |
| 02 | Extended segment address | 2 |
| 03 | Start segment address (CS:IP) | 4 |
| 04 | Extended linear address | 2 |
| 05 | Start linear address | 4 |

Types 02 and 04 update address context. Types 03 and 05 describe execution start metadata, not a flash write address. Non-data records have zero address fields in the standard forms. EOF is `:00000001FF`.

## 5. 32-bit linear addressing

![32-bit linear addressing](diagrams/HEX5.svg)

` :020000040800F2` (without the leading space) sets the base to 0x08000000. The next record `:0440000001020304B2` writes addresses 0x08004000 through 0x08004003. Base persists across subsequent records until changed. Formula: `(upper16 << 16) + offset`. Check address arithmetic in a wider integer before narrowing; a restricted MCU parser can reject overflow and records crossing a 64 KiB window.

## 6. Segment addressing

![Segment addressing](diagrams/HEX6.svg)

Type 02 uses a 16-bit segment value shifted by four. Example `:020000021234B6` establishes 0x12340. Offset 0x0010 gives 0x12350. This legacy addressing mode is distinct from type 04; do not combine the two bases. For a modern Cortex-M bootloader, explicitly reject legacy types if not supported.

## 7. Sparse memory and gaps

![Sparse memory and gaps](diagrams/HEX7.svg)

HEX can describe disjoint address ranges without including filler bytes. A gap means no bytes are supplied, not that the bytes must be zero or erased. Flash erase granularity may exceed the data range. A bootloader must plan erases at sector boundaries and protect unrelated contents. BIN generally represents a contiguous span and needs an external base address.

## 8. Complete worked example

![Complete worked example](diagrams/HEX8.svg)

```text
:020000040800F2
:0440000001020304B2
:04401000AABBCCDD9E
:00000001FF
```
The first record sets base; the second writes four bytes at 0x08004000; the third writes four at 0x08004010; EOF ends the stream. The twelve intervening bytes are unspecified. This is a format demonstration, not executable firmware.

## 9. Bootloader validation pipeline

![Bootloader validation pipeline](diagrams/HEX9.svg)

Validate the entire image before destructive operations when feasible, or stage it in an inactive bank. Check syntax, record length, checksum, supported types, address bounds, overlaps, EOF and image policy. Reject records after EOF. Verify flash program alignment, erase boundaries and readback. Do not trust a line checksum as a signature. Authenticate firmware using an appropriate signed manifest and enforce rollback policy where needed.

## 10. Automotive diagnostic flashing

![Automotive diagnostic flashing](diagrams/HEX10.svg)

A diagnostic tester commonly parses HEX on the host, then transfers binary chunks using the ECU’s supported UDS download sequence: RequestDownload (0x34), TransferData (0x36), RequestTransferExit (0x37). Erase and verification routines are implementation-specific. The ECU need not understand ASCII HEX. Transport integrity, security access/authentication and image authenticity are distinct concerns.

## 11. HEX versus BIN versus ELF

![HEX versus BIN versus ELF](diagrams/HEX11.svg)

| Property | HEX | BIN | ELF |
|---|---|---|---|
| Address metadata | Yes | External | Yes |
| Sparse representation | Yes | Normally no | Yes |
| Symbols/debug | No standard fields | No | Optional |
| Per-record checksum | Yes | No | No generic equivalent |

Use ELF for development/debugging, HEX for address-aware delivery, and BIN for a defined binary download protocol. Preserve the original ELF for field crash analysis.

## 12. Hands-on inspection

![Hands-on inspection](diagrams/HEX12.svg)

```sh
arm-none-eabi-objcopy -O ihex firmware.elf firmware.hex
arm-none-eabi-objcopy -O binary firmware.elf firmware.bin
arm-none-eabi-objdump -h firmware.elf
```
Compare the ELF load addresses with decoded HEX ranges. Change one payload digit and confirm checksum rejection. Remove EOF and confirm rejection. Try an out-of-range address with a valid checksum: format validity must not bypass memory policy. See `validate_hex.py` for a runnable restricted linear-address parser.

## References

- [Arm/Keil Intel HEX format](https://www.keil.com/support/docs/1584/default.htm)
- [GNU objcopy](https://sourceware.org/binutils/docs/binutils/objcopy.html)