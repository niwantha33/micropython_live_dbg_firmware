# ESP32-C3 shared serial preview — TEST ONLY

For ESP32_GENERIC_C3 with 4 MB flash only. Native USB Serial/JTAG carries REPL, file transfer and debugging; a separate UART bridge may be used for flashing. Never substitute ESP32-S3 firmware. Back up the device and close serial tools first. Verify SHA256SUMS.txt, the bundle's internal SHA256SUMS, VERSION.txt and generated flasher_args.json before manual installation. The merged image starts at offset zero. Do not erase flash or automatically flash through Studio. Follow the exact board instructions and qualification procedure in the pinned source documentation:

https://github.com/niwantha33/micropython_live_debugger/blob/412b1099add6ea06bdfbf396974379d33069520a/README.md#esp32-c3--physical-shared-serial-qualification-fw-c3-04

Prior owner observations include REPL/package installation, debugger communication and RTA enable/disable. Those observations are not linked to the exact hash of this distributed binary. Full HIL, stepping and reconnect qualification remain outstanding. No production approval.
