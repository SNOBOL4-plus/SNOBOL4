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
*  BASEB(N,B) will convert the integer N to its base B representation.
*
*  B may be any positive integer <=36.
*
	DEFINE('BASEB(N,B)R,C')
	BASEB_ALPHA  =  '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
						:(BASEB_END)
BASEB	EQ(N,0)					:S(RETURN)
	R  =  REMDR(N,B)
	BASEB_ALPHA  TAB(*R)   LEN(1) . C	:F(ERROR)
	BASEB  =  C BASEB
	N  =  N / B				:(BASEB)
BASEB_END
