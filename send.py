#!/usr/bin/env python3
"""
send.py - send a file to the RCBus machine with XMODEM

On the machine:   XM R XDEMO.COM
Then on the PC:   ./send.py            (or ./send.py OTHER.COM)

Uses the first FTDI serial cable it finds, at 115200 8N1. For anything else
set XDEMO_PORT, like this:  XDEMO_PORT=/dev/ttyUSB0 ./send.py
"""
import glob
import os
import sys
import time

import serial

SOH, EOT, ACK, NAK, CAN, CRC_REQ = 0x01, 0x04, 0x06, 0x15, 0x18, ord("C")

# The Z180 serial port has hardly any input buffer and drops bytes at full
# speed, so send each block in short bursts.
PACE_BYTES = 16
PACE_GAP = 0.004


def find_port():
    if os.environ.get("XDEMO_PORT"):
        return os.environ["XDEMO_PORT"]
    ports = sorted(glob.glob("/dev/serial/by-id/usb-FTDI_*"))
    if not ports:
        sys.exit("No FTDI serial cable found. Set XDEMO_PORT to your serial port.")
    return ports[0]


def wait_reply(ser, seconds=10):
    """Return ACK, NAK or CAN from the receiver, ignoring other bytes."""
    end = time.time() + seconds
    while time.time() < end:
        c = ser.read(1)
        if c and c[0] in (ACK, NAK, CAN):
            return c[0]
    return None


def crc16(data):
    crc = 0
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return crc


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    name = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "XDEMO.COM")
    data = open(name, "rb").read()
    if len(data) % 128:
        data += b"\x1a" * (128 - len(data) % 128)   # CP/M end-of-file padding
    blocks = len(data) // 128

    port = find_port()
    ser = serial.Serial(port, 115200, timeout=1, rtscts=True)
    ser.reset_input_buffer()
    print(f"Sending {name} ({blocks} blocks) on {port}.")
    print("Waiting for XM on the machine to ask for the file...")

    use_crc = None
    deadline = time.time() + 60
    while use_crc is None:
        if time.time() > deadline:
            sys.exit("No request from XM within 60 seconds. Is XM R running?")
        c = ser.read(1)
        if c and c[0] == CRC_REQ:
            use_crc = True
        elif c and c[0] == NAK:
            use_crc = False

    for n in range(blocks):
        chunk = data[n * 128:(n + 1) * 128]
        bn = (n + 1) & 0xFF
        pkt = bytes([SOH, bn, 255 - bn]) + chunk
        if use_crc:
            c = crc16(chunk)
            pkt += bytes([c >> 8, c & 0xFF])
        else:
            pkt += bytes([sum(chunk) & 0xFF])
        for attempt in range(10):
            ser.reset_input_buffer()        # drop stray 'C' polls
            for i in range(0, len(pkt), PACE_BYTES):
                ser.write(pkt[i:i + PACE_BYTES])
                ser.flush()
                time.sleep(PACE_GAP)
            r = wait_reply(ser)
            if r != ACK:
                print(f"\n  block {n + 1}: reply {r!r}, sending again", flush=True)
            if r == ACK:
                break
            if r == CAN:
                sys.exit("\nXM cancelled the transfer.")
        else:
            sys.exit(f"\nBlock {n + 1} failed 10 times. Transfer stopped.")
        print(f"\r  block {n + 1} of {blocks}", end="", flush=True)

    for attempt in range(10):
        ser.write(bytes([EOT]))
        if wait_reply(ser, 3) == ACK:
            break
    print("\nDone.")
    ser.close()


if __name__ == "__main__":
    main()
