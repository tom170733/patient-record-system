"""Database: opens the PostgreSQL connection and runs SQL (OOP Task 7).

Errors from PostgreSQL (constraints, triggers, procedures) are turned
into a DatabaseError with a clear message that the window can show.
"""
import os

import psycopg2
import psycopg2.errors
import psycopg2.extras


class DatabaseError(Exception):
    """A friendly error message for the user."""


def load_settings(file_name=".env"):
    """Read the database settings (and password) from the .env file."""
    try:
        with open(file_name, encoding="utf-8") as settings_file:
            for line in settings_file:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip()
    except FileNotFoundError:
        pass


class Database:
    FRIENDLY_MESSAGES = {
        "uq_doctor_slot": "This doctor already has an appointment at that time.",
        "doctors_staff_number_key": "Another doctor already uses that staff number.",
    }

    def __init__(self):
        load_settings()
        self.__connection = None           # private: only this class touches it

    def connect(self):
        try:
            self.__connection = psycopg2.connect(
                host=os.getenv("DB_HOST", "localhost"),
                port=os.getenv("DB_PORT", "5432"),
                dbname=os.getenv("DB_NAME", "patient_records"),
                user=os.getenv("DB_USER", "postgres"),
                password=os.getenv("DB_PASSWORD", ""),
            )
        except psycopg2.OperationalError as error:
            raise DatabaseError(f"Could not connect to PostgreSQL.\n\n{error}") from error
        return self

    def run(self, sql_text, values=None, fetch=None):
        """Run one SQL statement inside a transaction.
        fetch=None: return nothing, "one": one row, "all": every row."""
        if self.__connection is None:
            self.connect()
        try:
            with self.__connection:        # COMMIT if it works, ROLLBACK if it fails
                with self.__connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                    cursor.execute(sql_text, values)
                    if fetch == "one":
                        return cursor.fetchone()
                    if fetch == "all":
                        return cursor.fetchall()
                    return None
        except psycopg2.errors.UniqueViolation as error:
            message = self.FRIENDLY_MESSAGES.get(error.diag.constraint_name,
                                                 "This record already exists.")
            raise DatabaseError(message) from error
        except (psycopg2.errors.ForeignKeyViolation, psycopg2.errors.RestrictViolation) as error:
            raise DatabaseError("This item is still used by other records "
                                "(for example, a doctor with appointments), "
                                "so it cannot be deleted.") from error
        except (psycopg2.errors.CheckViolation, psycopg2.errors.RaiseException) as error:
            raise DatabaseError(error.diag.message_primary) from error
        except psycopg2.Error as error:
            raise DatabaseError(str(error)) from error

    def set_app_user(self, username):
        """Tell PostgreSQL who is logged in, so the audit log records the real
        staff member (used by the audit trigger and the payments table)."""
        self.run("SELECT set_config('app.current_user', %s, false)", [username], fetch="one")

    def close(self):
        if self.__connection is not None:
            self.__connection.close()
            self.__connection = None