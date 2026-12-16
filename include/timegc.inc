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
* TIMEGC.inc - TIMEGC(N) will scatter strings, array elements and
*	       programmer-defined data about in memory, then time
*	       a "typical" garbage collection.  N determines the
*	       amount and type of litter.
*
-INCLUDE "resoluti.inc"
-INCLUDE "system.inc"

	DEFINE('TIMEGC(N)I,S,A,L,T,K,FREED')
	DATA('LINK(VALUE,NEXT)')		:(TIMEGC_END)
TIMEGC	I =  ;  S =  ;  A =  ;  L =
	COLLECT()
	N  =  IDENT(N)  25
	A  =  ARRAY(N)
TIMEGC_1	I  =  I + 1
	$I  =  DUPL(' ',78)  I
	A[I]  =  DUPL('*',I)
	L  =  LINK(NULL,L)
	GE(I,N)					:F(TIMEGC_1)
	STREM  =  COLLECT()
TIMEGC_2
	$I  =   ;   A[I]  =  ;  L  =  NEXT(L)
	I  =  I - 2  GT(I,2)			:S(TIMEGC_2)
	T  =  TIME()
	FREED  =  FREED + (COLLECT() - STREM)
	TIMEGC  =  TIMEGC + (TIME() - T)
	K  =  K + 1
	LT(TIMEGC,50 * RESOLUTION())		:S(TIMEGC)
	OUTPUT  =
	OUTPUT = 'IN ' SYSTEM() ' ' K ' GARBAGE COLLECTS'
+	' REQUIRED A TOTAL OF ' TIMEGC ' MILLISECONDS TO FREE '
+	FREED ' STORAGE UNITS.'
	TIMEGC  =  CONVERT(TIMEGC,'REAL')
	OUTPUT = 'THIS AVERAGES TO ' (TIMEGC / K) 'MSEC. PER'
+	' GARBAGE COLLECT AND ' (TIMEGC / FREED) ' MSEC. PER'
+	' STORAGE UNIT.'			:(RETURN)
TIMEGC_END
