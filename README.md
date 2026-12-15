# Segmented Memory Manager

An operating systems project that simulates segmented memory allocation. You define the memory size and the free holes, add processes made of named segments (code, data, stack and so on), and watch them get placed with First Fit or Best Fit. Deallocating a process returns its segments to the free list, and adjacent holes are merged.

Comes with a Tkinter GUI that draws the memory map, plus a command-line mode.

## Features

- Free hole list with automatic sorting and merging of adjacent holes
- First Fit and Best Fit allocation per segment
- Process deallocation that frees every segment of the process
- Visual memory map showing holes, allocated segments and their addresses
- CLI mode for quick testing

## Project structure

| File | Purpose |
| --- | --- |
| `memory_core.py` | Allocation logic (`MemoryManager`, `Hole`, `Segment`, `Process`) |
| `memory_gui.py` | Tkinter GUI |
| `cli_app.py` | Command-line interface |
| `Memproject.py` | Entry point (starts the GUI, or the CLI with a flag) |
| `Run_Memory_Manager.bat` | Windows launcher |
| `Omar Ashraf Abdelhamid Academic Report.pdf` | Project report |

## Run

Python 3.10 or newer, no extra packages.

```bash
python Memproject.py         # GUI
python Memproject.py --cli   # console version
```

On Windows you can also double-click `Run_Memory_Manager.bat`.
