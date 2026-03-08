# Graphics demo with Spanish comments
# Demostración de gráficos

10 MODE 0
20 BORDER 0
30 INK 0,0
40 INK 1,6
50 INK 2,24
60 INK 3,18

100 CLS

# Dibujar círculos - Draw circles
200 FOR R=10 TO 100 STEP 10
210 CIRCLE 320,200,R,1
220 NEXT R

# Dibujar líneas - Draw lines
300 FOR I=0 TO 639 STEP 20
310 MOVE I,0
320 DRAW 639-I,399,2
330 NEXT I

# Texto final - Final text
400 LOCATE 10,20
410 PRINT "Gráficos en Amstrad CPC"
420 LOCATE 10,22
430 PRINT "Pulsa una tecla..."

500 IF INKEY$="" THEN 500

999 END

