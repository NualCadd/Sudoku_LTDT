@echo off
REM Build build\sudoku.dll (chay trong MSYS2 UCRT64 hoac khi g++ da co trong PATH)
if not exist build mkdir build

g++ -std=c++17 -O2 -shared -o build\sudoku.dll ^
    api\SudokuAPI.cpp ^
    core\SudokuBoard.cpp ^
    core\SudokuGraph.cpp ^
    core\GraphColoringSolver.cpp

if errorlevel 1 (
    echo BUILD FAILED
    exit /b 1
)

echo BUILD OK: build\sudoku.dll
