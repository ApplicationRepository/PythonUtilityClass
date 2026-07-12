import pytest
import pyzipper

# 导入你封装的类
from util.zip_util import FolderEncryptor


@pytest.fixture(autouse=True)
def setup_zip_environment(self, tmp_path):
    """【前置/后置固件】在系统的临时隔离沙盒内初始化多层文件结构，测试后自动物理销毁"""
    # 1. 动态规划路径，将原有的相对路径迁移到 tmp_path 独立沙盒中 (Path 对象)
    self.src_folder = tmp_path / "test_folder"
    self.sub_folder = self.src_folder / "nested_dir"
    self.output_zip = tmp_path / "output.zip"
    self.extract_dir = tmp_path / "extracted"

    # 创建测试目录层级
    self.sub_folder.mkdir(parents=True, exist_ok=True)

    # 2. 写入测试用的保密文本数据
    self.file1_content = "这是核心保密数据一"
    self.file2_content = "这是子文件夹内的保密数据二"

    (self.src_folder / "file1.txt").write_text(self.file1_content, encoding="utf-8")
    (self.sub_folder / "file2.txt").write_text(self.file2_content, encoding="utf-8")

    # 3. 移交控制权给具体的测试方法
    yield

    # 4. TearDown 后置清理：tmp_path 会由 pytest 框架自动进行目录级别的底层清空


def test_successful_zip_and_unzip(self):
    """测试场景 A：使用正确密码加密压缩后，用正确密码能否成功完整解压并还原内容"""
    password = "Correct_Password"

    # 1. 执行加密压缩 (将 Path 对象转换为标准字符串路径)
    encryptor = FolderEncryptor(password=password)
    encryptor.zip_directory(str(self.src_folder), str(self.output_zip))

    # 断言 1：压缩包必须在磁盘上成功落地
    assert self.output_zip.exists() is True

    # 2. 模拟前端/下游，尝试使用 pyzipper 读取并解压它，验证密码有效性
    with pyzipper.AESZipFile(str(self.output_zip)) as zf:
        zf.setpassword(password.encode("utf-8"))
        zf.extractall(path=str(self.extract_dir))

    # 断言 2：检查解压出的多层文件结构是否完好，且内容无损
    file1_path = self.extract_dir / "file1.txt"
    file2_path = self.extract_dir / "nested_dir" / "file2.txt"

    assert file1_path.exists() is True
    assert file2_path.exists() is True
    assert file1_path.read_text(encoding="utf-8") == self.file1_content


def test_unzip_with_wrong_password_fails(self):
    """测试场景 B：尝试使用错误的密码解压加密文件，应当触发并捕获 RuntimeError"""
    correct_password = "Right_Password"
    wrong_password = "Wrong_Password"

    # 执行正常压缩
    encryptor = FolderEncryptor(password=correct_password)
    encryptor.zip_directory(str(self.src_folder), str(self.output_zip))

    # 试图用错误密码解压，断言是否准确触发密码校验失败的异常
    with pytest.raises(RuntimeError):
        with pyzipper.AESZipFile(str(self.output_zip)) as zf:
            zf.setpassword(wrong_password.encode("utf-8"))
            # 尝试读取内部文件触发密码鉴权
            zf.read("file1.txt")


def test_non_existent_folder_raises_error(self):
    """测试场景 C：当传入一个完全不存在的文件夹路径时，工具类应当保护并抛出 FileNotFoundError"""
    encryptor = FolderEncryptor(password="any_password")

    # 断言非法的源目录引发标准异常
    with pytest.raises(FileNotFoundError):
        encryptor.zip_directory("non_existent_path_abc_123", str(self.output_zip))
