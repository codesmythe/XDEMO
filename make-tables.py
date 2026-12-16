#!/usr/bin/env python3
# Makes tables.h for xdemo.c: a sine table and the Xosera audio periods
# for musical notes. You only need this if you want to change the tables.
import math, os
here = os.path.dirname(os.path.abspath(__file__))
out = ["/* tables.h - lookup tables for xdemo.c. Made by make-tables.py; do not edit. */",
       "#ifndef TABLES_H\n#define TABLES_H\n"]
s = [max(-127, min(127, round(127*math.sin(2*math.pi*i/256)))) for i in range(256)]
out.append("/* One full sine cycle, 256 steps, range -127 to 127. */")
out.append("static const signed char sintab[256] = {")
for i in range(0, 256, 16):
    out.append("    " + ", ".join("%4d" % v for v in s[i:i+16]) + ",")
out.append("};\n")
lo, hi = 36, 81
out.append("/* Xosera AUDn_PERIOD for a 64-sample waveform, 640x480 clock 25125000 Hz.")
out.append("   Index 0 is MIDI note %d (C2). Last is MIDI note %d (A5). */" % (lo, hi))
out.append("#define NOTE_LO %d" % lo)
out.append("#define NOTE_HI %d" % hi)
p = [round(25125000/(440*2**((n-69)/12)*64)) for n in range(lo, hi+1)]
out.append("static const unsigned int note_period[%d] = {" % len(p))
for i in range(0, len(p), 12):
    out.append("    " + ", ".join("%5d" % v for v in p[i:i+12]) + ",")
out.append("};\n")
out.append("#endif")
open(os.path.join(here, "tables.h"), "w").write("\n".join(out) + "\n")
