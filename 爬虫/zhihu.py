#===============================参数设置==================================
key_words=['依赖','离不开','上瘾','袒露','倾诉','信任','首选','推荐','情感寄托'] #关键词
key_words=[key_word+' '+'AI伴侣' for key_word in key_words]
scorll_times = 5  #搜索页面下拉次数
file_path = 'zhihu_cookies.json' #cookies储存地址

#===============================所需库====================================
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from tqdm import tqdm
import pandas as pd
import os
import time
import json
#=========================================================================

os.environ['WDM_LOG_LEVEL'] = '0'  # 禁用 webdriver-manager 日志
os.environ['PYTHONWARNINGS'] = 'ignore'  # 忽略所有警告

def save_zhihu_cookies():
    # 配置 Edge 选项，帮助绕过自动化检测
    options = Options()
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Edge(options=options)
    
    # 打开知乎登录页
    driver.get('https://www.zhihu.com/signin')
    
    print("请在打开的 Edge 浏览器中手动完成登录（扫码或输入账号）...")
    print("登录成功后，程序会自动保存 Cookie，无需其他操作")
    time.sleep(60)  
    
    # 登录成功后，获取当前的cookies
    cookies = driver.get_cookies()
    print(f"获取到 {len(cookies)} 个cookie")
    
    # 将cookies保存到本地json文件
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(cookies, f, ensure_ascii=False, indent=4)
    print(f"Cookies已成功保存到{file_path}文件中")
    
    driver.quit()

def login_with_cookies():
    # Edge 浏览器配置
    options = Options()
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    options.add_experimental_option('useAutomationExtension', False)
    
    # 启动 Edge 浏览器
    driver = webdriver.Edge(options=options)
    
    # 1. 先打开知乎首页
    driver.get('https://www.zhihu.com')
    
    # 2. 删除原有cookies
    driver.delete_all_cookies()
    
    # 3. 从文件中读取保存的cookies
    try:
        with open('zhihu_cookies.json', 'r', encoding='utf-8') as f:
            cookies_list = json.load(f)
    except FileNotFoundError:
        print("错误：未找到 zhihu_cookies.json 文件，请先运行第一步保存cookie")
        driver.quit()
        return
    
    # 4. 将cookies添加到当前的浏览器驱动中
    for cookie_dict in cookies_list:
        # 处理cookie中可能引起错误的字段
        if 'expiry' in cookie_dict:
            # 有些版本的selenium需要expiry是整数，如果报错可以删除
            del cookie_dict['expiry']
        if 'sameSite' in cookie_dict and cookie_dict['sameSite'] not in ['Strict', 'Lax', 'None']:
            # 如果sameSite值无效，可以删除
            del cookie_dict['sameSite']
        driver.add_cookie(cookie_dict)
    
    # 5. 刷新页面，此时应该已经是登录状态了
    driver.refresh()
    time.sleep(1.5)  

    '=======================================主逻辑============================================='
    os.system('cls')  #清除输出界面

    print('进程已启动')

    target_links=[]
    result=[]

    for key in tqdm(key_words,desc='连接收集进度'):
        try:
            print(key)
            search_keywords(driver,key)
            for i in range(scorll_times):
                scroll_to_bottom(driver)
            links=find_links(driver)
            target_links.extend(links)
            driver.get('https://www.zhihu.com')
            time.sleep(1)
        except:
            print(f'关键词{key}收集失败')

    print(f'已收集到{len(target_links)}个连接')

    print('开始进行爬取')

    for link in tqdm(target_links,desc='网页爬取进度'):
        try:
            r=collect_data(driver,link)
            result.append(r)
        except:
            print(f'连接{link}收集失败')
       
    result_df=pd.DataFrame(result)

    result_df.to_excel('result.xlsx')

    print('进程已结束')

    '=========================================================================================='

def collect_data(driver,link):
    #收集问题界面数据
    driver.get(link)

    title=driver.find_element(By.CSS_SELECTOR,'h1[class="Post-Title"]')
    title=title.text
    
    texts = driver.find_elements(By.CSS_SELECTOR,'p[data-pid]')
    texts = [text.text for text in texts]
    texts =  '。'.join(texts)

    comments = driver.find_elements(By.CSS_SELECTOR,'div[class="CommentContent css-tgyln6"]')
    comments = [comment.text for comment in comments]
    comments = ' 。'.join(comments)

    return {
        '标题':title,
        '正文':texts,
        '评论':comments
    }


def search_keywords(driver,keys):
    #在主界面搜索关键词
    driver.find_element(By.XPATH,'//*[@id="root"]/div/div[2]/header/div/div[1]/div[1]/div[1]/div/form/div/div/label').send_keys(keys)
    driver.find_element(By.XPATH,'//*[@id="root"]/div/div[2]/header/div/div[1]/div[1]/div[1]/div/form/div/div/label/button').click()


def scroll_to_bottom(driver):
    # 执行JS代码：滚动到页面底部（document.body.scrollHeight是页面总高度）
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    # 等待数据加载
    time.sleep(0.7)


def find_links(driver):
    #收集当前页面的问题链接
    elements = driver.find_elements(By.CSS_SELECTOR, 'a[target="_blank"]')
    links = [elem.get_attribute('href') for elem in elements]
    problem_links = [link for link in links if '/p/' in link]
    return(problem_links)

if os.path.exists(file_path):
    #如果有cookies文件，以cookies进行登录
    login_with_cookies()
else:
    #如果没有则先手动登录
    #需再次运行
    save_zhihu_cookies()