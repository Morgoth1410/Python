import math 

class Point:
    """Klasa reprezentująca punkty na płaszczyźnie."""

    def __init__(self, x, y):  # konstuktor
        self.x = x
        self.y = y

    def __str__(self):        # zwraca string "(x, y)"
        return f"({self.x}, {self.y})"
    
    def __repr__(self):        # zwraca string "Point(x, y)"
        return f"Point({self.x}, {self.y})"

    def __eq__(self, other):   # obsługa point1 == point2
        return isinstance(other, Point) and self.x == other.x and self.y == other.y

    def __ne__(self, other):        # obsługa point1 != point2
        return not self == other

    # Punkty jako wektory 2D.
    def __add__(self, other): # v1 + v2
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other):# v1 - v2
        return Point(self.x - other.x, self.y - other.y)

    def __mul__(self, other):  # v1 * v2, iloczyn skalarny, zwraca liczbę
        return (self.x * other.x + self.y * other.y)

    def cross(self, other):         # v1 x v2, iloczyn wektorowy 2D, zwraca liczbę
        return self.x * other.y - self.y * other.x

    def length(self):          # długość wektora
        return (math.sqrt(self.x**2 + self.y**2))

    def __hash__(self):
        return hash((self.x, self.y))   # bazujemy na tuple, immutable points

# Kod testujący moduł.

import unittest

class TestPoint(unittest.TestCase): 

    def test_init_and_str(self):
        p = Point(2, -3)
        self.assertEqual(p.x, 2)
        self.assertEqual(p.y, -3)
        self.assertEqual(str(p), "(2, -3)")
        self.assertEqual(repr(p), "Point(2, -3)")

    def test_eq_and_ne(self):
        p1 = Point(1, 2)
        p2 = Point(1, 2)
        p3 = Point(2, 1)
        self.assertTrue(p1 == p2)
        self.assertFalse(p1 == p3)
        self.assertTrue(p1 != p3)
        self.assertFalse(p1 != p2)
        self.assertFalse(p1 == (1, 2))
        self.assertTrue(p1 != "Point(1, 2)")

    def test_add_and_sub(self):
        p1 = Point(3, 4)
        p2 = Point(-1, 2)
        self.assertEqual(p1 + p2, Point(2, 6))
        self.assertEqual(p1 - p2, Point(4, 2))

    def test_mul_and_cross(self):
        p1 = Point(2, 3)
        p2 = Point(4, -5)
        # Iloczyn skalarny: 2*4 + 3*(-5) = 8 - 15 = -7
        self.assertEqual(p1 * p2, -7)
        # Iloczyn wektorowy: 2*(-5) - 3*4 = -10 - 12 = -22
        self.assertEqual(p1.cross(p2), -22)

    def test_length(self):
        p1 = Point(3, 4)
        p2 = Point(0, 0)
        self.assertAlmostEqual(p1.length(), 5.0)
        self.assertAlmostEqual(p2.length(), 0.0)

    def test_hash(self):
        p1 = Point(1, 2)
        p2 = Point(1, 2)
        p3 = Point(2, 1)
        self.assertEqual(hash(p1), hash(p2))
        points_set = {p1, p2, p3}
        self.assertEqual(len(points_set), 2)


if __name__ == "__main__":
    unittest.main()