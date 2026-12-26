#include "../core/SudokuBoard.h"
#include "../core/SudokuGraph.h"
#include "../core/GraphColoringSolver.h"
#include "../core/SolverEvent.h"


static SudokuBoard board;
static SudokuGraph graph;
static GraphColoringSolver solver(graph);


#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API __attribute__((visibility("default")))
#endif

extern "C"
{
    
    API void SetCell(int row, int col, int value)
    {
        board.SetCell(row, col, value);
    }

    
    API int GetCell(int row, int col)
    {
        return board.GetCell(row, col);
    }

    
    API void ResetBoard()
    {
        board.Reset();
    }

    
    API void BuildGraph()
    {
        graph.BuildGraph();
    }

    
    API int GetVertexCount()
    {
        return graph.GetVertexCount();
    }

    
    API int GetEdgeCount()
    {
        return graph.GetEdgeCount();
    }

    
    API int GetNeighborCount(int vertex)
    {
        return static_cast<int>(
            graph.GetNeighbors(vertex).size()
        );
    }

    
    API int GetNeighborAt(int vertex, int index)
    {
        const vector<int>& neighbors =
            graph.GetNeighbors(vertex);

        if (index < 0 || index >= static_cast<int>(neighbors.size()))
            return -1;

        return neighbors[index];
    }

    
    API int Solver_Init()
    {
        graph.BuildGraph();
        return solver.Init(board);
    }

    
    API int Solver_StepN(SolverEvent* buffer, int maxCount)
    {
        if (buffer == nullptr || maxCount <= 0)
            return 0;

        int count = 0;

        while (count < maxCount)
        {
            if (!solver.Step(buffer[count]))
                break;

            int type = buffer[count].type;
            count++;

            if (type == EVENT_SOLVED || type == EVENT_FAILED)
                break;
        }

        return count;
    }

    
    API void Solver_Reset()
    {
        solver.Reset();
    }

   
    API int Solver_GetState()
    {
        return static_cast<int>(solver.GetState());
    }

    
    API int Solver_GetColor(int vertex)
    {
        return solver.GetColor(vertex);
    }

    API int Solver_GetStepCount()
    {
        return solver.GetStepCount();
    }
}
