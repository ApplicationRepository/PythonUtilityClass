import re
import secrets
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl.utils import get_column_letter


class ExcelDynamicData:
    """动态 Excel 模拟数据生成器：支持自定义或自动起点日期，支持非日期列数量随机，后续日期列基于 Excel 公式递增"""

    def __init__(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        num_rows: int = 10,
        output_file_name: str = "dynamic_data.xlsx",
        output_dir: str | Path | None = None,
        format: str = "%Y-%m-%d",
    ):
        """
        :param start_date: 数据的起始日期（格式: "YYYY-MM-dd"）。如果不指定，默认为当天日期
        :param end_date: 终止日期
        :param num_rows: 生成的行数
        :param output_file_name: 文件名
        :param output_dir: 自定义输出目录
        """

        # ➡️ 智能解析起始日期
        if start_date is None:
            self.start_date_str = datetime.now().strftime(format=format)
        else:
            # 规整化入参格式（防止传入带空格或时间戳尾巴的字符串）
            self.start_date_str = pd.to_datetime(start_date).strftime(format=format)

        if end_date is None:
            self.end_date_str = datetime.now().strftime(format=format)
        else:
            # 规整化入参格式（防止传入带空格或时间戳尾巴的字符串）
            self.end_date_str = pd.to_datetime(end_date).strftime(format=format)

        self.num_rows = num_rows
        self.output_file_name = output_file_name

        # 安全路径拦截
        if self.start_date_str > self.end_date_str:
            raise ValueError(
                f"❌ 逻辑错误：起始日期 {self.start_date_str} 不能晚于终止日期 {self.end_date_str}！"
            )

        # 确定最终输出的规范绝对路径
        base_dir = Path(output_dir) if output_dir else Path(".")
        self.final_output_path = (base_dir / self.output_file_name).resolve()

        # 基于动态起点与终点计算日历天数范围
        self.date_range = pd.date_range(
            start=self.start_date_str, end=self.end_date_str
        )
        self.num_date_cols = len(self.date_range)

        # 随机决定非日期基础列的数量
        self.num_base_cols = secrets.choice(range(5, 10))

    def _generate_random_dimensions(self) -> pd.DataFrame:
        pools = [
            ["华东", "华北", "华南", "西部", "中部"],
            ["正常", "加急", "延期", "已完成"],
            ["线上渠道", "线下门店", "大客户直销", "分销商"],
            ["A级别", "B级别", "C级别"],
        ]
        base_data = {}
        # 动态生成剩下的非日期列
        for col_idx in range(1, self.num_base_cols + 1):
            col_name = f"维度_{col_idx:02d}"
            col_type = secrets.choice(["text", "int", "float"])

            if col_type == "text":
                chosen_pool = secrets.choice(pools)
                base_data[col_name] = [
                    secrets.choice(chosen_pool) for _ in range(self.num_rows)
                ]
            elif col_type == "int":
                base_data[col_name] = np.random.randint(
                    low=100, high=10000, size=self.num_rows
                )
            else:
                base_data[col_name] = np.round(
                    a=np.random.uniform(low=1.0, high=5.0, size=self.num_rows),
                    decimals=2,
                )

        return pd.DataFrame(base_data)

    def _build_formula_headers(self) -> list[str]:
        """【私有方法】基于动态的基础列数，精准计算后面日期公式所在的 Excel 字母列"""
        headers = []
        # 第一个日期应当放在第 (num_base_cols + 1) 列
        first_date_col_idx = self.num_base_cols + 1

        # 第一个日期填入确定的起始日期文本
        headers.append(self.start_date_str)

        # 从第二个日期开始，每一个都是 =前一列1+1
        for col_idx in range(
            first_date_col_idx + 1, first_date_col_idx + self.num_date_cols
        ):
            prev_letter = get_column_letter(col_idx - 1)
            formula = f"={prev_letter}1+1"
            headers.append(formula)

        return headers

    def write_table(self):
        """【主入口】生成带有公式的随机多维度宽表"""
        print("🚀 开始生成动态宽表...")
        print(f"📅 起始日期: {self.start_date_str} ➡️ 终止日期: {self.end_date_str}")
        print(f"📐 智能锁定的非日期基础列数: {self.num_base_cols} 列")
        print(f"📅 规划的横向日期列数: {self.num_date_cols} 列 (共 {self.num_rows} 行)")

        # 1. 组装基础维度与日期公式表头
        df_base = self._generate_random_dimensions()
        formula_headers = self._build_formula_headers()

        # 2. 生成日期格子的模拟随机数值
        date_matrix = np.random.randint(
            10, 1001, size=(self.num_rows, self.num_date_cols)
        )
        df_date = pd.DataFrame(date_matrix, columns=formula_headers)

        # 3. 横向拼接
        final_df = pd.concat([df_base, df_date], axis=1)
        self.final_output_path.parent.mkdir(parents=True, exist_ok=True)

        # 4. 写入 Excel 并通过 openpyxl 强行激活公式
        with pd.ExcelWriter(self.final_output_path, engine="openpyxl") as writer:
            final_df.to_excel(writer, index=False, sheet_name="Sheet1")

            worksheet = writer.sheets["Sheet1"]
            start_idx = self.num_base_cols + 1

            for col_idx in range(start_idx, start_idx + self.num_date_cols):
                cell = worksheet.cell(row=1, column=col_idx)

                # 检查并激活公式识别机制
                if str(cell.value).startswith("="):
                    cell.value = str(cell.value)

                cell.number_format = "YYYY-MM-dd"

        print(f"🎉 宽表成功落地！绝对路径: {self.final_output_path}")


