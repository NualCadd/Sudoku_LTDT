
#include "SudokuGraph.h"

SudokuGraph::SudokuGraph()
    : edgeCount(0)
{
}

void SudokuGraph::BuildGraph()
{
    edgeCount = (VERTEX_COUNT * 20) / 2;

    for (int row = 0; row < 9; row++)
    {
        for (int col = 0; col < 9; col++)
        {
            int vertex = row * 9 + col;
            adj[vertex].clear();

            for (int neighborRow = 0; neighborRow < 9; neighborRow++)
            {
                for (int neighborCol = 0; neighborCol < 9; neighborCol++)
                {
                    int neighbor = neighborRow * 9 + neighborCol;

                    if (neighbor == vertex)
                    {
                        continue;
                    }

                    bool sameRow = row == neighborRow;
                    bool sameCol = col == neighborCol;
                    bool sameBox = row / 3 == neighborRow / 3 &&
                                   col / 3 == neighborCol / 3;

                    if (sameRow || sameCol || sameBox)
                    {
                        adj[vertex].push_back(neighbor);
                    }
                }
            }
        }
    }
}

const vector<int>& SudokuGraph::GetNeighbors(int vertex) const
{
    static const vector<int> empty;

    if (vertex < 0 || vertex >= VERTEX_COUNT)
    {
        return empty;
    }

    return adj[vertex];
}

int SudokuGraph::GetVertexCount() const
{
    return VERTEX_COUNT;
}

int SudokuGraph::GetEdgeCount() const
{
    return edgeCount;
}
