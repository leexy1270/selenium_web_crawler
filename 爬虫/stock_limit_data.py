##参数设置
url = 'https://data.10jqka.com.cn/datacenterph/limitup/limtupInfo.html#/' #要爬取的网址
days=242                                                                  #选取前n个交易日的数据
global file_name
file_name = 'T_limit_data.h5'                                            #设置文件名

from selenium import webdriver
from selenium.webdriver.common.by import By
from time import sleep
import pandas as pd
from os import system

def main():
    #打开浏览器 -> 打开hdf5文件 -> 选择开始日期 -> 进入循环（收集数据->储存->翻页->打印信息） -> 退出浏览器
    global driver 
    driver = webdriver.Edge()     #选择Edge浏览器
    driver.get(url)               #打开网页
    sleep(1.5)                    #等待页面加载时间

    with pd.HDFStore(file_name,'a') as store:
        #change_to_DTlimit()

        fix_bug()

        move_to_forepage(len(store.keys()))

        for day in range(days-len(store.keys())):
            print(f'运行中，已获取{len(store.keys())}/{days}......')

            data,date = collect_data()

            the_key = f'data_of_{str(date.text)}'.replace('-','')  #单个dataframe名称
            store[the_key] = data

            change_page()

            system('cls')   #刷新输出

            print("\n=== 文件详细框架信息 ===")               #打印
            print(store.info())

        print('运行完成')

    driver.quit()

def scroll_to_bottom():
    # 执行JS代码：滚动到页面底部（document.body.scrollHeight是页面总高度）
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    # 等待数据加载
    sleep(0.7)

def collect_data():
    "当前页面收集数据"

    right_num = driver.find_element(By.XPATH,'/html/body/div[1]/div[5]/div[1]/div/div[1]/div/div[1]/div[1]/div[2]/div[1]/span[1]')

    for i in range(int(right_num.text)//7):
        scroll_to_bottom()
    date=driver.find_element(By.XPATH,'/html/body/div[1]/div[1]/div[1]/div[1]/div[2]/div[2]')  #日期
    name = driver.find_elements(By.CSS_SELECTOR,"div[class='tab-left-name basic-text']") #股票名
    code = driver.find_elements(By.CSS_SELECTOR,"div[class='tab-left-code basic-text-shallow']") #代码
    #reason = driver.find_elements(By.CSS_SELECTOR,"div[class='swiper-table-text swiper-scroll']") #涨停原因
    #basic_text = driver.find_elements(By.CSS_SELECTOR,"div[class='swiper-table-text']")  #其他数据

    the_data = {
        "股票名称":[n.text for n in driver.find_elements(By.CSS_SELECTOR,"div[class='tab-left-name basic-text']") ],
        "股票代码":[c.text for c in code],
        #"涨停原因":[r.text for r in reason],
        #"涨幅":[a.text for a in basic_text[:len(name)]],
        #"最新价":[a.text for a in basic_text[len(name):2*len(name)]],
        #"首次涨停时间":[a.text for a in basic_text[len(name)*2:3*len(name)]],
        #"最后涨停时间":[a.text for a in basic_text[len(name)*3:4*len(name)]],
        #"涨停形态":[a.text for a in basic_text[len(name)*4:5*len(name)]],
        #"涨停形态":[a.text for a in basic_text[len(name)*5:6*len(name)]],
        #"开板次数":[a.text for a in basic_text[len(name)*6:7*len(name)]],
    }

    assert right_num.text == str(len(name)) #检查

    return pd.DataFrame(the_data),date

def change_page(t=0):
    "翻页"
    driver.find_element(By.CSS_SELECTOR,"div[class='pre']").click()
    sleep(t)

def fix_bug():
    "处理网页不能往前一直翻的bug"
    time_select = driver.find_element(By.CSS_SELECTOR,"div[class='select-iconBox basic-bgColor-card']").click()
    sleep(0.1)
    time = driver.find_element(By.XPATH,"//*[@id='pick']/div[12]/div[2]/div[1]/div[5]").click()
    sleep(0.1)

def move_to_forepage(num):
    "往前翻N页"
    for i in range(num-1):
        change_page(0.5)

def change_to_DTlimit():
    "切换成跌停板数据"
    file_name = 'DT_limit_data.h5'
    driver.find_element(By.XPATH,'/html/body/div[1]/div[5]/div[2]/div[2]/div[2]/div[1]/div/div[5]').click()

main()