from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "Image Classification CV Service"
    SERVICE_VERSION: str = "1.0.0"
    SERVICE_PORT: int = 8001
    MODEL_PATH: str = "models/classifier.pkl"
    IMAGE_SIZE: int = 64   # resize all images to 64x64

    class Config:
        env_file = ".env"


settings = Settings()
