from functools import wraps
from typing import Callable, Optional, Set


class ComputedProperty:
    
    def __init__(self, func: Callable, depends_on: Optional[Set[str]] = None,
                 fset: Optional[Callable] = None, fdel: Optional[Callable] = None):
        
        self.func = func
        self.fset = fset
        self.fdel = fdel
        self.depends_on = depends_on or set()
        self.attr_name = f"_cached_{func.__name__}"
        self.cache_valid_name = f"_cache_valid_{func.__name__}"
        # copy function metadata (name, docstring) onto this descriptor object
        wraps(func)(self)

    def __set_name__(self, owner, name):
        self.name = name

        original_setter = owner.__setattr__

        def new_setattr(instance, attr_name, value):

            if hasattr(instance, self.cache_valid_name) and attr_name in self.depends_on:
                setattr(instance, self.cache_valid_name, False)

            original_setter(instance, attr_name, value)

        owner.__setattr__ = new_setattr

    def __get__(self, instance, owner):
        if instance is None:
            return self
        
        # check cached validity flag
        cache_valid = getattr(instance, self.cache_valid_name, False)

        # compute and cache the value on first access or after invalidation
        if not cache_valid:
            value = self.func(instance)
            setattr(instance, self.attr_name, value)
            setattr(instance, self.cache_valid_name, True)
            return value

        return getattr(instance, self.attr_name)
    
    def __set__(self, instance, value):
        if self.fset is None:
            raise AttributeError(f"Can't set attribute {self.name}")

        setattr(instance, self.cache_valid_name, False)
        self.fset(instance, value)

    def __delete__(self, instance):
        if self.fdel is None:
            raise AttributeError(f"Can't delete attribute {self.name}")

        setattr(instance, self.cache_valid_name, False)
        self.fdel(instance)
    
    def setter(self, fset: Callable) -> 'ComputedProperty':
        # return a new descriptor that includes a setter callable
        return type(self)(self.func, self.depends_on, fset, self.fdel)
    
    def deleter(self, fdel: Callable) -> 'ComputedProperty':
        # return a new descriptor that includes a deleter callable
        return type(self)(self.func, self.depends_on, self.fset, fdel)
    

# Decorator
def computed_property(*depends_on):

    def decorator(func: Callable) -> 'ComputedProperty':
        return ComputedProperty(func, set(depends_on))

    return decorator


if __name__ == "__main__":

    from math import sqrt
    
    class Vector:
        def __init__(self, x: float, y: float, z: float, color = None):
            self.x, self.y, self.z = x, y, z
            self.color = color
    
        @computed_property('x', 'y', 'z')
        def magnitude(self) -> float:
            print("Computing magnitude")
            return sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)
        
    
    class Circle:
        def __init__(self, radius = 1):
            self.radius = radius
    
        @computed_property('radius', 'area')
        def diameter(self):
            """Circle diameter from radius"""
            print('computing diameter')
            return self.radius * 2
    
    v = Vector(9, 2, 6)
    
    circle = Circle()
    circle.diameter
    
    print(help(Circle))
    
    class Circle2:
        def __init__(self, radius = 1):
            self.radius = radius
    
        @computed_property('radius')
        def diameter(self):
            return self.radius * 2
        
        @diameter.setter
        def diameter(self, diameter):
            self.radius = diameter / 2
    
        @diameter.deleter
        def diameter(self):
            self.radius = 0
    
    circle = Circle2()
    print(circle.diameter)
    
    circle.diameter = 3
    print(circle.radius)
    
    del circle.diameter
    print(circle.radius)

