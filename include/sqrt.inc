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
* SQRT.inc - SQRT is a built-in function in SPITBOL,
*	     therefore the entire routine is commented out.
*
*	DEFINE('SQRT(Y)T,ERR,SLOPE')		:(SQRT_END)
*SQRT	LT(Y,0)					:S(FRETURN)
*	EQ(Y,0)					:S(RETURN)
*	SQRT = LT(Y,0.05)  1. / SQRT(1. / Y)	:S(RETURN)
*	SQRT = GT(Y,4096) SQRT(Y / 4096.) * 64.	:S(RETURN)
*	SQRT = GT(Y,16)   SQRT(Y / 16.) * 4.	:S(RETURN)
*	SQRT = (Y + 1.) / 2.
*	T    = SQRT
*SQRT_1	ERR   =  SQRT * SQRT - Y
*	SLOPE =  2. * SQRT
*	SQRT  =  SQRT - (ERR / SLOPE)
*	T     =  LT(SQRT,T)  SQRT		:S(SQRT_1)F(RETURN)
*SQRT_END

