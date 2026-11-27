# English rewrite of the course repository file src/07-hardware/개정/b09_pty.py (instructor revision, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
import os

import serial

master_fd, slave_fd = os.openpty()        # a pair of virtual serial ports: what is written at one end is read at the other
name = os.ttyname(slave_fd)
print("Virtual port name created:", name.startswith(("/dev/tty", "/dev/pts")))   # Mac /dev/ttys003, Linux and WSL /dev/pts/3

port = serial.Serial(name, baudrate=115_200, timeout=0.05)   # on real hardware a name like '/dev/ttyACM0' or 'COM3'
port.write(bytes([0xFF, 0xFF, 0x01, 0x02, 0x01, 0xFB]))
print("What the other end received:", os.read(master_fd, 100).hex(" "))

os.write(master_fd, bytes([0xFF, 0xFF, 0x01, 0x02, 0x00, 0xFC]))   # the other end writes a reply
print("What the port read:", port.read(6).hex(" "))
print("If nothing comes:", port.read(6), "<- empty bytes after the timeout")
