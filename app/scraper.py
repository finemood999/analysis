#!/usr/bin/env python3
"""数据抓取模块"""

import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import quote
import time
import threading
from app.models import ScrapingTask, ScrapingResult, DeepScrapingResult
from app.app import db

def get_xinhua_news_results(num_results=10):
    """
    获取新华网四川要闻的结果
    
    参数:
        num_results: 返回结果数量
    
    返回:
        list: 搜索结果列表，每个结果包含标题、概要、封面、原始URL和来源
    """
    # 构建URL
    url = "https://sc.news.cn/scyw.htm"
    
    # 设置请求头
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    
    try:
        # 发送请求
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        # 解析HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找新闻列表
        results = []
        
        # 查找所有新闻项 - 这里需要根据实际页面结构调整选择器
        # 先查看页面结构
        # 尝试查找可能的新闻容器
        news_containers = soup.find_all(['div', 'ul'], class_=lambda x: x and ('news' in x or 'list' in x))
        
        for container in news_containers:
            # 查找所有新闻链接
            news_links = container.find_all('a')
            
            for link in news_links:
                if len(results) >= num_results:
                    break
                    
                try:
                    # 获取标题
                    title = link.get_text(strip=True)
                    if not title or len(title) < 5:
                        continue
                        
                    # 获取URL
                    item_url = link.get('href', '')
                    if not item_url:
                        continue
                        
                    # 处理相对URL
                    if not (item_url.startswith('http://') or item_url.startswith('https://')):
                        if item_url.startswith('/'):
                            item_url = 'https://sc.news.cn' + item_url
                        else:
                            item_url = 'https://sc.news.cn/' + item_url
                    
                    # 获取概要
                    summary = ''
                    # 尝试查找相邻的文本内容作为概要
                    parent = link.parent
                    if parent:
                        # 查找兄弟元素中的文本
                        siblings = parent.find_all(['p', 'span'], class_=lambda x: x and ('summary' in x or 'desc' in x))
                        if siblings:
                            summary = siblings[0].get_text(strip=True)
                        elif parent.name == 'li':
                            # 对于列表项，获取所有文本并排除标题
                            all_text = parent.get_text(strip=True)
                            if len(all_text) > len(title):
                                summary = all_text[len(title):].strip()
                    
                    # 获取封面
                    cover = ''
                    # 尝试查找附近的图片
                    img_tag = link.find_next('img')
                    if img_tag:
                        cover = img_tag.get('src', '')
                        if cover.startswith('//'):
                            cover = 'https:' + cover
                        elif not (cover.startswith('http://') or cover.startswith('https://')):
                            cover = 'https:' + cover
                    
                    # 来源
                    source = '新华网四川频道'
                    
                    # 添加到结果
                    results.append({
                        'title': title,
                        'summary': summary,
                        'cover': cover,
                        'url': item_url,
                        'source': source
                    })
                except Exception as e:
                    print(f"处理新华网结果时出错: {str(e)}")
                    continue
            
            if len(results) >= num_results:
                break
        
        return results
        
    except Exception as e:
        print(f"抓取新华网失败: {str(e)}")
        return []

