"""RecordManager: keeps many objects in memory using a DICTIONARY (OOP Task 3).

The dictionary looks like {1: <Patient 1>, 2: <Patient 2>, ...}
so finding, changing or deleting by ID is instant.
"""


class RecordManager:
    def __init__(self, label):
        self.label = label
        self._records = {}                     # dictionary: {id number: object}

    def add(self, record):
        if record.record_id is None:
            raise ValueError("The record needs an ID number before it can be added.")
        if record.record_id in self._records:
            raise KeyError(f"{self.label} {record.record_id} already exists.")
        self._records[record.record_id] = record

    def update(self, record):
        if record.record_id not in self._records:
            raise KeyError(f"{self.label} {record.record_id} was not found.")
        self._records[record.record_id] = record

    def delete(self, record_id):
        return self._records.pop(record_id)

    def get(self, record_id):
        return self._records.get(record_id)

    def replace_all(self, records):
        """Load a fresh list of objects (for example, everything from the database)."""
        self._records = {record.record_id: record for record in records}

    def all_records(self):
        return list(self._records.values())    # a list, in the order they were added

    def search(self, text):
        text = (text or "").lower().strip()
        return [record for record in self._records.values()
                if text in record.summary().lower()]

    def display(self):
        """Polymorphism: summary() runs the right version for each kind of object."""
        return [record.summary() for record in self._records.values()]

    def __len__(self):
        return len(self._records)