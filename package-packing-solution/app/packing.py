from dataclasses import dataclass, field
from itertools import permutations
from .boxes import BOX_TYPES, BoxType
from .models import Package

EPSILON = 1e-9

@dataclass
class PlacedPackage:
    package_id: int
    x: float
    y: float
    z: float
    width: float
    height: float
    length: float

@dataclass
class PackedBox:
    box_type: BoxType
    packages: list[PlacedPackage] = field(default_factory=list)
    total_weight: float = 0.0

    def _overlaps(self, candidate: PlacedPackage) -> bool:
        for item in self.packages:
            separated = (
                candidate.x + candidate.width <= item.x + EPSILON
                or item.x + item.width <= candidate.x + EPSILON
                or candidate.y + candidate.height <= item.y + EPSILON
                or item.y + item.height <= candidate.y + EPSILON
                or candidate.z + candidate.length <= item.z + EPSILON
                or item.z + item.length <= candidate.z + EPSILON
            )
            if not separated:
                return True
        return False

    def try_place(self, package: Package) -> PlacedPackage | None:
        if self.total_weight + package.weight > self.box_type.max_weight + EPSILON:
            return None

        orientations = sorted(set(permutations(
            (package.width, package.height, package.length)
        )), reverse=True)

        points = {(0.0, 0.0, 0.0)}
        for item in self.packages:
            points.add((item.x + item.width, item.y, item.z))
            points.add((item.x, item.y + item.height, item.z))
            points.add((item.x, item.y, item.z + item.length))

        for x, y, z in sorted(points, key=lambda p: (p[2], p[1], p[0])):
            for width, height, length in orientations:
                if (x + width > self.box_type.width + EPSILON
                    or y + height > self.box_type.height + EPSILON
                    or z + length > self.box_type.length + EPSILON):
                    continue
                placed = PlacedPackage(
                    package_id=package.id, x=x, y=y, z=z,
                    width=width, height=height, length=length
                )
                if not self._overlaps(placed):
                    self.packages.append(placed)
                    self.total_weight += package.weight
                    return placed
        return None

def _smallest_box_for(package: Package) -> BoxType:
    fitting = [
        box for box in BOX_TYPES
        if package.weight <= box.max_weight
        and any(
            dims[0] <= box.width and dims[1] <= box.height and dims[2] <= box.length
            for dims in set(permutations((package.width, package.height, package.length)))
        )
    ]
    if not fitting:
        raise ValueError(f"Package {package.id} cannot fit in any available box")
    return min(fitting, key=lambda box: (box.volume, box.name))

def calculate_packing(packages: list[Package]) -> dict:
    if not packages:
        return {"boxes_required": 0, "box_assignments": []}


    for package in packages:
        _smallest_box_for(package)

    ordered = sorted(
        packages,
        key=lambda p: p.width * p.height * p.length,
        reverse=True
    )
    bins: list[PackedBox] = []

    for package in ordered:
        placed = False
        for packed_box in bins:
            if packed_box.try_place(package) is not None:
                placed = True
                break
        if not placed:
            box_type = _smallest_box_for(package)
            new_box = PackedBox(box_type)
            if new_box.try_place(package) is None:
                # Defensive guard: should be impossible after the pre-check.
                raise ValueError(f"Package {package.id} cannot be placed")
            bins.append(new_box)

    assignments = []
    for index, packed_box in enumerate(bins, start=1):
        assignments.append({
            "box_number": index,
            "box_type": packed_box.box_type.name,
            "package_ids": [p.package_id for p in packed_box.packages],
            "total_weight": packed_box.total_weight,
            "placements": [
                {
                    "package_id": p.package_id,
                    "position": {"x": p.x, "y": p.y, "z": p.z},
                    "dimensions": {
                        "width": p.width, "height": p.height, "length": p.length
                    }
                }
                for p in packed_box.packages
            ]
        })
    return {"boxes_required": len(bins), "box_assignments": assignments}
