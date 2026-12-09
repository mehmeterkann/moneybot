from functools import lru_cache
from urllib.parse import quote_plus

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
	
	model_config = SettingsConfigDict(env_file=".env" , extra="ignore")
	postgres_user : str
	postgres_password: SecretStr
	postgres_db: str
	postgres_host: str = "localhost"
	postgres_port: int = 5432

	@property
	def database_url(self) -> str:
		pw = quote_plus(self.postgres_password.get_secret_value())
		return (
			f"postgresql+asyncpg://{self.postgres_user}:{pw}"
			f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
			)


@lru_cache
def get_settings() -> Settings:
	return Settings()
