
#pragma once

#include <vector>
using namespace std;

class SudokuGraph
{
private:
    static const int VERTEX_COUNT = 81;

    
    vector<int> adj[VERTEX_COUNT];


    int edgeCount;

public:
   
    SudokuGraph();

    
    void BuildGraph();

    
    const vector<int>& GetNeighbors(int vertex) const;

    
    int GetVertexCount() const;

    
    int GetEdgeCount() const;
};
