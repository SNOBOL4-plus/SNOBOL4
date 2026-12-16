* (c) Copyright 1976 Bell Telephone Laboratories, Inc.
* (c) Copyright 1986, 1998 Catspaw, Inc.
* Program material provided courtesy of Dr. James F. Gimpel.
* Permission to distribute these programs was obtained by
* Catspaw, Inc. from James F. Gimpel and AT&T Bell Laboratories.
* Catspaw, Inc. grants permission to make and distribute verbatim
* copies of these programs provided the copyright notice and this
* permission notice are preserved on all copies.
* Catspaw, Inc. further grants permission to incorporate these
* programs and functions into programs you are developing for any
* commercial or non-commercial purpose.
* DECOMP.inc - DECOMP(S) returns the decimal number equivalent
*	       of the argument S regarded as a representation
*	       in the combinatorial number system.
*
-INCLUDE "comb.inc"
	DEFINE('DECOMB(S)T')
	COMB_ALPHA  =  '0123456789ABCDEFGHIJKLMNOP'
						:(DECOMB_END)
DECOMB	S  LEN(1) . T  =			:F(RETURN)
	COMB_ALPHA  @K  T			:F(FRETURN)
	DECOMB = DECOMB + COMB(K,SIZE(S) + 1)	:(DECOMB)
DECOMB_END
