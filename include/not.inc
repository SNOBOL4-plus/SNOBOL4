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
* NOT.inc - NOT(P) will return a pattern which will match
*	    the null string if P fails and fail if P matches.
*	    If P aborts, NOT(P) will also abort.
*
-INCLUDE "push.inc"
	DEFINE('NOT(P)')			:(NOT_END)
NOT	NOT  =  *PUSH() P *(POP() PUSH(1)) FAIL  |
+	*IDENT(POP())				:(RETURN)
NOT_END
