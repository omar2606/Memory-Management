from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field


@dataclass
class Hole:
    start: int
    size: int

    @property
    def end(self) -> int:
        return self.start + self.size - 1


@dataclass
class Segment:
    name: str
    size: int
    start_address: int = -1

    @property
    def end_address(self) -> int:
        return self.start_address + self.size - 1


@dataclass
class Process:
    process_name: str
    segments: list[Segment] = field(default_factory=list)


class MemoryManager:
    """Business logic for segmented memory allocation."""

    def __init__(self, total_memory: int):
        if total_memory <= 0:
            raise ValueError("Total memory must be greater than zero.")

        self.total_memory = total_memory
        self.holes: list[Hole] = []
        self.allocated_processes: list[Process] = []

    def add_hole(self, start: int, size: int) -> None:
        self._validate_block(start, size, "Hole")
        candidate = Hole(start, size)

        for hole in self.holes:
            if self._blocks_overlap(candidate.start, candidate.end, hole.start, hole.end):
                raise ValueError("Hole overlaps an existing hole.")

        self.holes.append(candidate)
        self.sort_holes()

    def sort_holes(self) -> None:
        self.holes.sort(key=lambda hole: hole.start)

    def first_fit(self, process: Process) -> bool:
        return self._allocate(process, method="first")

    def best_fit(self, process: Process) -> bool:
        return self._allocate(process, method="best")

    def deallocate_process(self, process_name: str) -> bool:
        for process in self.allocated_processes:
            if process.process_name == process_name:
                for segment in process.segments:
                    self.holes.append(Hole(segment.start_address, segment.size))

                self.allocated_processes.remove(process)
                self.merge_holes()
                return True

        return False

    def merge_holes(self) -> None:
        self.sort_holes()
        i = 0

        while i < len(self.holes) - 1:
            current_hole = self.holes[i]
            next_hole = self.holes[i + 1]

            if current_hole.start + current_hole.size == next_hole.start:
                current_hole.size += next_hole.size
                self.holes.pop(i + 1)
            else:
                i += 1

    def memory_blocks(self) -> list[dict[str, int | str]]:
        blocks: list[dict[str, int | str]] = []

        for hole in self.holes:
            blocks.append(
                {
                    "start": hole.start,
                    "end": hole.end,
                    "size": hole.size,
                    "label": "Hole",
                    "kind": "hole",
                    "process": "",
                    "segment": "",
                }
            )

        for process in self.allocated_processes:
            for segment in process.segments:
                blocks.append(
                    {
                        "start": segment.start_address,
                        "end": segment.end_address,
                        "size": segment.size,
                        "label": f"{process.process_name} : {segment.name}",
                        "kind": "segment",
                        "process": process.process_name,
                        "segment": segment.name,
                    }
                )

        blocks.sort(key=lambda block: int(block["start"]))
        return blocks

    def holes_table(self) -> list[tuple[int, int]]:
        return [(hole.start, hole.size) for hole in self.holes]

    def segment_tables(self) -> list[tuple[str, str, int, int]]:
        rows: list[tuple[str, str, int, int]] = []

        for process in self.allocated_processes:
            for segment in process.segments:
                rows.append(
                    (
                        process.process_name,
                        segment.name,
                        segment.start_address,
                        segment.size,
                    )
                )

        return rows

    def used_memory(self) -> int:
        return sum(segment.size for process in self.allocated_processes for segment in process.segments)

    def free_memory(self) -> int:
        return sum(hole.size for hole in self.holes)

    def process_names(self) -> list[str]:
        return [process.process_name for process in self.allocated_processes]

    def has_process(self, process_name: str) -> bool:
        return any(process.process_name == process_name for process in self.allocated_processes)

    def _allocate(self, process: Process, method: str) -> bool:
        self._validate_process(process)
        original_holes = deepcopy(self.holes)

        for segment in process.segments:
            hole = self._select_hole(segment.size, method)

            if hole is None:
                self.holes = original_holes
                for allocated_segment in process.segments:
                    allocated_segment.start_address = -1
                return False

            segment.start_address = hole.start
            hole.start += segment.size
            hole.size -= segment.size

            if hole.size == 0:
                self.holes.remove(hole)

        self.allocated_processes.append(process)
        self.sort_holes()
        return True

    def _select_hole(self, segment_size: int, method: str) -> Hole | None:
        fitting_holes = [hole for hole in self.holes if hole.size >= segment_size]

        if not fitting_holes:
            return None

        if method == "first":
            return fitting_holes[0]

        if method == "best":
            return min(fitting_holes, key=lambda hole: hole.size)

        raise ValueError("Unsupported allocation method.")

    def _validate_process(self, process: Process) -> None:
        if not process.process_name.strip():
            raise ValueError("Process name is required.")

        if self.has_process(process.process_name):
            raise ValueError("A process with this name already exists.")

        if not process.segments:
            raise ValueError("Process must contain at least one segment.")

        seen_names: set[str] = set()

        for segment in process.segments:
            if not segment.name.strip():
                raise ValueError("Every segment must have a name.")
            if segment.name in seen_names:
                raise ValueError("Segment names must be unique inside a process.")
            if segment.size <= 0:
                raise ValueError("Segment sizes must be greater than zero.")
            seen_names.add(segment.name)

    def _validate_block(self, start: int, size: int, label: str) -> None:
        if start < 0:
            raise ValueError(f"{label} start address cannot be negative.")
        if size <= 0:
            raise ValueError(f"{label} size must be greater than zero.")
        if start + size > self.total_memory:
            raise ValueError(f"{label} exceeds the configured memory size.")

    @staticmethod
    def _blocks_overlap(start_a: int, end_a: int, start_b: int, end_b: int) -> bool:
        return start_a <= end_b and start_b <= end_a


def format_holes_table(manager: MemoryManager) -> str:
    lines = ["========== HOLES TABLE ==========", f"{'Start':<15}{'Size':<15}"]
    lines.extend(f"{start:<15}{size:<15}" for start, size in manager.holes_table())
    return "\n".join(lines)


def format_segment_tables(manager: MemoryManager) -> str:
    lines = ["========== SEGMENT TABLES =========="]

    for process in manager.allocated_processes:
        lines.append("")
        lines.append(f"Process: {process.process_name}")
        lines.append(f"{'Segment':<15}{'Base':<15}{'Limit':<15}")

        for segment in process.segments:
            lines.append(f"{segment.name:<15}{segment.start_address:<15}{segment.size:<15}")

    return "\n".join(lines)


def format_memory_layout(manager: MemoryManager) -> str:
    lines = ["========== MEMORY LAYOUT =========="]

    for block in manager.memory_blocks():
        lines.append(f"{block['start']:<5} -> {block['end']:<5} : {block['label']}")

    return "\n".join(lines)