class ExcelTablePivoter:
    """终极通用 Excel 双向转换器：完美解决 Python 写入公式沦为 Unnamed 表头的终极天坑"""

    def __init__(self, date_pattern: str = r"^\d{4}-\d{2}-\d{2}$"):
        self.date_regex = re.compile(date_pattern)

    def wide_to_long(
        self,
        input_file: str | Path,
        output_file: str | Path,
        var_name: str = "日期",
        value_name: str = "数值",
        format: str = "%Y-%m-%d",
    ):
        """【宽表 ➡️ 长表】地毯式无死角兼容版：利用物理列位置强制递增，彻底根治 Unnamed 痛点"""
        in_path, out_path = Path(input_file).resolve(), Path(output_file).resolve()

        # 1. 正常读取
        df_wide = pd.read_excel(in_path, engine="openpyxl")

        # 2. 物理定位法：先找出哪一列是“真正的第一个规范字符串日期”
        first_date_idx = None
        first_date_value = None
        date_pattern = re.compile(r"^\d{4}-\d{2}-\d{2}")

        for idx, col in enumerate(df_wide.columns):
            col_str = str(col).strip()
            if date_pattern.match(col_str):
                first_date_idx = idx
                # 转换为 pandas 时间戳，方便后面做加减法
                first_date_value = pd.to_datetime(col_str[:10])
                break

        if first_date_idx is None:
            raise ValueError(
                "❌ 矩阵崩溃！在你的 Excel 表头里连‘第一个文本日期’都没找到，请检查数据！"
            )

        print(
            f"🎯 物理定位成功！第一个日期在第 {first_date_idx + 1} 列，"
            f"日期为: {first_date_value.strftime(format)}"
        )

        # ➡️ 3. 【核心大招】管你后面读出来是 Unnamed 还是公式，在内存里一律根据物理位移强制用正确日期覆盖！
        new_columns = list(df_wide.columns)
        # 从第一个日期列往后的所有列，全部强制刷成递增的日期文本
        for idx in range(first_date_idx, len(new_columns)):
            days_offset = idx - first_date_idx
            target_date = first_date_value + pd.Timedelta(days=days_offset)
            new_columns[idx] = target_date.strftime(format)

        # 将绝对正确、清爽的日期表头强行覆写回 DataFrame
        df_wide.columns = new_columns

        # 4. 精准划分阵营
        value_vars = new_columns[first_date_idx:]
        id_vars = new_columns[:first_date_idx]

        print(
            f"🧹 [宽转长] 物理对齐完成！固定维度: {len(id_vars)} 列 | 动态日期: {len(value_vars)} 列"
        )

        # 5. 矩阵熔解压扁
        df_long = pd.melt(
            df_wide,
            id_vars=id_vars,
            value_vars=value_vars,
            var_name=var_name,
            value_name=value_name,
        )

        # 稳定排序
        sort_key = "序号" if "序号" in id_vars else id_vars[0]
        df_long = df_long.sort_values(by=[sort_key, var_name]).reset_index(drop=True)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        df_long.to_excel(out_path, index=False, engine="openpyxl")
        print(f"🎉 长表爆发式导出成功！总行数: {len(df_long)} 行")

    def long_to_wide(
        self,
        input_file: str | Path,
        output_file: str | Path,
        pivot_column: str = "日期",
        value_column: str = "数值",
    ):
        """【长表 ➡️ 宽表】完全通用高性能版：彻底废除‘序号’硬编码，动态支持任意复合物理维度"""
        in_path, out_path = Path(input_file).resolve(), Path(output_file).resolve()
        df_long = pd.read_excel(in_path, engine="openpyxl")

        # 1. 动态嗅探所有的物理静态维度列（除去透视列和数值列剩下的全部列）
        index_cols = [
            col for col in df_long.columns if col not in [pivot_column, value_column]
        ]

        if not index_cols:
            raise ValueError(
                f"❌ 长表结构错误：除去 '{pivot_column}' 和 '{value_column}' 外，未找到任何物理维度列！"
            )

        print(f"📐 [长转宽] 自动捕获联合静态维度: {index_cols}")

        # 2. 静态框架分离去重：基于全部静态维度进行联合去重，并保持原有维度的相对物理顺序
        df_dimensions = df_long[index_cols].drop_duplicates().reset_index(drop=True)

        # 3. 纯净多维透视展开：将所有静态维度列共同作为 pivot 的 index
        df_matrix = (
            df_long[index_cols + [pivot_column, value_column]]
            .pivot(index=index_cols, columns=pivot_column, values=value_column)
            .reset_index()
        )
        # 清除透视带来的表头级别名称干扰
        df_matrix.columns.name = None

        # 4. 提取纯矩阵数据（切掉左侧的静态维度列），防止 concat 产生冗余列
        df_matrix_clean = df_matrix.drop(columns=index_cols)

        # 5. 官方推荐的一次性横向合并（高性能连续内存分配）
        df_wide = pd.concat([df_dimensions, df_matrix_clean], axis=1)

        # 6. 安全落地
        out_path.parent.mkdir(parents=True, exist_ok=True)
        df_wide.to_excel(out_path, index=False, engine="openpyxl")
        print(f"🎉 宽表还原成功！总列数: {len(df_wide.columns)} 列")
