"""Abstract base class shared by every record in the clinic.

OOP concepts: abstract base class (ABC), abstract methods,
encapsulation with @property, class method.
"""
from abc import ABC, abstractmethod


class Entity(ABC):
    """Anything that is stored in the database and has an ID number."""

    def __init_subclass__(cls, **keyword_arguments):
        super().__init_subclass__(**keyword_arguments)
        cls._objects_created = 0          # every child class gets its own counter

    def __init__(self, record_id=None, **keyword_arguments):
        super().__init__(**keyword_arguments)
        self._record_id = None
        self.record_id = record_id
        type(self)._objects_created += 1

    @property
    def record_id(self):
        return self._record_id

    @record_id.setter
    def record_id(self, value):
        if value is not None and int(value) <= 0:
            raise ValueError("ID must be a positive number.")
        self._record_id = int(value) if value is not None else None

    @classmethod
    def objects_created(cls):
        """Class method: how many objects of this class were created."""
        return cls._objects_created

    @abstractmethod
    def validate(self):
        """Every child class must check its own data."""

    @abstractmethod
    def to_dictionary(self):
        """Every child class must turn its data into a dictionary for the database."""

    @abstractmethod
    def summary(self):
        """Every child class must describe itself in one line (polymorphism)."""

    def __str__(self):
        return self.summary()