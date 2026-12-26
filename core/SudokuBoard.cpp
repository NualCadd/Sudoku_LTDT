#include "SudokuBoard.h"
#include <iostream>
using namespace std;


SudokuBoard::SudokuBoard()
{
    Reset();
}


void SudokuBoard::SetCell(int row, int col, int value)
{
    if (row >= 0 && row < 9 &&
        col >= 0 && col < 9 &&
        value >= 0 && value <= 9)
    {
        board[row][col] = value;
    }
}


int SudokuBoard::GetCell(int row, int col) const
{
    if (row >= 0 && row < 9 &&
        col >= 0 && col < 9)
    {
        return board[row][col];
    }

    return -1;
}


void SudokuBoard::Reset()
{
    for (int row = 0; row < 9; row++)
    {
        for (int col = 0; col < 9; col++)
        {
            board[row][col] = 0;
        }
    }
}


void SudokuBoard::Print() const
{
    for (int row = 0; row < 9; row++)
    {
        for (int col = 0; col < 9; col++)
        {
            cout << board[row][col] << " ";

            if ((col + 1) % 3 == 0 && col != 8)
            {
                cout << "| ";
            }
        }

        cout << endl;

        if ((row + 1) % 3 == 0 && row != 8)
        {
            cout << "------+-------+------" << endl;
        }
    }
}
