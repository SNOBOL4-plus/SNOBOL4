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
* RANDOM.inc - RANDOM(N) will return an integer uniformly
*	       distributed on 1,2,...,N.  If N=0, it will
*	       return a real uniformly distributed in the
*	       interval [0,1).
*
	DEFINE('RANDOM(N)')
	RAN_VAR  =  1				:(RANDOM_END)
RANDOM
	RAN_VAR = REMDR(RAN_VAR * 4676, 414971)
	RANDOM  = RAN_VAR / 414971.
	RANDOM  = NE(N,0) CONVERT(RANDOM * N,'INTEGER') + 1
						:(RETURN)
RANDOM_END
