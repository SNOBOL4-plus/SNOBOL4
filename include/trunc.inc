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
* TRUNC.inc - TRUNC(A,L,H) will return the truncation of the
*	      singly-dimensioned array A.  That is, a new array
*	      will be created and returned consisting of the
*	      elements A<L>, A<L+1>, ..., A<H>.
*
-INCLUDE "seq.inc"
	DEFINE('TRUNC(A,L,H)')			:(TRUNC_END)
TRUNC	TRUNC  =  ARRAY(H - L + 1)
	L  =  L - 1
	SEQ('  TRUNC[I]  =  A[L + I] ',.I)
						:(RETURN)
TRUNC_END