def get_baidu_search_results(keyword, num_results=10, max_pages=5):
    """
    获取百度搜索结果
    
    参数:
        keyword: 搜索关键字
        num_results: 返回结果数量
        max_pages: 最大页数
    
    返回:
        list: 搜索结果列表，每个结果包含标题、概要、封面、原始URL和来源
    """
    # 设置请求头
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Cache-Control': 'max-age=0',
        'Connection': 'keep-alive',
        'Host': 'www.baidu.com',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-User': '?1',
        'Upgrade-Insecure-Requests': '1',
        'Referer': 'https://www.baidu.com/',
        'Cookie': 'BAIDUID_BFESS=FE6FC43739E5CDE11F83CF775D5827CB:FG=1; __bid_n=19ab5a2220550722a65b24; BIDUPSID=FE6FC43739E5CDE11F83CF775D5827CB; PSTM=1764760697; H_PS_PSSID=63148_66108_66231_66199_66278_66261_66393_66529_66546_66588_66581_66593_66600_66615_66640_66647_66664_66680_66668_66697_66745_66629_66776_66786_66790_66800_66806_66599; BD_UPN=12314753; BA_HECTOR=8g050h0421ak0k2hah008k0h8484al1kj073q24; ZFY=dkEI6agwBfhCsKJCzYdOk0Il0cwy:AKEWamEF9vTLjdc:C; BD_HOME=1; BD_CK_SAM=1; PSINO=2; delPer=0; H_WISE_SIDS=63148_66108_66231_66199_66278_66261_66393_66529_66546_66588_66581_66593_66600_66615_66640_66647_66664_66680_66668_66697_66745_66629_66776_66786_66790_66800_66806_66599; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%221941b08d50d766-035e76b1b0a2f0e-4c657b58-1204049-1941b08d50e1e75%22%2C%22first_id%22%3A%22%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E7%9B%B4%E6%8E%A5%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%BC%80%22%2C%22%24latest_referrer%22%3A%22%22%2C%22%24latest_utm_source%22%3A%22bingss-WD%22%2C%22%24latest_utm_medium%22%3A%22cpc%22%7D%2C%22identities%22%3A%22eyIkaWRlbnRpdHlfY29va2llX2lkIjoiMTk0MWIwOGQ1MGQ3NjYtMDM1ZTc2YjFiMGEyZjBlLTRjNjU3YjU4LTEyMDQwNDktMTk0MWIwOGQ1MGUxZTc1In0%3D%22%2C%22history_login_id%22%3A%7B%22name%22%3A%22%22%2C%22value%22%3A%22%22%7D%2C%22%24device_id%22%3A%221941b08d50d766-035e76b1b0a2f0e-4c657b58-1204049-1941b08d50e1e75%22%7D; H_PS_645EC=1b98JMPZZx3vxEfkKYL4%2F5zovOK5ay1UziFzLGR8QVg6GXIXmmNfGd%2BsOlM; baikeVisitId=49346208-a8bf-4e54-a043-d7185b0aa0c9'
    }
    
    try:
        # 添加代理支持（可选）
        proxies = {
            # 'http': 'http://proxy.example.com:8080',
            # 'https': 'https://proxy.example.com:8080'
        }
        
        # 发送请求
        session = requests.Session()
        
        # 创建一个新的headers字典，移除accept-encoding头
        request_headers = headers.copy()
        
        session.headers.update(request_headers)
        
        # 查找搜索结果
        results = []
        encoded_keyword = quote(keyword)
        
        # 循环获取多页结果
        for page in range(max_pages):
            if len(results) >= num_results:
                break
                
            # 计算当前页的起始位置
            start_pos = page * 10
            
            # 构建搜索URL
            url = f"https://www.baidu.com/s?ie=utf-8&f=8&rsv_bp=1&rsv_idx=1&tn=baidu&wd={encoded_keyword}&pn={start_pos}"
            
            # 添加延迟，模拟人类行为
            time.sleep(1)
            
            response = session.get(url, proxies=proxies, timeout=10)
            response.raise_for_status()
            
            # 确保响应内容被正确解码
            response.encoding = 'utf-8'
            
            # 解析HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            search_results = soup.find_all('div', class_=lambda x: x and ('result' in x or 'c-container' in x))
            
            for result in search_results:
                if len(results) >= num_results:
                    break
                    
                try:
                    # 提取标题和URL
                    title_tag = result.find('h3')
                    if not title_tag:
                        continue
                        
                    # 查找链接
                    link_tag = title_tag.find('a')
                    if not link_tag:
                        continue
                        
                    title = title_tag.get_text(strip=True)
                    item_url = link_tag.get('href', '')
                    
                    # 提取概要
                    summary = ''
                    summary_tag = result.find('div', class_='c-abstract')
                    if summary_tag:
                        summary = summary_tag.get_text(strip=True)
                    
                    # 提取来源
                    source = ''
                    source_tag = result.find('a', class_='c-showurl')
                    if source_tag:
                        source = source_tag.get_text(strip=True)
                    
                    # 提取封面
                    cover = ''
                    cover_tag = result.find('img')
                    if cover_tag:
                        cover = cover_tag.get('src', '')
                        if cover.startswith('//'):
                            cover = 'https:' + cover
                    
                    # 只有当有标题和URL时才添加到结果
                    if title and item_url:
                        results.append({
                            'title': title,
                            'summary': summary,
                            'cover': cover,
                            'url': item_url,
                            'source': source
                        })
                except Exception as e:
                    print(f"处理结果时出错: {str(e)}")
                    continue
        
        return results
        
    except Exception as e:
        print(f"抓取失败: {str(e)}")
        return []

