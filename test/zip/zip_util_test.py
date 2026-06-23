import os
import shutil

import pytest
import pyzipper

from util.zip_util import FolderEncryptor  # 导入封装的类

# ==============================================================================
# 1. 定义 Fixture（测试沙盒环境搭建与清理）
# ==============================================================================


@pytest.fixture
def set_env():
    """动态创建测试用的源文件夹和文件，并在测试结束后清理产生的垃圾文件"""
    base_dir = "test_sandbox"
    src_folder = os.path.join(base_dir, "test_folder")
    sub_folder = os.path.join(src_folder, "nested_dir")
    output_zip = os.path.join(base_dir, "output.zip")
    extract_dir = os.path.join(base_dir, "extracted")
    print(f"base_dir: {base_dir}")
    print(f"src_folder: {src_folder}")
    print(f"sub_folder: {sub_folder}")
    print(f"output_zip: {output_zip}")
    print(f"extract_dir: {extract_dir}")

    # 创建测试目录结构
    os.makedirs(sub_folder, exist_ok=True)

    # 在目录中写入一些测试文本
    with open(os.path.join(src_folder, "file1.txt"), "w", encoding="utf-8") as f:
        f.write("这是核心保密数据一")
    with open(os.path.join(sub_folder, "file2.txt"), "w", encoding="utf-8") as f:
        f.write("这是子文件夹内的保密数据二")

    # 将路径传递给测试用例
    yield src_folder, output_zip, extract_dir

    # 后置清理：递归删除整个沙盒测试目录
    if os.path.exists(base_dir):
        shutil.rmtree(base_dir)


# ==============================================================================
# 2. 编写测试用例
# ==============================================================================
def test_successful_zip_and_unzip(set_env):
    """测试用例 1：使用正确密码加密压缩后，用正确密码能否成功完整解压"""
    src_folder, output_zip, extract_dir = set_env
    password = "Correct_Password"

    # 1. 执行加密压缩
    encryptor = FolderEncryptor(password=password)
    encryptor.zip_directory(src_folder, output_zip)

    # 断言 1：压缩包成功在磁盘上生成
    assert os.path.exists(output_zip) is True

    # 2. 尝试使用 pyzipper 读取并解压它，验证密码有效性
    with pyzipper.AESZipFile(output_zip) as zf:
        zf.setpassword(password.encode("utf-8"))
        zf.extractall(path=extract_dir)

    # 断言 2：检查解压出的文件结构和内容是否和源文件一致
    file1_path = os.path.join(extract_dir, "file1.txt")
    file2_path = os.path.join(extract_dir, "nested_dir", "file2.txt")

    assert os.path.exists(file1_path) is True
    assert os.path.exists(file2_path) is True

    with open(file1_path, "r", encoding="utf-8") as f:
        assert f.read() == "这是核心保密数据一"


def test_unzip_with_wrong_password_fails(set_env):
    """测试用例 2：尝试使用错误的密码解压，应当抛出 RuntimeError（密码错误异常）"""
    src_folder, output_zip, extract_dir = set_env
    correct_password = "Right_Password"
    wrong_password = "Wrong_Password"

    # 压缩
    encryptor = FolderEncryptor(password=correct_password)
    encryptor.zip_directory(src_folder, output_zip)

    # 试图用错误密码解压，断言是否触发 RuntimeError 异常
    with pytest.raises(RuntimeError):
        with pyzipper.AESZipFile(output_zip) as zf:
            zf.setpassword(wrong_password.encode("utf-8"))
            # 尝试读取加密文件内容，密码错误时这里会抛出异常
            zf.read("file1.txt")


def test_non_existent_folder_raises_error(set_env):
    """测试用例 3：如果传入一个不存在的文件夹路径，应当抛出 FileNotFoundError"""
    _, output_zip, _ = set_env
    encryptor = FolderEncryptor(password="any_password")

    # 断言错误路径引发异常
    with pytest.raises(FileNotFoundError):
        encryptor.zip_directory("non_existent_path_abc", output_zip)
