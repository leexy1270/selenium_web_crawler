from selenium import webdriver
from selenium.webdriver.common.by import By
from time import sleep
import pandas as pd
from os import system
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException
import h5py

futures_codes = {
    # ========== 上海期货交易所（上期所 SHFE） ==========
    1:'CU',
    2:'CU(BC)',
    3:'AL',
    4:'ZN',
    5:'PB',
    6:'NI',
    7:'SN',
    8:'AO',
    9:'AU',
    10:'AG',
    11:'RB',
    12:'WR',
    13:'HC',
    14:'SS',
    15:"SC",
    16:'LU',
    17:"FU",
    18:'BU',
    28:'丁二烯橡胶',
    19:'RU',
    119:'铸造铝合金',
    21: "SP",
    20: "NR",
    122:'胶版印刷纸',
    
    # ========== 郑州商品交易所（郑商所 CZCE） ==========
    #121:"PL"
    #32: "WH",
    #33: "PM",
    34: "CF",
    35: "SR",
    36: "OI",
    #37: "RI",
    38: "RS",
    39: "RM",
    #40: "JR",
    #41: "LR",
    42: "CY",
    #43: "AP",
    44: "CJ",
    47: "PK",
    48: "TA",
    51: "ZC",
    49: "MA",
    50: "FG",
    #"菜粕": "RM",    
    52: "SF",
    53: "SM",
    56: "UR",
    57: "SA",
    58: "PF",
    114:'PX',
    115:'SH',
    #112: "LC",
    
    # ========== 大连商品交易所（大商所 DCE） ==========
    59: "C",
    117:'LG',
    60: "CS",
    61: "A",
    62: "B",
    63: "M",
    64: "Y",
    65: "P",
    68: "JD",
    66: "FB",
    67: "BB",
    71: "L",
    72: "PP",
    73: "V",
    78: "EB",
    74: "J",
    75: "JM",
    76: "I",
    77: "EG",
    70: "LH",
    69: "RR",
    79: "PG",
    #113: "SI",
}

wr = []

target = ['CU','ZN','PB','NI','SN',
    'AG','AU','SP','RB','A',
    'B','C','CS','P','M','CF',
    'CJ','MA','RM','SA','SR',
    'TA','UR']

def main():
    global driver

    driver = webdriver.Edge()

    with h5py.File('store_data.h5','a') as store:
        for key, value in futures_codes.items(): 
            if value in target:
                try:
                    #driver.get(f'https://www.99qh.com/data/warehouseTrend?productId={key}')
                    driver.get(f'https://www.99qh.com/data/stockIn?productId={key}') #库存
                    #下拉
                    warn_counter = 0
                    while True:
                        try:
                            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                            more_data = WebDriverWait(driver,10).until(
                                EC.element_to_be_clickable((By.XPATH, '//button[contains(@class, "ant-btn") and .//span[text()="查看更多"]]'))
                            )
                            more_data.click()
                        except ElementClickInterceptedException:
                            if warn_counter <2:
                                driver.find_element(By.CSS_SELECTOR,".ant-modal-close > .ant-modal-close-x > span > svg[data-icon='close']").click()
                                sleep(1)

                                warn_counter +=1
                                continue
                            else:
                                close = WebDriverWait(driver,3).until(
                                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button.ant-modal-close"))
                                )
                                close.click()
                                break

                        #收集元素
                    raw_data = driver.find_elements(By.CSS_SELECTOR,'tr[class="ant-table-row ant-table-row-level-0"]')
                    text_data = [data.text for data in raw_data]

                    processed_data = []
                    for i in text_data:
                        # 按空格拆分字符串
                        parts = i.split()
                        if len(parts) == 3:  # 确保每行都有3个数据项，避免格式错误
                            date = parts[0]
                            num = parts[1]
                            change =parts[2] 
                            processed_data.append([date, num, change])

                    df = pd.DataFrame(
                        processed_data,
                        columns=['日期', '仓单数量', '增减']  # 自定义列名
                    )
                    df['日期'] = pd.to_datetime(df['日期'])

                    store[value] = df

                    system('cls')   #刷新输出

                    print("\n=== 文件详细框架信息 ===")               #打印
                    print(store.info())
                except:
                    wr.append(value)
            else:
                pass

main()
print('失败获取：')
print(wr)