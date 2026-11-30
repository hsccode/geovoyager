import os
import uuid
from pathlib import Path
from abc import ABC, abstractmethod
from fastapi import UploadFile


# 1. 定义“接口”（抽象基类）
class BaseStorage(ABC):
    """所有存储后端（本地、MinIO、阿里云）都必须实现这个接口"""

    @abstractmethod
    async def save(self, file: UploadFile) -> str:
        """保存文件，返回访问路径或 URL"""
        pass

    @abstractmethod
    async def delete(self, path: str) -> None:
        """删除文件"""
        pass


# 2. 实现“本地存储”
class LocalStorage(BaseStorage):
    UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent.parent / "uploads"

    def __init__(self):
        if not self.UPLOAD_DIR.exists():
            self.UPLOAD_DIR.mkdir(parents=True)

    async def save(self, file: UploadFile) -> str:
        ext = Path(file.filename).suffix
        unique_filename = f"{uuid.uuid4().hex}{ext}"
        file_path = self.UPLOAD_DIR / unique_filename

        # 异步读取并写入（生产环境建议用 aiofiles，这里用同步演示）
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        return f"uploads/{unique_filename}"

    async def delete(self, path: str) -> None:
        file_path = Path(__file__).resolve().parent.parent.parent.parent / path
        if file_path.exists():
            file_path.unlink()


# 3. 全局单例（以后换 MinIO，只需要在这里改一行）
storage_client = LocalStorage()