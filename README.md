# XDEMO, a demo for the XOSERA_RCBUS card

This is a CP/M program that shows off what the [Xosera](https://github.com/XarkLabs/Xosera) FPGA video card can do on an RCBus machine. It's for Rob Gowin's [XOSERA_RCBUS](https://github.com/codesmythe/XOSERA_RCBUS) card running under [RomWBW](https://github.com/wwarthen/RomWBW).

[![XDEMO's menu running on my RCBus machine](images/xdemo_menu.jpg)](https://youtu.be/GYdGZvS4LFY)

Here's a [video of it running](https://youtu.be/GYdGZvS4LFY) on my machine.

I built one of these cards for my Z180 system and wanted to see more out of it than a text console. There are nine parts, and each one shows a different piece of the card:

1. Text modes and the four built-in fonts
2. 256 colors at once, color cycling, and a full color picture off the disk
3. Lines, circles, a turning wireframe Shuttle and cube, and 640x480 bitmaps
4. Tiles, smooth scrolling and scaling
5. Two playfields with blending
6. The copper (raster bars, a wavy screen, and a racing road you can drive on)
7. The blitter, with 12 bouncing balls
8. The pointer sprite
9. Four channel sound

## What you need

- An XOSERA_RCBUS card set to I/O address A0 (that's the default)
- A Z80 or Z180 RCBus machine running RomWBW with Xosera turned on. If you build your own ROM, that's `XOSENABLE` set to TRUE in your config.
- A VGA monitor
- An amp or powered speakers on the audio jack if you want to hear part 9

My setup is an SC722 Z180 at 18.432 MHz with RomWBW v3.7.0-dev.24, and Xosera v0.40 (git 088eca8) on the card. That's the only machine I've run it on, but Rob Gowin has run it on a Z80 system too. It won't work on a Z280.

I don't have the audio jack on my card yet, so I haven't heard part 9 myself. Rob Gowin recorded [a video of part 9 with the sound](https://www.youtube.com/watch?v=hdQeX4EMuvk).

### If you also have a KEMOJO card

If you have Rob's [KEMOJO](https://github.com/codesmythe/KEMOJO) keyboard card in the same machine, there are a couple of jumpers you need to check before you run the demo. JP4 on the KEMOJO and J10 on the Xosera card can't both be on. The easy fix is to take JP4 off.

- **JP4 on the KEMOJO** (marked IEx BYPASS) connects bus pins 38 and 39 together. Those are IEI (interrupt enable in) and IEO (interrupt enable out), the two signals cards use to take turns with interrupts. The KEMOJO doesn't use them itself, JP4 just passes the signal along for other cards.
- **J10 on the Xosera card** is two jumpers that connect the card to those same two pins, one for IEI and one for IEO.

Either one is fine by itself. With both on, the Xosera card's IEO signal goes through JP4 and comes right back in on its own IEI. The demo has to reset the Xosera card when it starts, and that sets off an interrupt on the card. With the two pins tied together the interrupt can't be cleared, so you get an endless stream of `BAD INT` and have to press the reset button.

| Xosera J10 | KEMOJO JP4 | What I got |
|---|---|---|
| on | on | BAD INT |
| on | off | works |
| off | on | works |

The demo doesn't need either jumper on, so you could take J10 off the Xosera card instead. I leave JP4 off because nothing in my machine uses it. Just don't mix up the two J10s. The KEMOJO has a J10 too, but that one picks its interrupt line and you can leave it alone.

This is on an SC709 backplane with all of its jumpers on, so pins 38 and 39 go straight across to every slot. If you don't have a KEMOJO you shouldn't have to change anything, unless some other card ties those two pins together.

## Running it

`XDEMO.COM` is already built, so you don't need a compiler just to try it. Copy it to your machine and type `XDEMO`.

| Key | What it does |
|---|---|
| Space or Return | Next |
| 0 to 9 | Jump to a part (0 is the title) |
| Arrow keys | Scroll the map in part 4, drive the car at the end of part 6, move the pointer in part 8 |
| Esc | Quit |

The keys work from the serial terminal or from a keyboard on the machine, no matter which one is your console.

`XDEMO A` runs it in attract mode, where it steps along on its own about every 12 seconds and wraps round at the end. That's the one to use if you want to leave it running on a table at a club meeting. The keys all still work, and it goes back to stepping along once you leave it alone again.

Two steps read a picture off the disk: the last step of part 2 reads `PARROT.RAW`, and the 1 bpp screen in part 3 reads `SHUTTLE.RAW`. Leave either one off and that step still works, part 2 just says so and part 3 draws a colored pattern instead. It looks on the drive you are logged into first, then on any other drive in use, so if you keep the picture next to `XDEMO.COM` on C: and run `C:XDEMO`, it finds it. To point it at one drive and no other, name it: `XDEMO C:`. You can give the drive and the letters together, like `XDEMO C: A`.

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
- `parrot_320x240_RG8B4.raw` is the picture for the last step of part 2. Copy it onto your CP/M disk as `PARROT.RAW`, next to `XDEMO.COM` or on the drive you are logged into. Leave it off and that step just says so and moves on.
- `space_shuttle_640x480_1bpp.raw` is the picture for the 1 bpp screen in part 3. Copy it on as `SHUTTLE.RAW`. Leave it off and that screen draws a colored pattern instead. `make-shuttle.py` is what made it, if you want to put your own picture there.

## About that interrupt

The demo resets the card when it starts, because RomWBW uses the memory where three of the four fonts live and a reset brings them back. It does it again on the way out and then has RomWBW set its text screen back up.

Resetting the card also sets the interrupt latch on it (U5), and that pulls /INT low. RomWBW doesn't know what to do with that and stops with `BAD INT`. So the demo turns interrupts off during the reset, then lets the Z80 acknowledge that one interrupt to clear the latch before going back to normal.

The card only sees the acknowledge if IEI (bus pin 38) is high. While its interrupt is waiting, the card holds IEO (pin 39) low. That's normal, it tells the other cards to wait their turn. But if something connects 38 and 39 together, like JP4 on the KEMOJO, the card pulls its own IEI low and can never clear the interrupt. That's why JP4 and J10 can't both be on.

## How the picture works

The last step of part 2 puts 4096 colors on screen at once, which the card can't do from one playfield. Playfield A runs at 8 bits a pixel and its palette is set up so the top nibble of each byte is red and the bottom nibble is green. Playfield B runs at 4 bits a pixel and holds blue. Setting the alpha in the A palette to 1000 tells the card to take all of A and add B on top, so what you see is red, green and blue at 4 bits each.

The file stores both playfields together, line by line: 160 words of red and green, then 80 words of blue. So both playfields have a line length of 240 words, A starts at 0 and B starts 160 words in. That's 115,200 bytes, way past what fits in a 60K program, so it is read a record at a time straight into video memory and you watch it paint in.

## How the road works

The road at the end of part 6 is one still picture of a straight road, three screens wide, and it only gets drawn once. The copper picks where each line of it starts. Slide the far lines over more than the near ones and the road bends. The stripes that rush at you are just two sets of colors, and the copper picks which set each line uses.

The car is on playfield B, which is also doing the caption text. The copper switches it from text to a bitmap for the lines the car is on, then back again.

Left and right steer, up and down change the speed. If you leave the keys alone for about 5 seconds it drives itself.

## A note on how this was written

Most of the code here was written with AI assistance (Claude). I directed the work and tested all of it on real hardware, but if you plan to reuse any of it, that's worth knowing.

## Thanks

- Xark for [Xosera](https://github.com/XarkLabs/Xosera). The register names and copper macros in `xosera.h` come from there, and `parrot_320x240_RG8B4.raw` and the shuttle both come from the Xosera test data, under the same MIT license.
- Daniel Cliche for the racing demo in [XoseraLab](https://github.com/danodus/XoseraLab), which is where the idea for the road came from. This one is written from scratch for the Z80 and the current copper.
- Rob Gowin for the [XOSERA_RCBUS](https://github.com/codesmythe/XOSERA_RCBUS) card
- Wayne Warthen for [RomWBW](https://github.com/wwarthen/RomWBW)
- NASA for the Shuttle orbiter in part 3. It comes from their public domain [NASA-3D-Resources](https://github.com/nasa/NASA-3D-Resources) collection, cut down from 2,476 triangles to 96 points and 66 edges so a Z180 can turn it in real time.

## License

MIT, same as Xosera. See `LICENSE`.
