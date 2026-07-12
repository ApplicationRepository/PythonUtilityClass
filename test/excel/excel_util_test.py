from pathlib import Path

from util.excel_util import ExcelDynamicData, ExcelTablePivoter


def test_excel_table():
    # ➡️ 1. 动态获取当前测试脚本文件所在的绝对目录
    current_dir = Path(__file__).parent.resolve()

    # 2. 精准拼装输出文件的绝对路径
    origin_path = current_dir / "origin.xlsx"
    long_path = current_dir / "long.xlsx"
    wide_path = current_dir / "wide.xlsx"

    print(f"📂 正在当前目录生成测试账本 -> {current_dir}")

    # 3. 传入绝对路径进行全链路闭环测试
    # 注意：确保你的 ExcelDynamicData 内部接收 Path 对象，或者在类里做了 str(path) 的兼容
    data = ExcelDynamicData(
        start_date="2026-07-01",
        num_rows=10,
        output_file_name=str(origin_path),  # 强转为字符串以确保最高兼容性
    )
    data.write_table()

    pivoter = ExcelTablePivoter()
    pivoter.wide_to_long(input_file=str(origin_path), output_file=str(long_path))
    pivoter.long_to_wide(input_file=str(long_path), output_file=str(wide_path))

    print("🏁 测试账本生成并转换完成！")
