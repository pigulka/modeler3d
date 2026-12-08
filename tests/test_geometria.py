"""Kontrola samego detektora - bez niej "0 samoprzecięć" niczego nie dowodzi."""
import trimesh
from helpers import self_intersections


def test_detektor_samoprzeciec():
    a = trimesh.creation.box([10, 10, 10])
    b = a.copy()
    b.apply_translation([5, 5, 5])
    assert self_intersections(a) == 0
    assert self_intersections(trimesh.util.concatenate([a, b])) > 0
