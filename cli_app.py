from __future__ import annotations

from memory_core import (
    MemoryManager,
    Process,
    Segment,
    format_holes_table,
    format_memory_layout,
    format_segment_tables,
)


def run_cli() -> None:
    total_memory = int(input("Enter total memory size: "))
    manager = MemoryManager(total_memory)

    number_of_holes = int(input("\nEnter number of holes: "))

    for i in range(number_of_holes):
        print(f"\nHole {i + 1}")
        start = int(input("Enter starting address: "))
        size = int(input("Enter hole size: "))
        manager.add_hole(start, size)

    while True:
        print("\n===================================")
        print("1. Add Process")
        print("2. Deallocate Process")
        print("3. Display Memory Layout")
        print("4. Display Segment Tables")
        print("5. Display Holes Table")
        print("6. Exit")
        print("===================================")

        choice = int(input("Enter your choice: "))

        if choice == 1:
            process_name = input("\nEnter process name: ")
            process = Process(process_name)
            number_of_segments = int(input("Enter number of segments: "))

            for i in range(number_of_segments):
                print(f"\nSegment {i + 1}")
                segment_name = input("Enter segment name: ")
                segment_size = int(input("Enter segment size: "))
                process.segments.append(Segment(segment_name, segment_size))

            print("\nChoose Allocation Method")
            print("1. First Fit")
            print("2. Best Fit")
            method = int(input("Enter choice: "))

            if method == 1:
                allocated = manager.first_fit(process)
            elif method == 2:
                allocated = manager.best_fit(process)
            else:
                print("Invalid allocation method.")
                continue

            if allocated:
                print("\n===================================")
                print(f"Process {process.process_name} allocated successfully.")
                print("===================================")
            else:
                print("\n===================================")
                print(f"Process {process.process_name} cannot be allocated.")
                print("===================================")

        elif choice == 2:
            process_name = input("\nEnter process name to deallocate: ")
            if manager.deallocate_process(process_name):
                print("\n===================================")
                print(f"Process {process_name} deallocated successfully.")
                print("===================================")
            else:
                print("\nProcess not found.")

        elif choice == 3:
            print()
            print(format_memory_layout(manager))

        elif choice == 4:
            print()
            print(format_segment_tables(manager))

        elif choice == 5:
            print()
            print(format_holes_table(manager))

        elif choice == 6:
            print("\nProgram terminated.")
            break

        else:
            print("\nInvalid choice.")
