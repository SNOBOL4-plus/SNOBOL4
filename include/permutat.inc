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
* PERMUTATE.inc - PERMUTATION(S,I) will return the Ith permutation of
*		  the string S.
*
	DEFINE('PERMUTATION(S,I)RADIX,T,S1,N')
						:(PERMUTATION_END)
PERMUTATION
	PERMUTATION  =  EQ(I,0)  PERMUTATION S	:S(RETURN)
	S   LEN(1) . T  =			:F(FRETURN)
	RADIX  =  RADIX + 1
	N  =  REMDR(I,RADIX)
	PERMUTATION    RTAB(N) . S1  =  S1  T
	I  =  I / RADIX				:(PERMUTATION)
PERMUTATION_END
