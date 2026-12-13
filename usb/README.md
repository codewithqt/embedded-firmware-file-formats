# USB — Embedded Software Engineering Guide

USB 2.0, USB 3.x, Type-C and PD. Renesas RA6M5, STM32F446RE, STM32G4 and Renesas RZ/G2H references.

![USB system architecture](usb-overview.svg)

## Contents

1. Architecture and USB versions
2. USB 2.0 hardware
3. Packets and reliability
4. Endpoints and transfer types
5. Enumeration and descriptors
6. Classes and application protocols
7. Renesas RA6M5
8. STM32F446RE and Cube
9. FreeRTOS and robust firmware
10. USB 3.x SuperSpeed
11. Type-C connector
12. USB Power Delivery
13. Debugging and automotive

## 1. Architecture and USB versions

![Architecture and USB versions](usb-01.svg)

USB is host-managed: devices expose endpoints, the host discovers and configures them and schedules USB 2.0 transactions. A root hub and external hubs form a tree; addresses 1–127 are assigned by the host and address zero is used in Default state. USB 2.0 LS/FS/HS signal at 1.5/12/480 Mb/s. USB 3.0 (USB 3.2 Gen 1×1) signals at 5 Gb/s; Gen 2×1 at 10 Gb/s and Gen 2×2 at 20 Gb/s. These are signaling rates, not guaranteed payload rates. Type-C is a connector and configuration specification, not a speed.

## 2. USB 2.0 hardware

![USB 2.0 hardware](usb-02.svg)

D+ and D− carry differential signaling; VBUS and GND provide power/reference. FS attaches with a D+ pull-up, LS with D−. HS-capable USB 2.0 devices initially attach as FS and negotiate HS during reset. PHY handles electrical signaling; controller handles protocol. Design for nominal 90 Ω differential impedance, proper reference planes, low-capacitance protection, clock accuracy and device-specific termination. Host VBUS requires protected switching and overcurrent handling.

## 3. Packets and reliability

![Packets and reliability](usb-03.svg)

A packet is a protocol unit, a transaction combines packets, and a transfer comprises transactions. USB 2.0 bulk OUT typically uses OUT token, DATA0/DATA1 and ACK. IN uses host IN token, device DATA and host ACK. PID contains four identifier bits and their complement. Tokens include CRC5; data packets include CRC16. NRZI zero transitions, one does not; insert zero after six consecutive ones. ACK accepts, NAK defers, STALL signals halt or unsupported request. DATA toggles prevent duplicate delivery after lost ACK. Isochronous traffic lacks ordinary reliable retry.

## 4. Endpoints and transfer types

![Endpoints and transfer types](usb-04.svg)

Endpoint 0 is bidirectional control; 0x81 means EP1 IN (device to host); 0x02 means EP2 OUT. Control uses SETUP, optional DATA and STATUS. Bulk is reliable without fixed latency; FS bulk MPS is 8/16/32/64 bytes, HS bulk 512 bytes. Interrupt is host-polled; isochronous reserves periodic service without ordinary retries. FS frames are 1 ms; HS microframes 125 µs. A 150-byte bulk request could use 64+64+22 at FS or one 150-byte packet at HS. Short packet/ZLP semantics depend on requested length and protocol.

## 5. Enumeration and descriptors

![Enumeration and descriptors](usb-05.svg)

After reset the device is Default at address zero; SET_ADDRESS takes effect after status stage; SET_CONFIGURATION selects advertised configuration. Host ordering varies. Device descriptor identifies the device; configuration contains interfaces and endpoint descriptors. Example GET_DESCRIPTOR setup: 80 06 00 01 00 00 12 00 (device descriptor, 18 bytes). Multibyte fields little-endian. For one interface and two endpoints wTotalLength = 9+9+7+7 = 32. Validate request direction, recipient, lengths and indices; reject unsupported requests as specified. Use legitimately assigned VID/PID.

## 6. Classes and application protocols

![Classes and application protocols](usb-06.svg)

CDC ACM offers a virtual serial interface with data endpoints and control requests. HID uses report descriptors and often interrupt IN. MSC Bulk-Only Transport uses CBW, optional data, CSW; do not share writable mounted filesystem ownership unsafely. Audio/video use class controls and often isochronous bandwidth. DFU is a firmware transport, not authentication. Composite devices combine interfaces and need endpoint and FIFO resource checks. Vendor-specific protocols require appropriate host software.

## 7. Renesas RA6M5

![Renesas RA6M5](usb-07.svg)

Select exact part/package: USBFS/USBHS availability varies. USBHS is USB 2.0, not SuperSpeed. Control pipe 0 serves EP0; configurable pipes map endpoints subject to manual restrictions. CFIFO/D0FIFO/D1FIFO support data movement as documented. PIPECFG and PIPEMAXP configure pipes; BRDY/BEMP/NRDY events depend on mode and direction. In e² studio add FSP USB Basic and class middleware; select module, speed and mode, generate clock/pin/IRQ configuration. R_USB_Open initializes; R_USB_Read/Write submit asynchronous operations where supported. Bare-metal event retrieval or RTOS callbacks depend on FSP release. Retain buffer until completion. Host requires VBUS switch and overcurrent policy.

## 8. STM32F446RE and Cube

![STM32F446RE and Cube](usb-08.svg)

OTG_FS uses integrated FS PHY; F446 OTG_HS needs external ULPI PHY for HS signaling (8-bit interface, nominal 60 MHz, DIR/NXT/STP). The Nucleo ST-LINK connector is not the target USB data port. Cube USB Device uses PCD HAL, Host uses HCD. Inspect generated usbd_conf.c, descriptor and CDC interface files. OTG registers include GAHBCFG, GUSBCFG, GINTSTS/GINTMSK, GRXFSIZ and endpoint/channel banks. FIFO sizing in words must satisfy core capacity and manual constraints. CDC_Transmit_FS can return USBD_BUSY; defer retry and retain TX buffer through completion. RX callback must copy/transfer ownership before rearm. Never mix uncontrolled direct registers with HAL ownership.

