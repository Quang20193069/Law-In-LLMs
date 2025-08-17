from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

from core.config import settings
from core.logger_utils import get_logger

logger = get_logger(__file__)


class MongoDatabaseConnector:
    """Singleton class to connect to MongoDB database."""

    _instance: 'MongoDatabaseConnector' = None
    _client: MongoClient | None = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            try:
                cls._client = MongoClient(settings.MONGO_DATABASE_HOST)
                logger.info(
                    f"Connection to database with uri: {settings.MONGO_DATABASE_HOST} successful"
                )
            except ConnectionFailure:
                logger.error(f"Couldn't connect to the database.")
                raise

        return cls._instance

    def get_database(self):
        assert self._client, "Database connection not initialized"

        return self._client[settings.MONGO_DATABASE_NAME]

    def close(self):
        if self._client:
            self._client.close()
            logger.info("Connected to database has been closed.")


connection = MongoDatabaseConnector()