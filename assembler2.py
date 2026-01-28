#!/opt/homebrew/bin/python3.12

import sys

if len(sys.argv) != 2:
    print("Usage: python assembler.py <filename.asm>")
    sys.exit(1)

input_file = sys.argv[1]
output_file = input_file.replace(".asm", ".hack")


class Parser:
    def __init__(self, filename):
        with open(filename) as f:
            self.commands = [
                line.split("//")[0].strip() for line in f if line.split("//")[0].strip()
            ]
        self.current_command = None
        self.current_command_line = -1

    def hasMoreCommands(self):
        return self.current_command_line + 1 < len(self.commands)

    def advance(self):
        self.current_command_line += 1
        self.current_command = self.commands[self.current_command_line]

    def commandType(self):
        if self.current_command[0] == "@":
            return "A_COMMAND"
        elif self.current_command.__contains__(
            "="
        ) or self.current_command.__contains__(";"):
            return "C_COMMAND"
        elif self.current_command[0] == "(":
            return "L_COMMAND"

    def symbol(self):
        if self.commandType() == "A_COMMAND":
            return self.current_command[1:]
        elif self.commandType() == "L_COMMAND":
            return self.current_command[1:-1]

        TypeError("not called on the right kind of command")

    def dest(self):
        if "=" in self.current_command:
            return self.current_command.split("=")[0]
        return None

    def comp(self):
        if self.commandType() == "C_COMMAND":
            cmd = self.current_command
            # Remove dest part if it exists
            if "=" in cmd:
                cmd = cmd.split("=")[1]
            # Remove jump part if it exists
            if ";" in cmd:
                cmd = cmd.split(";")[0]
            return cmd

    def jump(self):
        if self.commandType() == "C_COMMAND":
            if ";" in self.current_command:
                return self.current_command.split(";")[1]
            return None  # or "null"


# print("#####")

# testParser = Parser("test.txt")
# assert testParser.hasMoreCommands()
# testParser.advance()
# print(testParser.current_command)
# print(testParser.commandType())


class Code:
    def __init__(self, mnemonic):
        self.mnemonic = mnemonic

    def dest(self):
        match self.mnemonic:
            case None | "null" | "":
                return "000"
            case "M":
                return "001"
            case "D":
                return "010"
            case "MD":
                return "011"
            case "A":
                return "100"
            case "AM":
                return "101"
            case "AD":
                return "110"
            case "AMD":
                return "111"

    def comp(self):
        match self.mnemonic:
            # a=0 computations (using A register)
            case "0":
                return "0101010"
            case "1":
                return "0111111"
            case "-1":
                return "0111010"
            case "D":
                return "0001100"
            case "A":
                return "0110000"
            case "!D":
                return "0001101"
            case "!A":
                return "0110001"
            case "-D":
                return "0001111"
            case "-A":
                return "0110011"
            case "D+1":
                return "0011111"
            case "A+1":
                return "0110111"
            case "D-1":
                return "0001110"
            case "A-1":
                return "0110010"
            case "D+A":
                return "0000010"
            case "D-A":
                return "0010011"
            case "A-D":
                return "0000111"
            case "D&A":
                return "0000000"
            case "D|A":
                return "0010101"

            # a=1 computations (using M register instead of A)
            case "M":
                return "1110000"
            case "!M":
                return "1110001"
            case "-M":
                return "1110011"
            case "M+1":
                return "1110111"
            case "M-1":
                return "1110010"
            case "D+M":
                return "1000010"
            case "D-M":
                return "1010011"
            case "M-D":
                return "1000111"
            case "D&M":
                return "1000000"
            case "D|M":
                return "1010101"

    def jump(self):
        match self.mnemonic:
            case None | "null" | "":
                return "000"
            case "JGT":
                return "001"
            case "JEQ":
                return "010"
            case "JGE":
                return "011"
            case "JLT":
                return "100"
            case "JNE":
                return "101"
            case "JLE":
                return "110"
            case "JMP":
                return "111"


class SymbolTable:
    def __init__(self):
        self.symbolTable = {
            # Special pointers (0-4)
            "SP": 0,
            "LCL": 1,
            "ARG": 2,
            "THIS": 3,
            "THAT": 4,
            # Virtual registers (0-15)
            "R0": 0,
            "R1": 1,
            "R2": 2,
            "R3": 3,
            "R4": 4,
            "R5": 5,
            "R6": 6,
            "R7": 7,
            "R8": 8,
            "R9": 9,
            "R10": 10,
            "R11": 11,
            "R12": 12,
            "R13": 13,
            "R14": 14,
            "R15": 15,
            # I/O pointers
            "SCREEN": 16384,  # 0x4000
            "KBD": 24576,  # 0x6000
        }

        self.next_variable_address = 16

    def addEntry(self, symbol, address):
        self.symbolTable[symbol] = address

    def contains(self, symbol):
        return self.symbolTable.__contains__(symbol)

    def getAddress(self, symbol):
        return self.symbolTable[symbol]


testParser = Parser(input_file)
symbolTable = SymbolTable()


# assembler pass 1
ROMCounter = 0
while testParser.hasMoreCommands():
    testParser.advance()
    if (
        testParser.commandType() == "A_COMMAND"
        or testParser.commandType() == "C_COMMAND"
    ):
        ROMCounter += 1
    if testParser.commandType() == "L_COMMAND":
        symbolTable.addEntry(testParser.symbol(), ROMCounter)

print(symbolTable.symbolTable)

# assembler pass 2
testParser = Parser(input_file)
output_lines = []

while testParser.hasMoreCommands():
    testParser.advance()
    if testParser.commandType() == "A_COMMAND":
        symbol = testParser.symbol()

        # Check if it's a number or a symbol
        if symbol.isdigit():
            # if a number e.g. @100
            value = format(int(symbol), "015b")
            output_lines.append("0" + value)
        else:
            # if a symbol e.g. @sum or @LOOP
            if symbolTable.contains(symbol):
                address = symbolTable.getAddress(symbol)
            else:
                # New variable
                address = symbolTable.next_variable_address
                symbolTable.addEntry(symbol, address)
                symbolTable.next_variable_address += 1

            value = format(address, "015b")
            output_lines.append("0" + value)

    elif testParser.commandType() == "C_COMMAND":
        comp_code = Code(testParser.comp()).comp()
        dest_code = Code(testParser.dest()).dest()
        jump_code = Code(testParser.jump()).jump()
        instruction = f"111{comp_code}{dest_code}{jump_code}"
        output_lines.append(instruction)
    else:
        pass


with open(output_file, "w") as f:
    f.write("\n".join(output_lines))
