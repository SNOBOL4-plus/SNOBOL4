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
* IP.inc - IP(P) will invert a permutation  vector contained
*	   in the array P.  No additional storage is consumed.
*
	DEFINE('IP(P)M,PM,K,PK,PPK')		:(IP_END)
IP	M  =  M + 1
	IP  =  ~P[M]  P				:S(RETURN)
	P[M]  =  LT(P[M],0) -P[M]		:S(IP)
	EQ(P[M],M)				:S(IP)
	K  =  M   ;   PK  =  P[M]
IP_LOOP	PPK  =  P[PK]
	P[PK]  =  -K
	K  =  PK
	PK  =  PPK
	EQ(PK,M)				:F(IP_LOOP)
	P[PK]  =  K				:(IP)
IP_END
