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
* PHRASE.inc - Functions to generate praise, insult, and delaying text
*	       for game playing.  INPUT must be open by the caller to
*	       the file containing the phrase text.
*
-INCLUDE "dexp.inc"
-INCLUDE "rsentenc.inc"
	DEXP("PRAISE() = RSENTENCE('<PRAISE>')")
	DEXP("INSULT() = RSENTENCE('<INSULT>')")
	DEXP("LETMESEE() = RSENTENCE('<LETMESEE>')")