def run_scraping_task(task_id, keyword, source='baidu', num_results=30, max_pages=5):
    """
    运行采集任务并将结果保存到数据库
    
    参数:
        task_id: 任务ID
        keyword: 搜索关键字
        source: 数据源，可选值：'baidu'（百度）, 'xinhua'（新华网）
        num_results: 返回结果数量
        max_pages: 最大页数
    """
    try:
        # 更新任务状态为运行中
        task = ScrapingTask.query.get(task_id)
        if not task:
            print(f"任务 {task_id} 不存在")
            return
            
        task.status = 'running'
        task.total_items = num_results
        task.completed_items = 0
        task.progress = 0
        db.session.commit()
        
        # 获取搜索结果
        if source == 'xinhua':
            results = get_xinhua_news_results(num_results)
        else:
            results = get_baidu_search_results(keyword, num_results, max_pages)
        
        # 保存结果到数据库
        for i, result in enumerate(results):
            # 创建新的采集结果
            scraping_result = ScrapingResult(
                task_id=task_id,
                title=result['title'],
                source=result['source'],
                url=result['url'],
                cover_image=result['cover'],
                summary=result['summary'],
                deep_scraped=False,
                stored=False
            )
            db.session.add(scraping_result)
            
            # 更新任务进度
            task.completed_items = i + 1
            task.progress = int((i + 1) / len(results) * 100) if results else 100
            db.session.commit()
            
            # 添加延迟，模拟真实采集过程
            time.sleep(0.5)
        
        # 更新任务状态为完成
        task.status = 'completed'
        task.progress = 100
        db.session.commit()
        
        print(f"任务 {task_id} 完成，采集到 {len(results)} 条数据")
        
    except Exception as e:
        # 更新任务状态为失败
        try:
            task = ScrapingTask.query.get(task_id)
            if task:
                task.status = 'failed'
                task.progress = 0
                db.session.commit()
        except:
            pass
        
        print(f"任务 {task_id} 失败: {str(e)}")

def run_deep_scraping_task(result_id):
    """
    运行深度采集任务并将结果保存到数据库
    
    参数:
        result_id: 采集结果ID
    """
    try:
        # 获取要深度采集的结果
        result = ScrapingResult.query.get(result_id)
        if not result:
            print(f"结果 {result_id} 不存在")
            return
        
        # 获取目标URL
        url = result.url
        if not url:
            print(f"结果 {result_id} 没有URL")
            return
        
        # 设置请求头
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        # 发送请求获取页面内容
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        
        # 解析HTML获取详细内容
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 提取正文内容（尝试常见的正文选择器）
        content_selectors = [
            '.content', '.article-content', '.main-content', '.post-content',
            '.text', '#content', '#article', '.article-body', '.entry-content'
        ]
        
        full_content = ''
        for selector in content_selectors:
            content_element = soup.select_one(selector)
            if content_element:
                # 移除脚本和样式标签
                for script in content_element(['script', 'style', 'iframe', 'noscript']):
                    script.decompose()
                full_content = content_element.get_text(separator='\n', strip=True)
                break
        
        # 如果没有找到常见的正文选择器，尝试提取所有段落
        if not full_content:
            paragraphs = soup.find_all('p')
            if paragraphs:
                full_content = '\n'.join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
        
        # 提取所有图片URL
        images = []
        img_tags = soup.find_all('img')
        for img in img_tags:
            img_url = img.get('src', '')
            if img_url:
                if img_url.startswith('//'):
                    img_url = 'https:' + img_url
                elif not (img_url.startswith('http://') or img_url.startswith('https://')):
                    # 相对路径转换为绝对路径
                    from urllib.parse import urljoin
                    img_url = urljoin(url, img_url)
                images.append(img_url)
        
        # 创建深度采集结果
        deep_result = DeepScrapingResult(
            result_id=result_id,
            full_content=full_content[:5000],  # 限制内容长度
            additional_data={'page_title': soup.title.get_text(strip=True) if soup.title else result.title},
            images=images[:10],  # 最多保存10张图片
            videos=[]
        )
        
        # 保存到数据库
        db.session.add(deep_result)
        
        # 更新原结果的深度采集状态
        result.deep_scraped = True
        db.session.commit()
        
        print(f"深度采集完成，结果ID: {result_id}")
        
    except Exception as e:
        print(f"深度采集失败: {str(e)}")


def start_scraping_task(task_id, keyword, source='baidu', num_results=30, max_pages=5):
    """
    启动采集任务（异步）
    
    参数:
        task_id: 任务ID
        keyword: 搜索关键字
        source: 数据源，可选值：'baidu'（百度）, 'xinhua'（新华网）
        num_results: 返回结果数量
        max_pages: 最大页数
    """
    thread = threading.Thread(
        target=run_scraping_task,
        args=(task_id, keyword, source, num_results, max_pages)
    )
    thread.daemon = True
    thread.start()
    return thread

if __name__ == "__main__":
    import sys
    # 测试抓取功能
    keyword = "故宫"  # 默认关键字
    if len(sys.argv) > 1:
        keyword = sys.argv[1]  # 从命令行参数获取关键字
    
    print(f"正在搜索关键字: {keyword}")
    results = get_baidu_search_results(keyword)
    print(f"搜索结果数量: {len(results)}")
    for i, result in enumerate(results, 1):
        print(f"\n--- 结果 {i} ---")
        print(f"标题: {result['title']}")
        print(f"概要: {result['summary']}")
        print(f"封面: {result['cover']}")
        print(f"原始URL: {result['url']}")
        print(f"来源: {result['source']}")
    print("\n--- 搜索完成 ---")