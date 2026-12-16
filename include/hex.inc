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
* HEX.inc - HEX(S) will return the hexadecimal (internal)
*	    representation of the string S.
*
-INCLUDE "blend.inc"
	DEFINE('HEX(S)')
	H  =  '0123456789ABCDEF'
	HEX_2ND  =  DUPL(H,16)
HEX_1	H  LEN(1) . T  =			:F(HEX_END)
	HEX_1ST  =  HEX_1ST  DUPL(T,16)		:(HEX_1)
HEX	HEX  =  BLEND(REPLACE(S, &ALPHABET, HEX_1ST),
+	REPLACE(S, &ALPHABET, HEX_2ND))		:(RETURN)
HEX_END
