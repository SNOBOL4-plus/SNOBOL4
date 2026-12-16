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
* QUOTE.inc - QUOTE(S) will convert its argument to a string
*	      which will resemble a SNOBOL4 expression which,
*	      when evaluated, will yield the original string S.
*
-INCLUDE "repl.inc"
	DEFINE('QUOTE(S)S1,Q,QQ')		:(QUOTE_END)
QUOTE	Q  =  "'"  ;  QQ  =  '"'
	QUOTE = Q REPL(S, Q, Q ' ' QQ Q QQ ' ' Q) Q  :(RETURN)
QUOTE_END

