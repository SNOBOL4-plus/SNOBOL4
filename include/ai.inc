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
* AI - Apply Index
*	AI(A,I) where A and I are arrays will regard I as
*	a set of indices to be applied to the array A.
*	The result is a new array of the selected elements.
*	If I is a scalar, the result is A<I>.
*
-INCLUDE "seq.inc"
	DEFINE('AI(A,I)J')			:(AI_END)
AI	IDENT(DATATYPE(I), 'ARRAY')		:F(AI_1)
	AI  =  ARRAY(PROTOTYPE(I))
	SEQ(' AI[J]  =  A[I[J]] ', .J)		:(RETURN)
AI_1	AI  =  A[I]				:(RETURN)
AI_END
