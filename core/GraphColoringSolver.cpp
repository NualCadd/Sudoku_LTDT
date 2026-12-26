#include "GraphColoringSolver.h"

GraphColoringSolver::GraphColoringSolver(const SudokuGraph& g)
    : graph(&g), phase(PHASE_SELECT), state(IDLE), stepCount(0)
{
    Reset();
}

void GraphColoringSolver::Reset()
{
    for (int v = 0; v < VERTICES; v++)
    {
        color[v] = 0;
        fixed[v] = false;

        for (int c = 0; c <= COLORS; c++)
        {
            neighborColorCount[v][c] = 0;
        }
    }

    stack.clear();
    phase = PHASE_SELECT;
    state = IDLE;
    stepCount = 0;
}


void GraphColoringSolver::Paint(int vertex, int c)
{
    color[vertex] = c;

    for (int n : graph->GetNeighbors(vertex))
    {
        neighborColorCount[n][c]++;
    }
}


void GraphColoringSolver::Erase(int vertex)
{
    int c = color[vertex];

    if (c == 0)
    {
        return;
    }

    for (int n : graph->GetNeighbors(vertex))
    {
        neighborColorCount[n][c]--;
    }

    color[vertex] = 0;
}

int GraphColoringSolver::Init(const SudokuBoard& board)
{
    Reset();

    for (int v = 0; v < VERTICES; v++)
    {
        int value = board.GetCell(v / 9, v % 9);

        if (value >= 1 && value <= COLORS)
        {
            fixed[v] = true;
            Paint(v, value);
        }
    }

    int conflicts = 0;

    for (int v = 0; v < VERTICES; v++)
    {
        if (fixed[v] && neighborColorCount[v][color[v]] > 0)
        {
            conflicts++;
        }
    }

    if (conflicts == 0)
    {
        state = RUNNING;
    }

    return conflicts;
}


int GraphColoringSolver::SelectVertex() const
{
    int best = -1;
    int bestSaturation = -1;
    int bestFree = -1;

    for (int v = 0; v < VERTICES; v++)
    {
        if (color[v] != 0)
        {
            continue;
        }

        int saturation = 0;

        for (int c = 1; c <= COLORS; c++)
        {
            if (neighborColorCount[v][c] > 0)
            {
                saturation++;
            }
        }

        int freeNeighbors = 0;

        for (int n : graph->GetNeighbors(v))
        {
            if (color[n] == 0)
            {
                freeNeighbors++;
            }
        }

        if (saturation > bestSaturation ||
            (saturation == bestSaturation && freeNeighbors > bestFree))
        {
            best = v;
            bestSaturation = saturation;
            bestFree = freeNeighbors;
        }
    }

    return best;
}


int GraphColoringSolver::FindConflict(int vertex, int c) const
{
    if (neighborColorCount[vertex][c] == 0)
    {
        return -1;
    }

    for (int n : graph->GetNeighbors(vertex))
    {
        if (color[n] == c)
        {
            return n;
        }
    }

    return -1;
}

void GraphColoringSolver::Fill(SolverEvent& ev, int type, int vertex, int c, int other)
{
    ev.type = type;
    ev.vertex = vertex;
    ev.color = c;
    ev.other = other;
    ev.depth = static_cast<int>(stack.size());
    ev.step = ++stepCount;
}

bool GraphColoringSolver::Step(SolverEvent& ev)
{
    if (state != RUNNING)
    {
        ev.type = EVENT_NONE;
        ev.vertex = -1;
        ev.color = 0;
        ev.other = -1;
        ev.depth = static_cast<int>(stack.size());
        ev.step = stepCount;
        return false;
    }


    if (phase == PHASE_SELECT)
    {
        int v = SelectVertex();

        if (v < 0)
        {
            state = SOLVED;
            Fill(ev, EVENT_SOLVED, -1, 0, -1);
            return true;
        }

        Frame frame = { v, 1, false };
        stack.push_back(frame);
        phase = PHASE_TRY;

        Fill(ev, EVENT_SELECT, v, 0, -1);
        return true;
    }


    Frame& frame = stack.back();
    int v = frame.vertex;


    if (frame.assigned)
    {
        int old = color[v];
        Erase(v);
        frame.assigned = false;

        Fill(ev, EVENT_UNASSIGN, v, old, -1);
        return true;
    }

    if (frame.nextColor > COLORS)
    {
        stack.pop_back();

        if (stack.empty())
        {
            state = FAILED;
            Fill(ev, EVENT_FAILED, v, 0, -1);
        }
        else
        {
            Fill(ev, EVENT_DEADEND, v, 0, -1);
        }

        return true;
    }

    int c = frame.nextColor++;
    int conflict = FindConflict(v, c);

    if (conflict >= 0)
    {
        Fill(ev, EVENT_CONFLICT, v, c, conflict);
        return true;
    }

    Paint(v, c);
    frame.assigned = true;
    phase = PHASE_SELECT;

    Fill(ev, EVENT_ASSIGN, v, c, -1);
    return true;
}

GraphColoringSolver::State GraphColoringSolver::GetState() const
{
    return state;
}

int GraphColoringSolver::GetColor(int vertex) const
{
    if (vertex < 0 || vertex >= VERTICES)
    {
        return -1;
    }

    return color[vertex];
}

bool GraphColoringSolver::IsFixed(int vertex) const
{
    return vertex >= 0 && vertex < VERTICES && fixed[vertex];
}

int GraphColoringSolver::GetStepCount() const
{
    return stepCount;
}

int GraphColoringSolver::GetDepth() const
{
    return static_cast<int>(stack.size());
}
