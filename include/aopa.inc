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
* AOPA - Apply operator to array.
*	AOPA(A1,OP,A2) will apply the infix operator OP to
*	corresponding pairs of A1 and A2, returning an array
*	unless both are scalars.
*
-INCLUDE "seq.inc"
	DEFINE('AOPA(A1,OP,A2)S1,I,S2,S')	:(AOPA_END)
AOPA	IDENT(DATATYPE(A1), 'ARRAY')		:S(AOPA_1)
	IDENT(DATATYPE(A2), 'ARRAY')		:S(AOPA_2)
	AOPA  =  EVAL('A1 '  OP  ' A2')		:(RETURN)
AOPA_1	S1  =  '[I]'
	S2  =  IDENT(DATATYPE(A2), 'ARRAY')  '[I]'
	AOPA  =  ARRAY(PROTOTYPE(A1))		:(AOPA_COMMON)
AOPA_2	S2  =  '[I]'
	AOPA  =  ARRAY(PROTOTYPE(A2))
AOPA_COMMON
	S  =  '  AOPA[I]  =  A1'  S1  ' '  OP  ' A2'  S2
	SEQ(S,.I)				:(RETURN)
AOPA_END
