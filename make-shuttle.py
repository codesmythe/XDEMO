#!/usr/bin/env python3
"""
Make a Xosera 1-bpp bitmap screen from a picture.

    ./make-shuttle.py shuttle.png [threshold] [side margin] [caption rows]

It writes SHUTTLE.RAW, the data for the card, and preview.png, which shows
what the card will put on the screen.

The picture is put inside a safe area, because a monitor does not show the
first and last columns, and XDEMO puts a caption over the top row and the
last two rows of the screen. The side margin is how many columns to keep
free at each side, 24 by default. The caption rows are how many of the 30
text rows to keep free, written as top and bottom together, 1 and 2 by
default. Give a side margin of 0 to fill the screen edge to edge.

In 1-bpp bitmap mode each word holds 8 pixels and two colors:

    bits 15-12   background color, 0 (black) here
    bits 11-8    foreground color, 1 to 15
    bits 7-0     one bit per pixel, 1 = foreground

SHUTTLE.RAW holds the high byte of each word first, which is the order the
card wants, so a loader can send the bytes straight through.

The picture is anti-aliased, so a thin line is a row of dim pixels. Each
pixel is first made full brightness, then the lit pixels in one group of 8
vote for the color of that group. The threshold is the brightness at which
a pixel counts as lit, 30 of 255 by default. Making the picture smaller
makes its thin lines dimmer, so a lower threshold keeps more of them.
"""
import sys
from PIL import Image

# The 16 colors XDEMO puts in color map A, from cga[] in xdemo.c.
# This is CGA order, not EGA order: color 1 is red, not blue.
CGA = [0x000, 0xA00, 0x0A0, 0xA50, 0x00A, 0xA0A, 0x0AA, 0xAAA,
       0x555, 0xF55, 0x5F5, 0xFF5, 0x55F, 0xF5F, 0x5FF, 0xFFF]
RGB = [((c >> 8 & 15) * 17, (c >> 4 & 15) * 17, (c & 15) * 17) for c in CGA]


def nearest(r, g, b):
    """The closest of colors 1 to 15. Green counts most, blue least,
    because the eye sees them that way."""
    best, index = 1 << 30, 15
    for i in range(1, 16):
        pr, pg, pb = RGB[i]
        d = (r - pr) ** 2 * 3 + (g - pg) ** 2 * 6 + (b - pb) ** 2
        if d < best:
            best, index = d, i
    return index


def rle_size(data):
    """How large the data would be with a simple run-length squeeze."""
    total, i, n = 0, 0, len(data)
    while i < n:
        j = i
        while j + 2 < n and data[j:j + 2] == data[i:i + 2] and j - i < 508:
            j += 2
        if (j - i) // 2 >= 2:
            total += 3
            i = j
        else:
            k = i
            while (k < n and not (k + 4 <= n and data[k:k + 2] == data[k + 2:k + 4])
                   and k - i < 254):
                k += 2
            total += 1 + (k - i)
            i = k
    return total


def ink_box(im, threshold):
    """The smallest rectangle that holds everything bright enough to show."""
    pixel = im.load()
    x0, y0, x1, y1 = im.width, im.height, -1, -1
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = pixel[x, y]
            if max(r, g, b) >= threshold:
                if x < x0: x0 = x
                if x > x1: x1 = x
                if y < y0: y0 = y
                if y > y1: y1 = y
    if x1 < 0:
        return (0, 0, im.width, im.height)
    return (x0, y0, x1 + 1, y1 + 1)


def fit(src, threshold, side, top_rows, bottom_rows):
    """Cut the picture down to what is in it, then make it as large as will
    go inside the safe area, in the middle of the screen."""
    box = ink_box(src, threshold)
    art = src.crop(box)
    wide = 640 - side * 2
    high = 480 - (top_rows + bottom_rows) * 16
    scale = min(wide / art.width, high / art.height)
    if scale > 1:
        scale = 1
    w = max(1, int(art.width * scale))
    h = max(1, int(art.height * scale))
    art = art.resize((w, h), Image.LANCZOS)
    out = Image.new('RGB', (640, 480), (0, 0, 0))
    out.paste(art, (side + (wide - w) // 2,
                    top_rows * 16 + (high - h) // 2))
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__.strip())
        return 1
    threshold = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    side = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    top_rows = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    bottom_rows = int(sys.argv[5]) if len(sys.argv) > 5 else 2

    src = fit(Image.open(sys.argv[1]).convert('RGB'),
              threshold, side, top_rows, bottom_rows)
    pixel = src.load()
    preview = Image.new('RGB', (640, 480))
    shown = preview.load()
    out = bytearray()

    for y in range(480):
        for w in range(80):
            bits = 0
            sr = sg = sb = lit = 0
            for i in range(8):
                r, g, b = pixel[w * 8 + i, y]
                top = max(r, g, b)
                if top >= threshold:
                    bits |= 0x80 >> i
                    sr += r * 255 // top
                    sg += g * 255 // top
                    sb += b * 255 // top
                    lit += 1
            fore = nearest(sr // lit, sg // lit, sb // lit) if lit else 0
            out += bytes((fore, bits))
            for i in range(8):
                shown[w * 8 + i, y] = RGB[fore] if (bits >> (7 - i)) & 1 else (0, 0, 0)

    with open('SHUTTLE.RAW', 'wb') as f:
        f.write(out)
    preview.save('preview.png')
    print('SHUTTLE.RAW %d bytes, %d with a simple run-length squeeze'
          % (len(out), rle_size(out)))
    print('preview.png written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
