import random
from pathlib import Path

import pandas as pd
from faker import Faker
from sqlalchemy import create_engine, inspect

# 1. 设置最大显示列数：None 表示全部显示，不再有列之间的 ...
pd.set_option('display.max_columns', None)

# 2. 设置最大显示行数：可以设为一个大数字（如 1000），防止行被 ... 截断
pd.set_option('display.max_rows', 1000)

# 3. 设置显示的整体总宽度：设为 None 表示自动自适应，避免多列时换行错位
pd.set_option('display.width', None)

# 4. 设置单列单元格的最大字符宽度：设为 None 防止超长文本（如地址、链接）被截断
pd.set_option('display.max_colwidth', None)
print('\n')


class UserDataSimulator:
    """工业级测试用户数据模拟生成器"""

    def __init__(self, locale: str = "zh_CN"):
        """
        初始化模拟器
        :param locale: 语言区域，默认 'zh_CN' 生成符合中国大陆习惯的姓名、电话、地址
        """
        self.fake = Faker(locale)
        # 显式激活某些模块的内部组件，提升长文本生成稳定性
        Faker.seed(random.randint(1, 100000))

    def generate_users(self, count: int = 1000) -> pd.DataFrame:
        """
        在内存中高速生成指定数量的用户数据集
        :param count: 生成的数据条数
        :return: 包含完整用户数据的 Pandas DataFrame
        """
        print(f"🧬 开始在内存中模拟生成 {count} 条逼真的用户信息...")

        user_list = []
        for i in range(1, count + 1):
            # 动态构建单个用户的完整画像
            user_profile = {
                "用户ID": f"user_{2026}{i:05d}",  # 动态生成带前缀的自增ID
                "姓名": self.fake.name(),
                "性别": random.choice(["男", "女"]),
                "手机号": self.fake.phone_number(),
                "电子邮箱": self.fake.email(),
                "身份证号": self.fake.ssn(),  # 自动生成符合18位校验码的中国身份证号
                "注册日期": self.fake.date_between(start_date="-3y", end_date="today").strftime("%Y-%m-%d"),
                "所属城市": self.fake.city(),
                "详细地址": self.fake.address().replace("\n", " "),  # 清洗掉换行符
                "公司名称": self.fake.company(),
                "账户余额(元)": round(random.uniform(10.0, 50000.0), 2),  # 模拟浮点数金额
                "用户状态": random.choice(["活跃", "锁定", "注销"])
            }
            user_list.append(user_profile)

        # 一口气转换为连续内存架构的 DataFrame
        return pd.DataFrame(user_list)

    def export_to_excel(self, df: pd.DataFrame, output_path: str | Path) -> str:
        """
        将 DataFrame 数据批量无损刷入本地 Excel 文件中
        """
        out_path = Path(output_path).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        print(f"💾 正在将数据安全灌入物理文件: {out_path.name} ...")

        # 使用 openpyxl 引擎一次性横向写入，避开传统的循环写入
        df.to_excel(out_path, index=False, engine="openpyxl")

        print(f"🎉 成功！Excel 数据落地完成。总行数: {len(df)} 行。\n")
        return str(out_path)


def test_write_excel():
    # 实战调用演示
    simulator = UserDataSimulator()

    # 1. 模拟生成 1000 条数据
    df_users = simulator.generate_users(count=1000)

    df = df_users.rename(columns=str.strip).rename(columns={
        "用户ID": "user_id",
        "姓名": "username",
        "性别": "gender",
        "手机号": "phone_number",
        "电子邮箱": "email",
        "身份证号": "resident_id_number",
        "注册日期": "register_date",
        "所属城市": "city",
        "详细地址": "address",
        "公司名称": "company",
        "账户余额(元)": "account_balance",
        "用户状态": "user_status"
    })
    engine = create_engine('mysql+pymysql://root:mysql_rTSDr7@47.76.76.98:8306/test?charset=utf8mb4')
    inspector = inspect(engine)
    db_columns = [col['name'] for col in inspector.get_columns('user_info')]
    df = df[df.columns.intersection(db_columns)]
    # 3. 使用 to_sql 写入数据库
    df.to_sql(name='user_info', con=engine, if_exists='append', index=False, chunksize=1000)
