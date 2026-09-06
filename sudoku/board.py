from __future__ import annotations

import random
from itertools import compress
from typing import Optional
from pydantic import BaseModel, Field, model_validator


def reshape(one_d_list: list[int], new_width) -> list[list[int]]:
    if len(one_d_list) % new_width != 0:
        raise ValueError("The old length should be divisible by the new width!")

    return [
        one_d_list[i*new_width: (i+1)*new_width]
        for i in range(len(one_d_list) // new_width)
    ]

class SudokuBoard(BaseModel):
    cells: list[int] = Field(..., description="The contents of the board")

    size: Optional[int] = Field(9, description="Define the square board size nxn")
    box_width: Optional[int] = Field(3, description="The width of a smaller sub grid")
    box_height: Optional[int] = Field(3, description="The height of a smaller sub grid")

    @model_validator(mode="after")
    def validate_box(self) -> SudokuBoard:
        if self.size % self.box_width != 0:
            raise ValueError("The width of the box does not fit an integer time the size.")

        if self.size % self.box_height != 0:
            raise ValueError("The height of the box does not fit an integer time the size.")

        if self.box_width * self.box_height != self.size:
            raise ValueError(
                "The amount of cells in a box needs to be the same as the board size! "
                f"Expected {self.size} but got {self.box_width * self.box_height}."
            )

        return self

    @model_validator(mode="after")
    def validate_cells(self) -> SudokuBoard:
        if len(self.cells) != self.size**2:
            raise ValueError(
                "Check the amount of cells in the cells input. It should be the square of the board size."
            )

        return self

    @property
    def total_box_amount(self) -> int:
        return int(self.size**2 / (self.box_width * self.box_height))

    def get_box(self, n=0) -> list[int]:
        """
        Returns the contents of the nth box. We start counting from 0.

        Example (we start at 0 because python indices start at 0)

        [0,     1,      2,      3,      4,      5,      6,      7,      8]
        [9,     10,     11,     12,     13,     14,     15,     16,     17]
        [18,    19,     20,     21,     22,     23,     24,     25,     26]
        [27,    28,     29,     30,     31,     32,     33,     34,     35]
        [36,    37,     38,     39,     40,     41,     42,     43,     44]
        [45,    46,     47,     48,     49,     50,     51,     52,     53]
        [54,    55,     56,     57,     58,     59,     60,     61,     62]
        [63,    64,     65,     66,     67,     68,     69,     70,     71]
        [72,    73,     74,     75,     76,     77,     78,     79,     80]

        For box 1 we want [0, 1, 2, 9, 10, 11, 18, 19, 20]
        The adjacent numbers can be obtained by integer dividing by the box width.
        The numbers in this example need to equal 0, 3 and 6. This depends on how many times the
        width of a box can fit in the size of the overall board.

        :param n: The nth box, counting from the top left corner. Going right then down.
        :return:
        """
        if n >= self.total_box_amount:
            raise ValueError(
                f"Box number out of bounds! Current value {n=}, max value{self.total_box_amount=}! "
                "Please keep in mind that the indices start at 0."
            )

        # We divide each rows into sections of cells that equals the box_width
        # If the box is 3 high, we need 3 such sections. Because we work with this group of cells
        # the next box will be just 1 higher.
        #

        boxes_per_row = self.size//self.box_width
        rows_per_box = self.box_height

        # This one is used to determine the first row of a box
        current_row = n // boxes_per_row * rows_per_box

        current_col = n % boxes_per_row

        # We divide each rows into sections of cells that equals the box_width
        # If the box is 3 high, we need 3 such sections. Because we work with this group of cells
        # the next box will be just 1 higher.
        range_start = current_row*boxes_per_row + current_col
        range_end = range_start + boxes_per_row * rows_per_box

        # The integer division by the box_width makes sure that we group cells belonging to the same row and same box
        # By defining the range start and end, we can do a step size.
        chosen_cells = [
            True if (cell // self.box_width) in range(range_start, range_end, boxes_per_row) else False
            for cell in range(self.size**2)
        ]

        return list(compress(self.cells, chosen_cells))

    def get_row(self, n=0) -> list[int]:
        """
        Get the nth row of the board.
        :param n:
        :return:
        """
        if n >= self.size or n < 0:
            raise ValueError("Row index out of bounds!")

        return self.cells[n*self.size: (n+ 1)*self.size]


    def get_column(self, n=0) -> list[int]:
        if n >= self.size or n < 0:
            raise ValueError("Column index out of bounds!")

        return self.cells[n::self.size]

    def get_cell(self, row: int, col: int) -> int:
        if row >= self.size or row < 0:
            raise ValueError("Row index out of bounds!")

        if col >= self.size or col < 0:
            raise ValueError("Column index out of bounds!")

        return self.cells[row*self.size + col]

    def group_is_valid(self, cells: list[int]) -> bool:
        """
        Checks whether the element is valid. A cel
        :param cells: A group is either a row, column or box. This cells input is a list of numbers.
        :return:
        """
        if len(cells) != self.size:
            raise ValueError("Invalid length!")

        # Check if all elements are unique
        if len(set(cells)) != len(cells):
            print("The numbers in the cells are not unique!")
            print(cells)
            return False

        if max(cells) != self.size or min(cells) != 1:
            print(f"Values should be in the range of 1 and {self.size}")
            print(cells)
            return False

        return True

    def board_is_valid(self) -> bool:
        # rows
        for n in range(self.size):
            if not self.group_is_valid(self.get_row(n)):
                print(f"Invalid row {n}")
                return False
        # Columns
        for n in range(self.size):
            if not self.group_is_valid(self.get_column(n)):
                print(f"Invalid column {n}")
                return False
        # Boxes
        for n in range(self.total_box_amount):
            if not self.group_is_valid(self.get_box(n)):
                print(f"Invalid box {n}")
                return False

        return True



    def print_board(self) -> None:
        reshaped = reshape(self.cells, self.size)
        for row in reshaped:
            print(row)

    def print_box(self, n=0) -> None:
        reshaped = reshape(self.get_box(n=n), self.box_width)
        for row in reshaped:
            print(row)

    @classmethod
    def generate_board(cls, size: int= 6, box_width:int = 3, box_height:int=2) -> SudokuBoard:
        cells = [n+1 for n in range(size)]*size

        while True:
            random.shuffle(cells)
            s = SudokuBoard(
                cells=cells,
                size=size,
                box_width=box_width,
                box_height=box_height,
            )
            if s.board_is_valid():
                return s

if __name__=="__main__":

    valid_board = [
        4, 6, 1, 3, 5, 2,
        2, 3, 5, 4, 1, 6,
        1, 4, 2,5, 6, 3,
        3, 5, 6,1, 2, 4,
        6, 1, 4, 2, 3, 5,
        5, 2, 3, 6, 4, 1,
    ]

    s1 = SudokuBoard(size=6, box_width=3, box_height=2,cells=valid_board)
    for box in range(int(s1.total_box_amount)):
        s1.print_box(box)
        print("")
        print("")

    s1.print_board()
    print("")
    print(s1.get_row(0))
    print(s1.get_column(5))
    print(s1.board_is_valid())

    print(s1.get_cell(row=5,col=0))

