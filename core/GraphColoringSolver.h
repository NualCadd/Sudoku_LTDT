#pragma once

#include <vector>
#include "SudokuBoard.h"
#include "SudokuGraph.h"
#include "SolverEvent.h"


class GraphColoringSolver
{
public:
    enum State
    {
        IDLE    = 0,  
        RUNNING = 1,
        SOLVED  = 2,
        FAILED  = 3
    };

private:
    static const int VERTICES = 81;
    static const int COLORS = 9;

    enum Phase
    {
        PHASE_SELECT,  
        PHASE_TRY      
    };

    struct Frame
    {
        int vertex;
        int nextColor;  
        bool assigned;  
    };

    const SudokuGraph* graph;

    int color[VERTICES];                       
    bool fixed[VERTICES];                      
    int neighborColorCount[VERTICES][COLORS + 1];  

    std::vector<Frame> stack;
    Phase phase;
    State state;
    int stepCount;

    void Paint(int vertex, int c);
    void Erase(int vertex);
    int SelectVertex() const;
    int FindConflict(int vertex, int c) const;
    void Fill(SolverEvent& ev, int type, int vertex, int c, int other);

public:
    explicit GraphColoringSolver(const SudokuGraph& g);

   
    int Init(const SudokuBoard& board);


    bool Step(SolverEvent& ev);

    void Reset();

    State GetState() const;
    int GetColor(int vertex) const;
    bool IsFixed(int vertex) const;
    int GetStepCount() const;
    int GetDepth() const;
};
