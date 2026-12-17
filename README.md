# XDEMO, a demo for the XOSERA_RCBUS card

This is a CP/M program that shows off what the [Xosera](https://github.com/XarkLabs/Xosera) FPGA video card can do on an RCBus machine. It's for Rob Gowin's [XOSERA_RCBUS](https://github.com/codesmythe/XOSERA_RCBUS) card running under [RomWBW](https://github.com/wwarthen/RomWBW).

I built one of these cards for my Z180 system and wanted to see more out of it than a text console. There are nine parts, and each one shows a different piece of the card:

1. Text modes and the four built-in fonts
2. 256 colors at once, plus color cycling
3. Lines, circles and 640x480 bitmaps
4. Tiles, smooth scrolling and scaling
5. Two playfields with blending
6. The copper (raster bars, of course)
7. The blitter, with 12 bouncing balls
8. The pointer sprite
9. Four channel sound

## What you need

- An XOSERA_RCBUS card set to I/O address A0 (that's the default)
- A Z80 or Z180 RCBus machine running RomWBW with Xosera turned on. If you build your own ROM, that's `XOSENABLE` set to TRUE in your config.
- A VGA monitor
- An amp or powered speakers on the audio jack if you want to hear part 9

My setup is an SC722 Z180 at 18.432 MHz with RomWBW v3.7.0-dev.24, and Xosera v0.40 (git 088eca8) on the card. That's the only machine I've run it on. A Z80 should work but I don't have one to try. It won't work on a Z280.

I don't have the audio jack on my card yet, so I haven't heard part 9. If you have, let me know how it sounds.

### If you also have a KEMOJO card

Take JP4 off the KEMOJO. With JP4 on, and the J10 jumpers (IEI/IEO) on the Xosera card, I got an endless stream of `BAD INT` as soon as the demo reset the card, and only the reset button would stop it. Taking off either one fixes it. There's more on why at the bottom.

## Running it

`XDEMO.COM` is already built, so you don't need a compiler just to try it. Copy it to your machine and type `XDEMO`.

| Key | What it does |
|---|---|
| Space or Return | Next |
| 0 to 9 | Jump to a part (0 is the title) |
| Arrow keys | Scroll the map in part 4, move the pointer in part 8 |
| Esc | Quit |

The keys work from the serial terminal or from a keyboard on the machine, no matter which one is your console.

If you only want it to listen to the serial terminal, type `XDEMO S`. That helps if your keyboard card is missing or not working, since RomWBW can see that as a key that's always held down. The demo checks for that on its own when it starts, but this way it doesn't look at the keyboard at all.

## Getting it onto your machine

Any terminal program that does XMODEM will work. On the CP/M side, go to a drive you can write to and run XM from wherever it lives. On mine that's:

```
A:
B:XM R XDEMO.COM
```

A: is the RAM disk on my machine, so copy the file somewhere else if you want to keep it.

My Z180 serial port drops characters when a whole block comes in at full speed, so I also included `send.py`, which slows things down a little. It needs Python 3 and pyserial. Start XM first and then run this on the PC:

```
./send.py
```

It looks for an FTDI cable on Linux. For anything else, tell it which port to use:

```
XDEMO_PORT=/dev/ttyUSB0 ./send.py
```

## Building it

You need [z88dk](https://github.com/z88dk/z88dk) with `zcc` in your path. I used version 2.4 on Linux. Then:

```
./build.sh
```

That gives you a new `XDEMO.COM`. You'll see two "Value is out of range" warnings from the copper code, and they're fine to ignore.

If you don't want to use the script, this is all it really does:

```
zcc +cpm -O2 -create-app xdemo.c xlow.asm -o XDEMO.COM
```

If your card isn't at A0, change `XOS_BASE` in both `xosera.h` and `xlow.asm` before you build.

## The files

- `xdemo.c` is the demo itself
- `xosera.h` has the Xosera registers and copper macros. It should be handy if you want to write something of your own.
- `xlow.asm` has the fast video RAM writes, the RomWBW calls and the interrupt fix
- `tables.h` has the sine table and note pitches, made by `make-tables.py`

## About that interrupt

The demo resets the card when it starts, because RomWBW uses the memory where three of the four fonts live and a reset brings them back. It does it again on the way out and then has RomWBW set its text screen back up.

Resetting the card also sets the interrupt latch on it (U5), and that pulls /INT low. RomWBW doesn't know what to do with that and stops with `BAD INT`. So the demo turns interrupts off during the reset, then lets the Z80 acknowledge that one interrupt to clear the latch before going back to normal.

The card only sees the acknowledge if IEI (bus pin 38) is high, and that's where I got stuck for a while. While its interrupt is waiting, the Xosera card holds IEO (pin 39) low. That's normal, it tells the other cards to wait their turn. But JP4 on the KEMOJO connects pins 38 and 39 together, and my SC709 backplane passes both pins straight across all the slots. So the card's own IEO came right back in on its IEI, and it blocked itself from ever clearing the interrupt.

This is what I got on my machine:

| Xosera J10 | KEMOJO JP4 | Result |
|---|---|---|
| on | on | BAD INT |
| on | off | fine |
| off | on | fine |

So it isn't a problem with either card. JP4 is there to pass the signal along on a backplane that chains IEO from one slot to IEI on the next. If your backplane just connects the pins straight across like mine, leave it off. Any other card that ties 38 and 39 together would do the same thing.

## Thanks

- Xark for [Xosera](https://github.com/XarkLabs/Xosera). The register names and copper macros in `xosera.h` come from there.
- Rob Gowin for the [XOSERA_RCBUS](https://github.com/codesmythe/XOSERA_RCBUS) card
- Wayne Warthen for [RomWBW](https://github.com/wwarthen/RomWBW)

## License

MIT, same as Xosera. See `LICENSE`.
