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
* DAY.inc - DAY(DATE) will return the day of the week appropriate
*	    to the given date.  DATE is given as month/day/year.
*
	DEFINE('DAY(DATE)M,Y')
	YEAR_  =  365
	YEAR_4  =  4 * YEAR_ + 1
	CENT_  =  (25 * YEAR_4) - 1
	CENT_4  =  4 * CENT_ + 1
	DAY_ZERO  =  2
						:(DAY_END)
DAY	DATE      BREAK('/-') . M   LEN(1)
+	(BREAK('/-') . D  LEN(1)  REM . Y  |  REM . D)
	(IDENT(Y,'')  DATE()) ANY('/-') ARB ANY('/-')  LEN(2) . Y
	Y  =  EQ(SIZE(Y),2)   '19'  Y
	M  =  LE(M,2)  M + 12			:F(DAY_1)
	Y  =  Y - 1
DAY_1	M  =  M - 3
DAY_2	DAY = (Y / 400) * CENT_4 + (REMDR(Y,400) / 100) * CENT_
.	+  (REMDR(Y,100) / 4) * YEAR_4 +  REMDR(Y,4) * YEAR_
	DAY = DAY + ((153 * M) + 2) / 5 + D + DAY_ZERO
	D  =  REMDR(DAY,7)
	'0SUN1MON2TUES3WEDNES4THURS5FRI6SATUR7'
+	D  BREAK('01234567') . DAY
	DAY  =  DAY   'DAY'			:(RETURN)
DAY_END
