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
* FRSORT.inc - FRSORT(S) will do a frequency sort on the characters
*	       of the string S.  The most frequent character will
*	       appear first in the string returned.
*
-INCLUDE "skim.inc"
-INCLUDE "count.inc"
-INCLUDE "ai.inc"
-INCLUDE "msort.inc"
-INCLUDE "stringou.inc"
-INCLUDE "crack.inc"
-INCLUDE "seq.inc"
	DEFINE('FRSORT(S)SC,C,N,I')		:(FRSORT_END)
FRSORT	C  =  CRACK(SKIM(S))
	N  =  ARRAY(PROTOTYPE(C))
	SEQ('  N[I]  =  COUNT(S,C[I]) ' , .I)
	FRSORT  =  STRINGOUT(AI(C,MSORT(N,'LT')))  :(RETURN)
FRSORT_END
