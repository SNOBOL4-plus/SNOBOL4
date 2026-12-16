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
* BASE10 - BASE10(N,B) will convert the string N assumed
*	   to be a numeral expressed in base B arithmetic
*	   to decimal (base 10).
*
*	   Digits beyond 0-9 are from the set A-Z.
*
	DEFINE('BASE10(N,B)T')
	BASEB_ALPHA  =  '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
						:(BASE10_END)
BASE10	N   LEN(1) . T  =			:F(RETURN)
	BASEB_ALPHA    BREAK(*T)  @T		:F(ERROR)
	BASE10  =  (BASE10 * B) + T		:(BASE10)
BASE10_END
