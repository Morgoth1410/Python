import math
import pytest
from points import Point
from circles import Circle


def test_init_and_repr():
    c = Circle(1, 2, 3)
    assert c.pt == Point(1, 2)
    assert c.radius == 3
    assert repr(c) == "Circle(1, 2, 3)"
    assert Circle(0, 0, 0).radius == 0
    with pytest.raises(ValueError):
        Circle(1, 2, -1)


def test_eq_and_ne():
    c1 = Circle(1, 2, 3)
    c2 = Circle(1, 2, 3)
    c3 = Circle(1, 2, 4)
    assert c1 == c2
    assert not (c1 == c3)
    assert c1 != c3
    assert not (c1 != c2)
    assert c1 != (1, 2, 3)


def test_area():
    assert Circle(0, 0, 0).area() == pytest.approx(0.0)
    assert Circle(1, 2, 1).area() == pytest.approx(math.pi)
    assert Circle(1, 2, 2).area() == pytest.approx(4 * math.pi)


def test_move():
    c1 = Circle(1, 2, 3)
    c2 = c1.move(-3, 5)
    assert c2 == Circle(-2, 7, 3)
    assert c1 == Circle(1, 2, 3)


def test_cover():
    c_big = Circle(1, 1, 5)
    c_small = Circle(2, 2, 1)
    assert c_big.cover(c_small) == Circle(1, 1, 5)
    assert c_small.cover(c_big) == Circle(1, 1, 5)

    c1 = Circle(0, 0, 1)
    c2 = Circle(0, 5, 2)
    covered = c1.cover(c2)
    assert covered.pt.x == pytest.approx(0.0)
    assert covered.pt.y == pytest.approx(3.0)
    assert covered.radius == pytest.approx(4.0)

    with pytest.raises(ValueError):
        c1.cover((0, 0, 1))


def test_from_points():
    # Okrąg o środku (1, 2) i promieniu 5
    p1 = Point(6, 2)
    p2 = Point(1, 7)
    p3 = Point(-3, 5)

    c_tuple = Circle.from_points((p1, p2, p3))
    assert c_tuple.pt.x == pytest.approx(1.0)
    assert c_tuple.pt.y == pytest.approx(2.0)
    assert c_tuple.radius == pytest.approx(5.0)

    c_list = Circle.from_points([p1, p2, p3])
    assert c_list == c_tuple


def test_from_points_errors():
    p1 = Point(0, 0)
    p2 = Point(1, 1)
    p3 = Point(2, 2)
    with pytest.raises(ValueError):
        Circle.from_points((p1, p2, p3))
    with pytest.raises(ValueError):
        Circle.from_points((p1, p2))
    with pytest.raises(ValueError):
        Circle.from_points({p1, p2, p3})


def test_bounding_box():
    c = Circle(2, 3, 4)
    assert c.top == 7
    assert c.bottom == -1
    assert c.left == -2
    assert c.right == 6
    assert c.width == 8
    assert c.height == 8
    assert c.topleft == Point(-2, 7)
    assert c.bottomleft == Point(-2, -1)
    assert c.topright == Point(6, 7)
    assert c.bottomright == Point(6, -1)


def test_bounding_box_readonly():
    c = Circle(2, 3, 4)
    attrs = (
        "top", "bottom", "left", "right", "width", "height",
        "topleft", "bottomleft", "topright", "bottomright",
    )
    for attr in attrs:
        with pytest.raises(AttributeError):
            setattr(c, attr, 10)