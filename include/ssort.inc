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
* SSORT - SSORT(SS,S) is a string sort.  The string S is
*	  inserted into a string of strings (separated by
*	  commas) in SS.  The augmented list is returned
*	  as value.
*
	DEFINE('SSORT(SSORT,S)T')
	SS_PAT = ',' (BREAK(',') $ T *LGT(T,S) | RPOS(0)) . T
						:(SSORT_END)
SSORT	SSORT  SS_PAT  =  ',' S ',' T		:S(RETURN)
	SSORT  =  ',' S ','			:(RETURN)
SSORT_END
