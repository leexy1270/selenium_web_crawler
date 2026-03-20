file_path = 'tbg_cookies.json'
main_page_url='https://www.tgb.cn/'

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options

import time
import json
import os


def save_cookies():
    # 配置 Edge 选项，帮助绕过自动化检测
    options = Options()
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Edge(options=options)
    
    # 打开知乎登录页
    driver.get(main_page_url)
    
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
    driver.get(main_page_url)
    
    # 2. 删除原有cookies
    driver.delete_all_cookies()
    
    # 3. 从文件中读取保存的cookies
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            cookies_list = json.load(f)
    except FileNotFoundError:
        print("错误：未找到cookies文件，请先运行第一步保存cookie")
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
    '==================================主逻辑===================================='
    text_data=[]

    for i in range(5):
        scroll_to_bottom(driver)
    for i in range(10):
        driver.find_element(By.CSS_SELECTOR,'div[id="dropDown_text"]').click()
        scroll_to_bottom(driver)
    links=collect_links(driver)

    for l in links[:1]:
        driver.get(l)
        d=collect_data(driver)
        text_data.append(d)

    

def collect_links(driver):
    elements=driver.find_elements(By.CSS_SELECTOR,'a[target="_blank"]')
    links = [elem.get_attribute('href') for elem in elements]
    blog_links = [link for link in links if link is not None and '/a/' in link]
    return(blog_links)

def collect_data(driver):
    d=driver.find_element(By.CSS_SELECTOR,'div[class="article-text p_coten"]')
    return(d.text)


def scroll_to_bottom(driver):
    # 执行JS代码：滚动到页面底部（document.body.scrollHeight是页面总高度）
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    # 等待数据加载
    time.sleep(0.7)

if os.path.exists(file_path):
    #如果有cookies文件，以cookies进行登录
    login_with_cookies()
else:
    #如果没有则先手动登录
    #需再次运行
    save_cookies()
