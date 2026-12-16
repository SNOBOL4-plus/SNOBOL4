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
* TEMP.inc - TEMP() produces temporary variable names for
*	     TR.inc and L_ONE.spt.  Uses global TEMP_NO.
*
	DEFINE('TEMP()')			:(TEMP_END)
TEMP	TEMP_NO  =  TEMP_NO + 1
	TEMP  =  'TEMP'  TEMP_NO		:(RETURN)
TEMP_END
