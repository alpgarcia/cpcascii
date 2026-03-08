# Simple BASIC program example
# This demonstrates the utf8toascii converter

10 MODE 1
20 BORDER 0
30 INK 0,0
40 INK 1,26
50 PAPER 0
60 PEN 1

# Main program loop
100 CLS
110 LOCATE 10,12
120 PRINT "Hello, Amstrad CPC!"
130 LOCATE 10,14
140 PRINT "Press any key..."

# Wait for key
200 IF INKEY$="" THEN 200
210 CLS

# Count from 1 to 10
300 FOR I=1 TO 10
310 PRINT "Number: ";I
320 NEXT I

# End program
999 END

