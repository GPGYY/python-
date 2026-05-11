import time
import requests
from lxml import html
import csv
import re

# 对小说作者进行数据清洗，将小说作者前的国家去掉
def novel_author_data(novel_author):
    return re.sub(r"^[\[【].*?[\]】]\s*", "", novel_author).strip()

# 对小说定价进行数据清洗，将小说定价统一改成xx.xx元的格式
def novel_money_data(novel_money):
    # 1. 使用正则提取数字部分（匹配整数或小数）
    match = re.search(r"(\d+\.?\d*)", novel_money)
    if match:
        price = float(match.group(1))
        # 2. 格式化为保留两位小数的字符串，例如 67 -> 67.00, 67.8 -> 67.80
        return f"{price:.2f}"
    return "" # 如果未提取到数字，返回空字符串

# 设置请求头
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0"
}

# 使用判断来精确获取小说数据
def only_novel_data(data,novel_response):
    for i in range(0,10):
        novel_data = novel_response.xpath(f"//div[@id='info']/span[{i}]/text()")
        for novel_data in novel_data:
            if novel_data:
                novel_data = novel_data.strip()
            if novel_data == data:
                return novel_response.xpath(f"//div[@id='info']/span[{i}]/following-sibling::text()[1]")
    return None

# 获取小说数据
def get_novel_data(novel_url):
    # 发送请求
    res = requests.get(novel_url, headers=HEADERS, timeout=60)
    # 检查请求是否成功
    if res.status_code != 200:
        return None
    novel_response = html.fromstring(res.text)

    # 获取小说列表数据
    novel_name01_list = novel_response.xpath("/html/body/div[3]/h1/span/text()")
    novel_name01 = novel_name01_list[0].strip() if novel_name01_list else ""
    novel_name02_list = novel_response.xpath("/html/body/div[3]/h2/span/text()")
    novel_name02 = novel_name02_list[0].strip() if novel_name02_list else ""
    novel_name = novel_name01 + ":" + novel_name02 if novel_name02 else novel_name01
    novel_author = novel_response.xpath("/html/body/div[3]/div[2]/div/div[1]/div[1]/div[1]/div[1]/div[2]/span[1]/a/text()")
    novel_year = only_novel_data("出版年:",novel_response)
    novel_pages = only_novel_data("页数:",novel_response)
    novel_money = only_novel_data("定价:",novel_response)
    novel_rating = novel_response.xpath("//div[@class='rating_self clearfix']/strong/text()")
    novel_introduction = novel_response.xpath("//div[@class='intro']/p/text()")
    str_novel_introduction = ""
    for i in novel_introduction:
        str_novel_introduction += i

    # 将小说数据封装到字典中
    all_novel_data = {
        "小说名称":novel_name,
        "小说作者":novel_author_data(novel_author[0]) if novel_author else "",
        "小说年份":novel_year[0].strip() if novel_year else "",
        "小说页数":novel_pages[0].strip() if novel_pages else "",
        "小说定价":novel_money_data(novel_money[0]) if novel_money else "",
        "小说评分":novel_rating[0] if novel_rating else "",
        "小说简介":str_novel_introduction.strip() if str_novel_introduction else ""
    }

    return all_novel_data

def save_all_novel(all_novel):
    with open("all_novel.csv", "w", encoding="utf-8",newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["小说名称", "小说作者", "小说年份", "小说页数", "小说定价", "小说评分", "小说简介"])
        writer.writeheader()
        writer.writerows(all_novel)

# 主函数
def main():
    # 定义url
    url = "https://book.douban.com/chart?subcat=all&icn=index-topchart-popular"

    # 创建一个空列表，将提取出来的信息存进列表中
    all_novel = []

    # 循环获取下一页的榜单（如果有的话）
    for i in range(10):
        # 访问首页，带上请求头
        try:
            response = requests.get(url, headers=HEADERS, timeout=60)
            response.raise_for_status()  # 检查是否成功
        except Exception as e:
            print(f"首页访问失败: {e}")
            return

        # 获取网站数据
        response = html.fromstring(response.text)

        # 检查是否有下一页，如果有的话将下一页的网站记录下来
        response_next_url = response.xpath("//div[@class='paginator']/span[@class='thispage']/following-sibling::a[1]/@href")
        url = "https://book.douban.com/chart" + response_next_url[0] if response_next_url else None
        if url:
            pass
        else:
            break

        # 获取小说列表
        novel_list = response.xpath("//div[@class='article']/ul/li")
        # 打印获取到的小说列表，方便后续维护
        print(novel_list)

        # 遍历获取小说数据
        for novel in novel_list:
            novel_url = novel.xpath(".//div[@class='media__img']/a/@href")[0]
            print(novel_url)
            if novel_url:
                all_novel.append(get_novel_data(novel_url))
                # 每获取到一本小说数据后等待2秒获取下一本，防止短时间大量访问影响网站
                time.sleep(2)

        # 将小说数据封装进csv文件中
        save_all_novel(all_novel)

if __name__ == "__main__":
    # 本代码的效果为获取豆瓣的每月热门图书榜单前一百，并存进csv文件中
    main ()