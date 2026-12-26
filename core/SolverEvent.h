#pragma once


enum SolverEventType
{
    EVENT_NONE     = 0,
    EVENT_SELECT   = 1,  
    EVENT_CONFLICT = 2,  
    EVENT_ASSIGN   = 3,  
    EVENT_UNASSIGN = 4,  
    EVENT_DEADEND  = 5,  
    EVENT_SOLVED   = 6,  
    EVENT_FAILED   = 7   
};


struct SolverEvent
{
    int type;    
    int vertex;  
    int color;   
    int other;   
    int depth;  
    int step;    
};
