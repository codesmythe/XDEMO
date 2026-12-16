;
; xlow.asm - fast VRAM writes and HBIOS calls for xdemo.c
;
; smallc functions get their arguments on the stack, last one nearest the
; return address. fastcall functions get their one argument in HL.
;

	SECTION	code_user

	defc	XOS_BASE   = $A0		; same as in xosera.h
	defc	XDATA_H    = XOS_BASE + $0A	; XM_XDATA high byte
	defc	XDATA_L    = XOS_BASE + $0B	; XM_XDATA low byte
	defc	DATA_H     = XOS_BASE + $14	; XM_DATA high byte
	defc	DATA_L     = XOS_BASE + $15	; XM_DATA low byte

	PUBLIC	_xr_write_words
	PUBLIC	_xm_write_words
	PUBLIC	_hb_cist
	PUBLIC	_hb_cin
	PUBLIC	_hb_ciodev
	PUBLIC	_hb_ciocnt
	PUBLIC	_hb_vdaini

; Fetch (src, count) from the stack: HL = src, BC = count.
; Stack on entry to the caller's function: ret, count, src.
getargs:
	ld	hl,4		; skip our own return address and the caller's
	add	hl,sp
	ld	c,(hl)
	inc	hl
	ld	b,(hl)		; BC = count
	inc	hl
	ld	e,(hl)
	inc	hl
	ld	d,(hl)		; DE = src
	ex	de,hl		; HL = src
	ret

; void xr_write_words(const uint16_t *src, uint16_t count) __smallc
_xr_write_words:
	call	getargs
xrw_loop:
	ld	a,b
	or	c
	ret	z
	inc	hl
	ld	a,(hl)		; high byte first
	out	(XDATA_H),a
	dec	hl
	ld	a,(hl)		; low byte writes the word
	out	(XDATA_L),a
	inc	hl
	inc	hl
	dec	bc
	jr	xrw_loop

; void xm_write_words(const uint16_t *src, uint16_t count) __smallc
_xm_write_words:
	call	getargs
xmw_loop:
	ld	a,b
	or	c
	ret	z
	inc	hl
	ld	a,(hl)
	out	(DATA_H),a
	dec	hl
	ld	a,(hl)
	out	(DATA_L),a
	inc	hl
	inc	hl
	dec	bc
	jr	xmw_loop

; HBIOS is called with RST 08, function in B, unit in C.
; IX and IY are saved because the C library may rely on them.

; uint8_t hb_cist(uint8_t unit) __z88dk_fastcall
; Returns the number of characters waiting.
_hb_cist:
	push	ix
	push	iy
	ld	c,l
	ld	b,$02		; BF_CIOIST
	rst	$08
	pop	iy
	pop	ix
	ld	l,a
	ld	h,0
	ret

; uint8_t hb_cin(uint8_t unit) __z88dk_fastcall
; Waits for and returns one character.
_hb_cin:
	push	ix
	push	iy
	ld	c,l
	ld	b,$00		; BF_CIOIN
	rst	$08
	pop	iy
	pop	ix
	ld	l,e
	ld	h,0
	ret

; uint8_t hb_ciodev(uint8_t unit) __z88dk_fastcall
; Returns the device attribute byte. Top two bits 11 = terminal.
_hb_ciodev:
	push	ix
	push	iy
	ld	c,l
	ld	b,$06		; BF_CIODEVICE
	rst	$08
	pop	iy
	pop	ix
	ld	l,c
	ld	h,0
	ret

; uint8_t hb_ciocnt(void)
; Returns the number of character units.
_hb_ciocnt:
	push	ix
	push	iy
	ld	bc,$F800	; BF_SYSGET, BF_SYSGET_CIOCNT
	rst	$08
	pop	iy
	pop	ix
	ld	l,e
	ld	h,0
	ret

; void hb_vdaini(uint8_t unit) __z88dk_fastcall
; Asks the video driver to set its unit up again (mode 0, no font).
_hb_vdaini:
	push	ix
	push	iy
	ld	c,l
	ld	b,$40		; BF_VDAINI
	ld	e,0
	ld	hl,0
	rst	$08
	pop	iy
	pop	ix
	ret

; Interrupts around a card reset
;
; The card latches the FPGA interrupt pin in U5 (74LS74), which pulls /INT
; low through Q1. That pin goes high while the FPGA reloads, so resetting
; the card sets the latch. Only a bus reset or an interrupt acknowledge
; clears it, and RomWBW has no handler for it, so you get BAD INT.
;
; int_off asks HBIOS which interrupt mode it runs in, then turns
; interrupts off. Call it before the reset.
;
; int_ack_on takes the pending interrupt once in IM 1 with just a RET at
; 0038h, which clears the latch. Then it puts 0038h and the interrupt mode
; back the way RomWBW had them.

	PUBLIC	_int_off
	PUBLIC	_int_ack_on

_int_off:
	push	ix
	push	iy
	ld	bc,$FC00	; BF_SYSINT, BF_SYSINT_INFO
	rst	$08		; D = interrupt mode
	pop	iy
	pop	ix
	di
	ld	a,d
	ld	(intmode),a
	ret

_int_ack_on:
	di
	ld	a,(intmode)
	cp	3		; Z280 mode 3, leave it alone
	jr	z,ack_ei
	ld	a,($0038)
	ld	(save38),a
	ld	a,$C9		; RET, comes back with interrupts still off
	ld	($0038),a
	im	1
	ei
	ld	b,0
ack_wait:
	djnz	ack_wait	; pending /INT gets taken in here
	di
	ld	a,(save38)
	ld	($0038),a
	ld	a,(intmode)
	or	a
	ret	z		; RomWBW built without interrupts, leave them off
	cp	2
	jr	nz,ack_ei	; mode 1, already there
	im	2
ack_ei:
	ei
	ret

	SECTION	bss_user
save38:	defs	1
intmode: defs	1
