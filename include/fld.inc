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
* FLD.inc - FLD(ST,I) will return (by name) the Ith field of the
*	    structure ST, failing if I exceeds the number of
*	    fields in the structure ST.
*
*	    Given:
*		DATA("FOO(A,B)")
*		X = FOO("aaa","bbb")
*		Y = .FLD(X,2)
*	    Then:
*		$Y yields "bbb"
*	    and	$Y = "ccc" changes B(X) to "ccc"
*
	DEFINE('FLD(ST,I)')			:(FLD_END)
FLD	FLD  =  .APPLY(FIELD(DATATYPE(ST), I), ST)
+						:S(NRETURN)F(FRETURN)
FLD_END
