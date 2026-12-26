#pragma once

class SudokuBoard
{
private:
    int board[9][9];

public:
    SudokuBoard();

    void SetCell(int row, int col, int value);
    int GetCell(int row, int col) const;

    void Reset();

    void Print() const;
};