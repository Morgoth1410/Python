import math
from points import Point


class Circle:
    """Klasa reprezentująca okręgi na płaszczyźnie."""

    def __init__(self, x, y, radius): 
        if radius < 0:
            raise ValueError("Negative radius")
        self.pt = Point(x, y)
        self.radius = radius

    def __repr__(self):      # "Circle(x, y, radius)"
        return f"Circle({self.pt.x}, {self.pt.y}, {self.radius})"

    # Sprawdza czy obiekt to circle
    # i potem czy takie same
    def __eq__(self, other):
        return (isinstance(other, Circle)
                and self.pt == other.pt
                and self.radius == other.radius)

    def __ne__(self, other):
        return not self == other

    def area(self):            # pole powierzchni
        return math.pi * (self.radius ** 2)

    def move(self, x, y):     # przesuniecie o (x, y)
        return Circle(self.pt.x + x, self.pt.y + y, self.radius)

    def cover(self, other):   # najmniejszy okrąg pokrywający oba
        if not isinstance(other, Circle):
            raise ValueError("The argument must be a Circle")
        d = (other.pt - self.pt).length()
        # Okrąg self zawiera się w całości w other
        if d + self.radius <= other.radius:
            return Circle(other.pt.x, other.pt.y, other.radius)
        # Okrąg other zawiera się w całości w self
        elif d + other.radius <= self.radius:
            return Circle(self.pt.x, self.pt.y, self.radius)
        # Okręgi przecinają się lub są rozłączne
        else:
            new_radius = (d + self.radius + other.radius) / 2
            t = (new_radius - self.radius) / d
            new_x = self.pt.x + t * (other.pt.x - self.pt.x)
            new_y = self.pt.y + t * (other.pt.y - self.pt.y)
            return Circle(new_x, new_y, new_radius)


    # Funkcja korzysta ze wzoru do obliczenia 
    # koła na podstawie 3 punktów
    @classmethod
    def from_points(cls, points):
        if not isinstance(points, (list, tuple)):
            raise ValueError("points must be a list or a tuple")
        if len(points) != 3:
            raise ValueError("There must be 3 points")
        if not all(isinstance(p, Point) for p in points):
            raise ValueError("All elements must be Point instances")
        p1, p2, p3 = points
        d = 2 * (p1.x * (p2.y - p3.y)
                 + p2.x * (p3.y - p1.y)
                 + p3.x * (p1.y - p2.y))

        # Gdyby wyznacznik był np 1e-13 to dla 
        # d == 0 byłoby false mimo że punkty 
        # są współliniowe (zaokrąglanie float)
        # lub bardzo blisko wspólnej prostej 
        if math.isclose(d, 0, abs_tol=1e-12): 
            raise ValueError("Points are collinear")
        p1_sq = p1.x ** 2 + p1.y ** 2
        p2_sq = p2.x ** 2 + p2.y ** 2
        p3_sq = p3.x ** 2 + p3.y ** 2
        ux = (p1_sq * (p2.y - p3.y)
              + p2_sq * (p3.y - p1.y)
              + p3_sq * (p1.y - p2.y)) / d
        uy = (p1_sq * (p3.x - p2.x)
              + p2_sq * (p1.x - p3.x)
              + p3_sq * (p2.x - p1.x)) / d
        radius = (p1 - Point(ux, uy)).length()
        return cls(ux, uy, radius)

    @property
    def top(self):
        return self.pt.y + self.radius

    @property
    def left(self):
        return self.pt.x - self.radius

    @property
    def bottom(self):
        return self.pt.y - self.radius

    @property
    def right(self):
        return self.pt.x + self.radius

    @property
    def width(self):
        return self.radius*2

    @property
    def height(self):
        return self.radius*2

    @property
    def topleft(self):
        return Point(self.pt.x - self.radius, self.pt.y + self.radius)

    @property
    def bottomleft(self):
        return Point(self.pt.x - self.radius, self.pt.y - self.radius)

    @property
    def topright(self):
        return Point(self.pt.x + self.radius, self.pt.y + self.radius)

    @property
    def bottomright(self):
        return Point(self.pt.x + self.radius, self.pt.y - self.radius)

    