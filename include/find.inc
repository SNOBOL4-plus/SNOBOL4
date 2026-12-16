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
* FIND.inc - FIND(A,PRED) will search array A for an extreme
*	     element.  The type of extreme element will be
*	     determined by the predicate PRED.
*
*	     Examples:  FIND(A,'GE')
*			FIND(A,'~LGT')
*
	DEFINE('FIND(A,PRED)EX,I,MAX,TEST')	:(FIND_END)
FIND
	EX  =  CONVERT(PRED '(MAX,TEST)' , 'EXPRESSION')
	FIND  =  1
	MAX  =  A[FIND]
	I  =  1
FIND_1	I  =  I + 1
	TEST  =  A[I]				:F(RETURN)
	EVAL(EX)				:S(FIND_1)
	MAX  =  TEST
	FIND  =  I				:(FIND_1)
FIND_END
