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
* PUT.inc - PUT(L) will output L.  It will label the OUTPUTted
*	    line starting in column 73.  The user may specify
*	    a label by assigning a string to the variable
*	    PUT_LABEL.  The lines will be numbered in increments
*	    of 1; the increment can be changed by assigning
*	    an appropriate value to PUT_INC.
*
-INCLUDE "lpad.inc"
-INCLUDE "rpad.inc"
	DEFINE('PUT(L)')
	PUT_INC  =  1
						:(PUT_END)
PUT	PUT_N  =  PUT_N + PUT_INC
	OUTPUT  =   RPAD(L,72)  PUT_LABEL
+	LPAD(PUT_N, 8 - SIZE(PUT_LABEL))
	PUNCH  =  OUTPUT			:(RETURN)
PUT_END
