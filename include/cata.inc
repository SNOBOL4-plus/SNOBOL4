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
* CATA.inc - CATA(A1,A2) will concatenate the two singly-dimensioned
*	     arrays A1 and A2.
*
-INCLUDE "seq.inc"
	DEFINE('CATA(A1,A2)I,N1')		:(CATA_END)

CATA	N1  =  PROTOTYPE(A1)
	CATA  =  ARRAY(N1 + PROTOTYPE(A2))
	SEQ(' CATA[I]  =  A1[I] ', .I)
	SEQ(' CATA[N1 + I]  =  A2[I]' , .I)
						:(RETURN)
CATA_END
