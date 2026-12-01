#!/usr/bin/env python3
"""
Hack Assembler - Nand2Tetris Capstone, K = 41
Usage: python assembler.py Prog.asm

Two-pass assembler:
1. Records labels and their ROM addresses.
2. Converts A- and C-instructions into 16-bit Hack machine code.

K-specific feature:
K = 41, and 41 mod 3 = 2, so the assembler prints a warning
if a label is defined more than once.
"""
import sys
import os

COMP = {
    '0': '0101010', '1': '0111111', '-1': '0111010',
    'D': '0001100', 'A': '0110000', '!D': '0001101',
    '!A': '0110001', '-D': '0001111', '-A': '0110011',
    'D+1': '0011111', 'A+1': '0110111', 'D-1': '0001110',
    'A-1': '0110010', 'D+A': '0000010', 'D-A': '0010011',
    'A-D': '0000111', 'D&A': '0000000', 'D|A': '0010101',
    'M': '1110000', '!M': '1110001', '-M': '1110011',
    'M+1': '1110111', 'M-1': '1110010', 'D+M': '1000010',
    'D-M': '1010011', 'M-D': '1000111', 'D&M': '1000000',
    'D|M': '1010101'
}
DEST = {'': '000', 'M': '001', 'D': '010', 'MD': '011',
        'A': '100', 'AM': '101', 'AD': '110', 'AMD': '111'}
JUMP = {'': '000', 'JGT': '001', 'JEQ': '010', 'JGE': '011',
        'JLT': '100', 'JNE': '101', 'JLE': '110', 'JMP': '111'}

PREDEFINED = {'SP': 0, 'LCL': 1, 'ARG': 2, 'THIS': 3, 'THAT': 4,
              'SCREEN': 16384, 'KBD': 24576}
PREDEFINED.update({f'R{i}': i for i in range(16)})

def clean(line):
    return line.split('//', 1)[0].replace(' ', '').replace('\t', '').strip()

def first_pass(lines):
    symbols = dict(PREDEFINED)
    rom = 0
    for line_no, instruction in lines:
        if instruction.startswith('(') and instruction.endswith(')'):
            label = instruction[1:-1]
            if not label:
                raise ValueError(f"Line {line_no}: empty label")
            if label in symbols:
                # K=41 -> K mod 3 = 2: warn on duplicate label definitions.
                print(f"Warning: Line {line_no}: label '{label}' is already defined")
            else:
                symbols[label] = rom
        else:
            rom += 1
    return symbols

def encode_c(instruction, line_no):
    dest, jump = '', ''
    if '=' in instruction:
        dest, instruction = instruction.split('=', 1)
    if ';' in instruction:
        instruction, jump = instruction.split(';', 1)
    comp = instruction
    if comp not in COMP or dest not in DEST or jump not in JUMP:
        raise ValueError(f"Line {line_no}: invalid instruction '{instruction}'")
    return '111' + COMP[comp] + DEST[dest] + JUMP[jump]

def assemble(source_lines):
    lines = []
    for line_no, raw in enumerate(source_lines, start=1):
        instruction = clean(raw)
        if instruction:
            lines.append((line_no, instruction))

    symbols = first_pass(lines)
    machine_code = []
    next_variable = 16

    for line_no, instruction in lines:
        if instruction.startswith('(') and instruction.endswith(')'):
            continue
        if instruction.startswith('@'):
            symbol = instruction[1:]
            if symbol.isdigit():
                value = int(symbol)
            else:
                if symbol not in symbols:
                    symbols[symbol] = next_variable
                    next_variable += 1
                value = symbols[symbol]
            if not 0 <= value <= 32767:
                raise ValueError(f"Line {line_no}: address/value out of range: {value}")
            machine_code.append(format(value, '016b'))
        else:
            machine_code.append(encode_c(instruction, line_no))
    return machine_code

def main():
    if len(sys.argv) != 2 or not sys.argv[1].lower().endswith('.asm'):
        sys.exit('Usage: python assembler.py <file.asm>')
    source_path = sys.argv[1]
    try:
        with open(source_path, encoding='utf-8') as source:
            binary = assemble(source.readlines())
        output_path = os.path.splitext(source_path)[0] + '.hack'
        with open(output_path, 'w', encoding='utf-8') as output:
            output.write('\n'.join(binary) + '\n')
        print(f'{source_path} -> {output_path} ({len(binary)} instructions)')
    except (OSError, ValueError) as error:
        sys.exit(str(error))

if __name__ == '__main__':
    main()