## 9. FreeRTOS and robust firmware

![FreeRTOS and robust firmware](usb-09.svg)

Use bounded pools and a single endpoint owner. ISR records completion, worker processes it; only use FromISR APIs in ISR context with compliant Cortex-M interrupt priority. Callback context depends on stack configuration. Bulk OUT backpressure can withhold rearm if supported, allowing NAK. CDC stream boundaries are not application message boundaries: use bounded framing, e.g. 02 00 A5 5A is length 2 plus two bytes. On reset/disconnect cancel and quiesce hardware before recycling buffers; generation counters reject stale software events but cannot stop DMA. Measure useful bytes per elapsed time, queue high-water marks and errors.

## 10. USB 3.x SuperSpeed

![USB 3.x SuperSpeed](usb-10.svg)

Separate TX and RX differential lanes supplement USB 2.0 pair; SuperSpeed is dual-simplex. Gen 1 uses 8b/10b (5 Gb/s gives 4 Gb/s before protocol overhead); Gen 2 uses 128b/132b. Physical layer trains link, link layer manages credits/reliability, protocol handles endpoint service. Conceptual link states Rx.Detect → Polling → U0; U1/U2 low power, U3 suspend, Recovery retraining. SS bulk MPS 1024; companion descriptor bMaxBurst encodes maximum packets per burst minus one. Renesas RZ/G2H is a USB 3.0 host MPU example using Linux xHCI, not a native SuperSpeed MCU device. Use actual PHY loss budgets, routing and cable qualification.

## 11. Type-C connector

![Type-C connector](usb-11.svg)

Full-featured receptacle provides VBUS/GND, CC1/CC2, duplicate USB 2.0 contacts, SuperSpeed pairs and SBU. Source advertises Rp, sink presents independent Rd on both CC contacts (nominal 5.1 kΩ in passive Rd design). Do not short CC1 and CC2. Active CC identifies orientation; other contact may provide VCONN for cable electronics. SS orientation mux selects lanes; USB 2.0-only design needs no SS mux. Source/sink power roles differ from DFP/UFP data roles; dual-role and PD swaps depend on policy. Type-C current advertisement may indicate default, 1.5 A or 3 A at 5 V; cable limits still apply.

## 12. USB Power Delivery

![USB Power Delivery](usb-12.svg)

PD uses BMC signaling on active CC independent of USB data. Source_Capabilities advertises PDOs, sink Request carries RDO, source Accept then transitions and sends PS_RDY. Do not assume voltage changed before readiness. PPS uses augmented PDOs; 9 V×2 A=18 W if negotiated and supported. SPR supports up to 100 W and EPR up to 240 W (48 V×5 A) with appropriate capability and cable rules. STM32G4 UCPD provides CC/PD physical signaling with middleware and external protected power path; RA6M5 can use external PD controller. Require sensing, current/voltage protection, reverse-current policy, discharge and safe reset. Never drive VBUS through GPIO or experiment with EPR on unqualified boards.

## 13. Debugging and automotive

![Debugging and automotive](usb-13.svg)

No attach: check power, CC, clock, PHY and routing. Reset loop: inspect signaling/EP0. Descriptor failure: inspect lengths and endpoints. Class failure: host binding and class requests. Data stalls: queue and ownership. Linux lsusb -t, lsusb -v, dmesg, usbmon/Wireshark; Windows USBView and USBPcap; hardware analyzer for wire events. Test packet boundaries, invalid requests, suspend/resume, cable reversal, unplug under load, fault recovery and sustained traffic. USB can support ECU service/logging or updates, but UDS needs an explicit transport mapping and authorization. Automotive EMC and USB-IF compliance are independent qualification activities.

## Practical exercises

1. Inspect `lsusb -v` and `lsusb -t` on Linux; identify speed, addresses, interface classes and endpoint MPS.
2. Decode the setup request above and compare the captured response length.
3. Generate a Renesas FSP CDC project and a Cube CDC project for exact target boards. Wait for configuration, queue RX, respond asynchronously and test disconnect. These are workflows, not compiled board projects.
4. Test CDC framing split across packets, queue exhaustion and resets.
5. On a qualified RZ/G2H board compare USB 2.0 and SuperSpeed cable speeds.
6. On a qualified STM32 PD demo capture Source_Capabilities, Request, Accept, PS_RDY; measure supported low-voltage contract using rated instrumentation.

## References

- [USB-IF specifications](https://www.usb.org/documents)
- [USB 3.2](https://www.usb.org/usb-32-0)
- [Renesas RA6M5](https://www.renesas.com/en/products/ra6m5)
- [FSP USB](https://renesas.github.io/fsp/group___u_s_b.html)
- [Renesas RZ/G2H](https://www.renesas.com/en/products/rz-g2h)
- [STM32 USB overview](https://wiki.st.com/stm32mcu/wiki/USB_overview)
- [ST AN4879](https://www.st.com/content/st_com/en/technical-documents/an4879-introduction-to-usb-hardware-and-pcb-guidelines-using-stm32-mcus-stmicroelectronics.html)
- [STM32 Type-C/PD](https://www.st.com/content/st_com/en/ecosystems/stm32-usb-c.html)

## Validation scope

Conceptual illustrations, not electrical schematics or normative timing traces. No target compilation, hardware tests or compliance certification performed. Exact specification revisions, part numbers, board schematics and middleware releases must be checked before deployment.
