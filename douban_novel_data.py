"""
豆瓣小说数据分析与可视化脚本
功能：读取豆瓣小说数据，进行数据清洗和可视化分析
"""
import pandas as pd
import matplotlib.pyplot as plt
import re
from matplotlib.axes import Axes
import os


def load_data(file_path="all_novel.csv"):
    """
    加载CSV数据文件
    
    Args:
        file_path: CSV文件路径
        
    Returns:
        DataFrame: 加载的数据
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    data = pd.read_csv(file_path, usecols=["小说年份", "小说页数", "小说定价", "小说评分"])
    print(f"成功加载数据，共 {len(data)} 条记录")
    return data


def clean_data(data):
    """
    数据清洗函数
    
    Args:
        data: 原始数据DataFrame
        
    Returns:
        DataFrame: 清洗后的数据
    """
    # 填充小说页数的空值
    data["小说页数"] = data["小说页数"].ffill()
    
    # 提取月份信息（从日期格式中提取月份）
    def extract_month(date_str):
        """从日期字符串中提取月份"""
        match = re.search(r'^\d{4}-(\d{1,2})(?:-\d{1,2})?$', str(date_str))
        if match:
            return match.group(1).zfill(2)
        return str(date_str)
    
    data["小说年份"] = data["小说年份"].apply(extract_month)
    
    # 删除无效数据
    data = data.dropna(subset=["小说页数", "小说定价", "小说评分"])
    
    # 转换数据类型
    data["小说页数"] = pd.to_numeric(data["小说页数"], errors='coerce')
    data["小说定价"] = pd.to_numeric(data["小说定价"], errors='coerce')
    data["小说评分"] = pd.to_numeric(data["小说评分"], errors='coerce')
    data = data.dropna(subset=["小说页数", "小说定价", "小说评分"])
    
    print(f"数据清洗完成，有效数据 {len(data)} 条")
    return data


def create_month_chart(data, ax):
    """
    创建小说月份热门数量对比图
    
    Args:
        data: 清洗后的数据
        ax: matplotlib轴对象
    """
    data_month = data.groupby("小说年份")["小说年份"].count()
    ax.plot(data_month.index, data_month.values, color="red", linewidth=1)
    ax.set_title("小说月份热门数量对比图", fontsize=14)
    ax.set_xlabel("小说月份")
    ax.set_ylabel("小说数量")
    ax.grid(True, alpha=0.3)


def create_pages_chart(data, ax):
    """
    创建小说页数热门数量对比图
    
    Args:
        data: 清洗后的数据
        ax: matplotlib轴对象
    """
    # 创建页数区间
    data["小说页数区间"] = pd.cut(
        data["小说页数"], 
        bins=[0, 100, 150, 200, 250, 300, 350, 400, 450, 500, float('inf')], 
        labels=["100以下", "100-150", "150-200", "200-250", "250-300", 
                "300-350", "350-400", "400-450", "450-500", "500以上"]
    )
    
    data_page = data.groupby("小说页数区间", observed=True)["小说页数"].count()
    ax.bar(data_page.index, data_page.values, color="red", linewidth=1)
    ax.set_title("小说页数热门数量对比图", fontsize=14)
    ax.set_xlabel("小说页数")
    ax.set_ylabel("小说数量")
    ax.tick_params(axis='x', rotation=45)
    ax.grid(True, alpha=0.3, axis='y')


def create_price_chart(data, ax):
    """
    创建小说定价热门数量对比图
    
    Args:
        data: 清洗后的数据
        ax: matplotlib轴对象
    """
    # 创建定价区间
    data["小说定价区间"] = pd.cut(
        data["小说定价"], 
        bins=[0, 50, 55, 60, 65, 70, float('inf')], 
        labels=["50以下", "50-55", "55-60", "60-65", "65-70", "70以上"]
    )
    
    data_money = data.groupby("小说定价区间", observed=True)["小说定价"].count()
    ax.bar(data_money.index, data_money.values, color="red", linewidth=1)
    ax.set_title("小说定价热门数量对比图", fontsize=14)
    ax.set_xlabel("小说定价")
    ax.set_ylabel("小说数量")
    ax.tick_params(axis='x', rotation=45)
    ax.grid(True, alpha=0.3, axis='y')


def create_rating_chart(data, ax):
    """
    创建小说评分热门数量对比图
    
    Args:
        data: 清洗后的数据
        ax: matplotlib轴对象
    """
    data_rating = data.groupby("小说评分")["小说评分"].count()
    ax.bar(data_rating.index, data_rating.values, color="red", width=0.08, linewidth=1)
    ax.set_title("小说评分热门数量对比图", fontsize=14)
    ax.set_xlabel("小说评分")
    ax.set_ylabel("小说数量")
    ax.set_xticks(data_rating.index)
    ax.tick_params(axis='x', rotation=45)
    ax.grid(True, alpha=0.3, axis='y')


def generate_analysis_charts(data, output_file="douban_novel_analysis.png"):
    """
    生成所有分析图表
    
    Args:
        data: 清洗后的数据
        output_file: 输出图片文件名
    """
    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False
    
    # 创建2x2的子图布局
    fig, axes = plt.subplots(nrows=2, ncols=2, figsize=(20, 10), dpi=100)
    
    # 获取各个子图的轴对象
    ax1: Axes = axes[0, 0]
    ax2: Axes = axes[0, 1]
    ax3: Axes = axes[1, 0]
    ax4: Axes = axes[1, 1]
    
    # 创建各个图表
    create_month_chart(data, ax1)
    create_pages_chart(data, ax2)
    create_price_chart(data, ax3)
    create_rating_chart(data, ax4)
    
    # 调整布局以避免重叠
    plt.tight_layout()
    
    # 保存图表
    plt.savefig(output_file, dpi=100, bbox_inches='tight')
    print(f"分析图表已保存为: {output_file}")
    
    # 显示图表
    plt.show()


def main():
    """主函数：执行完整的数据分析流程"""
    try:
        # 1. 加载数据
        print("=" * 50)
        print("开始豆瓣小说数据分析...")
        print("=" * 50)
        
        data = load_data("all_novel.csv")
        
        # 2. 清洗数据
        print("\n正在清洗数据...")
        cleaned_data = clean_data(data)
        
        # 3. 生成分析图表
        print("\n正在生成分析图表...")
        generate_analysis_charts(cleaned_data, "douban_novel_analysis.png")
        
        print("\n" + "=" * 50)
        print("数据分析完成！")
        print("=" * 50)
        
    except FileNotFoundError as e:
        print(f"错误: {e}")
        print("请确保 all_novel.csv 文件存在于当前目录中")
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
