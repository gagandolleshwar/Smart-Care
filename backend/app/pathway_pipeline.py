import pathway as pw
from .models import Availability, SQLALCHEMY_DATABASE_URL

def run_pathway_pipeline():
    # Define the schema for the availability data
    class AvailabilitySchema(pw.Schema):
        id: int
        doctor_id: int
        start_time: str
        end_time: str
        is_booked: bool

    # Connect to the SQLite database
    rd, = pw.io.sql.read(
        SQLALCHEMY_DATABASE_URL,
        table="availabilities",
        schema=AvailabilitySchema,
        primary_key="id",
        autocommit=True,
    )

    # (For future use) You can add transformations or connect this to other data sources here.
    # For now, we will just print the data to the console.
    pw.io.json.write(rd, "availability_stream.jsonl")

    # Run the pipeline
    pw.run()

if __name__ == "__main__":
    run_pathway_pipeline()
