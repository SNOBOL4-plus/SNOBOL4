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
* TRIG.inc - Trigonometric functions.
*
* The functions are built in to SPITBOL.
*-INCLUDE "sqrt.inc"
*-INCLUDE "dexp.inc"
*	DEFINE('SIN(A)K')
*	DEFINE('SIN.(A)')
	PI.  =  3.14159265358979		:(SIN_END)
*SIN	SIN  =  LT(A,0)  -SIN(-A)		:S(RETURN)
*	SIN  =  LT(A,2 * PI.)  SIN.(A)		:S(RETURN)
*	K    =  CONVERT(A / (2 * PI.) , 'INTEGER')
*	SIN  =  SIN.(A - K * 2 * PI.)		:(RETURN)
*SIN.	SIN.  =  EQ(27., 27. - 4 * A * A)  A	:S(RETURN)
*	A     =  SIN.(A / 3.)
*	SIN.  =  A * (3 - 4 * A * A)		:(RETURN)
SIN_END
*	DEXP('COS(A) = SQRT(1 - SIN(A) ** 2)')
*	DEXP('TAN(A) = SIN(A) / COS(A)')
