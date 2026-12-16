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
* SWAP.inc - SWAP(.N,.M) will swap the contents of the two named
*	     variables.
*
	DEFINE('SWAP(SWAP_ARG1,SWAP_ARG2)')	:(SWAP_END)
SWAP	SWAP  =  $SWAP_ARG1
	$SWAP_ARG1  =  $SWAP_ARG2
	$SWAP_ARG2  =  SWAP
	SWAP  =					:(RETURN)
SWAP_END
