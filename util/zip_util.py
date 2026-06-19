import os
from typing import Union

import pyzipper


class FolderEncryptor:
    def __init__(self, password: Union[str, bytes], compression_level: int = pyzipper.ZIP_DEFLATED):
        """
        初始化加密压缩器
        :param password: 加密密码（支持字符串或字节串）
        :param compression_level: 压缩模式，默认标准 ZIP_DEFLATED
        """
        # 统一将密码转换为字节型
        self.password = password.encode('utf-8') if isinstance(password, str) else password
        self.compression_level = compression_level
        self.encryption_type = pyzipper.WZ_AES  # 采用强健的 AES 加密

    def zip_directory(self, folder_path: str, output_zip_path: str):
        """
        将指定文件夹压缩并加密为目标 ZIP 文件
        """
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"找不到指定的源文件夹: {folder_path}")

        # 使用 AESZipFile 创建压缩包
        with pyzipper.AESZipFile(
                output_zip_path, 'w',
                compression=self.compression_level,
                encryption=self.encryption_type
        ) as zipf:

            # 设置解压密码
            zipf.setpassword(self.password)

            # 遍历文件夹并写入
            for root, _, files in os.walk(folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    # 计算相对路径，保持目录结构的同时避免带入绝对路径盘符
                    arcname = os.path.relpath(file_path, start=folder_path)
                    zipf.write(file_path, arcname=arcname)

        print(f"成功将文件夹 '{folder_path}' 压缩并加密为 '{output_zip_path}'")


if __name__ == '__main__':
    # 使用示例
    FOLDER_TO_COMPRESS = "src_folder"
    OUTPUT_ZIP = "secure_archive.zip"
    MY_PASSWORD = "Secret_Password_123"

    # 如果没有测试文件夹，本地创建个做演示
    if not os.path.exists(FOLDER_TO_COMPRESS):
        os.makedirs(FOLDER_TO_COMPRESS)
        with open(os.path.join(FOLDER_TO_COMPRESS, "demo.txt"), "w") as f:
            f.write("Hello World")

    # 实例化类并运行
    encryptor = FolderEncryptor(password=MY_PASSWORD)
    encryptor.zip_directory(FOLDER_TO_COMPRESS, OUTPUT_ZIP)
