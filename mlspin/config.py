import os


class Config:
    SERVICE_BUS_CONNECTION_STRING = os.getenv("SERVICE_BUS_CONNECTION_STRING")
    SERVICE_BUS_QUEUE_NAME = os.getenv("SERVICE_BUS_QUEUE_NAME")


# Load environment variables from a .env file if needed
from dotenv import load_dotenv

load_dotenv()
