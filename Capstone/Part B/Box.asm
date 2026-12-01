// Box.asm - Nand2Tetris Capstone, K = 41
// Part C: Draw a black box while a key is pressed; clear it when released.
//
// Starting row = K = 41
// Height = 20 screen rows
// Width = 16 * ((K mod 4) + 1) = 16 * 2 = 32 pixels (2 words)
// SCREEN = 16384; one screen row = 32 words
// Start address = SCREEN + 32 * 41 = 17696
// Box occupies rows 41 through 60, word columns 0 and 1.

(LOOP)
    // Check whether a key is pressed.
    @KBD
    D=M
    @DRAW
    D;JGT
    @CLEAR
    0;JMP

(DRAW)
    // Start at screen row 41, word column 0.
    @17696
    D=A
    @addr
    M=D
    @20
    D=A
    @rows
    M=D

(DRAW_ROW)
    // Draw two adjacent 16-pixel words (32 pixels).
    @addr
    A=M
    M=-1
    @addr
    M=M+1
    @addr
    A=M
    M=-1

    // Advance to the same word column in the next screen row.
    @31
    D=A
    @addr
    M=D+M
    @rows
    M=M-1
    D=M
    @DRAW_ROW
    D;JGT
    @LOOP
    0;JMP

(CLEAR)
    // Start at screen row 41, word column 0.
    @17696
    D=A
    @addr
    M=D
    @20
    D=A
    @rows
    M=D

(CLEAR_ROW)
    // Clear the same two words in each of the 20 rows.
    @addr
    A=M
    M=0
    @addr
    M=M+1
    @addr
    A=M
    M=0

    // Advance to the next screen row.
    @31
    D=A
    @addr
    M=D+M
    @rows
    M=M-1
    D=M
    @CLEAR_ROW
    D;JGT
    @LOOP
    0;JMP
