#include <iostream>
#include "SudokuBoard.h"
#include "SudokuGraph.h"    

using namespace std;

int main()
{

    SudokuBoard board;

    board.SetCell(0, 0, 5);
    board.SetCell(0, 1, 3);

    cout << "=== SUDOKU BOARD ===" << endl;
    board.Print();


    SudokuGraph graph;

    graph.BuildGraph();

    cout << "\n=== SUDOKU GRAPH ===" << endl;
    cout << "So dinh: "
         << graph.GetVertexCount() << endl;

    cout << "So canh: "
         << graph.GetEdgeCount() << endl;

    return 0;
}
