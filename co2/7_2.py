from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver import ActionChains
import time
import pandas as pd
from datetime import datetime
import random
from selenium.webdriver.chrome.options import Options
from fake_useragent import UserAgent
import logging
import json

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('contactout_scraper.log'),
        logging.StreamHandler()
    ]
)

# 目标链接列表
TARGET_URLS = [
    "https://contactout.com/dashboard/company?industry=Defense%20%26%20Space&location=United%20States",
    "https://contactout.com/dashboard/company?industry=Computer%20Hardware&location=United%20States",
    "https://contactout.com/dashboard/company?industry=Computer%20Software&location=United%20States",
    "https://contactout.com/dashboard/company?industry=Computer%20Networking&location=United%20States"
]


def get_random_wait_time(min=5, max=10):
    """返回随机等待时间"""
    wait_time = random.uniform(min, max)
    logging.info(f"等待 {wait_time:.1f} 秒...")
    return wait_time


# 账号列表
ACCOUNTS = [
    {"email": "psueltxr20989@outlook.com", "password": "123456"},
    {"email": "puuln8015@outlook.com", "password": "123456"},
    {"email": "eaewsl2589863@outlook.com", "password": "123456"},
    {"email": "lzkvne8755763@outlook.com", "password": "123456"}
]


# 初始化浏览器
def init_driver():
    chrome_options = Options()
    chrome_options.add_argument("--incognito")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    # 设置随机User-Agent
    ua = UserAgent()
    user_agent = ua.random
    chrome_options.add_argument(f"user-agent={user_agent}")
    logging.info(f"使用User-Agent: {user_agent}")

    driver = webdriver.Chrome(options=chrome_options)
    driver.maximize_window()
    return driver


def human_like_actions(driver):
    """模拟人类操作行为"""
    try:
        # 随机滚动页面
        scroll_height = driver.execute_script("return document.body.scrollHeight")
        scroll_pos = random.randint(0, scroll_height)
        driver.execute_script(f"window.scrollTo(0, {scroll_pos});")
        time.sleep(random.uniform(0.5, 1.5))

        # 随机移动鼠标
        actions = ActionChains(driver)
        body = driver.find_element(By.TAG_NAME, 'body')

        # 随机移动鼠标到不同位置
        for _ in range(random.randint(2, 5)):
            x_offset = random.randint(-100, 100)
            y_offset = random.randint(-100, 100)
            actions.move_to_element_with_offset(body, x_offset, y_offset)
            actions.perform()
            time.sleep(random.uniform(0.2, 0.7))

        # 随机点击空白区域
        if random.random() < 0.3:  # 30%的概率点击空白区域
            x_offset = random.randint(50, 200)
            y_offset = random.randint(50, 200)
            actions.move_to_element_with_offset(body, x_offset, y_offset)
            actions.click()
            actions.perform()
            time.sleep(random.uniform(0.5, 1.0))

        return True
    except Exception as e:
        logging.error(f"模拟人类操作时出错: {str(e)}")
        return False


def login(driver, email, password):
    """执行登录操作"""
    logging.info(f"正在使用账号 {email} 登录...")

    try:
        # 确保从登录页开始
        if "login" not in driver.current_url:
            driver.get("https://contactout.com/login")
            time.sleep(get_random_wait_time(3, 5))

        # 模拟人类操作
        human_like_actions(driver)

        # 等待登录表单加载
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="login-form"]/div[1]/div/div/input'))
        )

        # 模拟人类输入速度
        email_input = driver.find_element(By.XPATH, '//*[@id="login-form"]/div[1]/div/div/input')
        for char in email:
            email_input.send_keys(char)
            time.sleep(random.uniform(0.05, 0.2))  # 随机输入延迟
        time.sleep(get_random_wait_time(0.5, 1.5))

        password_input = driver.find_element(By.XPATH, '//*[@id="login-form"]/div[2]/div/div/input')
        for char in password:
            password_input.send_keys(char)
            time.sleep(random.uniform(0.05, 0.2))
        time.sleep(get_random_wait_time(0.5, 1.5))

        # 按回车键提交
        password_input.send_keys(Keys.RETURN)

        # 等待登录完成 - 检查是否跳转到dashboard或出现错误
        WebDriverWait(driver, 20).until(
            lambda d: "dashboard" in d.current_url or d.find_elements(By.XPATH,
                                                                      '//*[contains(text(), "Invalid email or password")]')
        )

        if "dashboard" in driver.current_url:
            logging.info("登录成功！")
            return True
        else:
            error_msg = driver.find_element(By.XPATH, '//*[contains(text(), "Invalid email or password")]').text
            logging.error(f"登录失败: {error_msg}")
            return False

    except Exception as e:
        logging.error(f"登录过程中发生错误: {str(e)}")
        return False


def logout(driver):
    """执行退出登录操作"""
    logging.info("正在退出当前账号...")
    try:
        # 确保从个人资料页开始
        driver.get("https://contactout.com/profile")
        time.sleep(get_random_wait_time(3, 5))

        # 模拟人类操作
        human_like_actions(driver)

        # 等待退出按钮加载
        logout_btn = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="page-content"]/div[2]/div[5]/button'))
        )

        # 模拟人类点击延迟
        actions = ActionChains(driver)
        actions.move_to_element(logout_btn).pause(random.uniform(0.5, 1.5)).click().perform()

        # 等待退出完成 - 接受跳转到主页或登录页
        WebDriverWait(driver, 15).until(
            lambda d: "login" in d.current_url or "contactout.com" in d.current_url
        )

        logging.info("退出成功！")
        return True

    except Exception as e:
        logging.error(f"退出过程中发生错误: {str(e)}")
        # 尝试直接访问登录页作为后备方案
        try:
            driver.get("https://contactout.com/login")
            time.sleep(3)
            if "login" in driver.current_url:
                logging.info("通过直接访问登录页完成退出")
                return True
        except:
            pass
        return False


def scrape_data(driver, url, start_page=1, max_pages=50):
    """爬取指定URL的数据"""
    company_names = []
    page_num = start_page
    pages_scraped = 0
    max_retries = 3
    session_valid = True

    logging.info(f"\n开始爬取链接: {url}")
    logging.info(f"从第 {start_page} 页开始，计划爬取 {max_pages} 页")

    while pages_scraped < max_pages and session_valid:
        retry_count = 0
        page_success = False

        while not page_success and retry_count < max_retries:
            try:
                logging.info(f"正在处理第 {page_num} 页...")

                # 构建分页URL
                if "?" in url:
                    page_url = f"{url}&page={page_num}"
                else:
                    page_url = f"{url}?page={page_num}"

                logging.info(f"访问: {page_url}")

                # 访问页面
                driver.get(page_url)
                time.sleep(get_random_wait_time(5, 8))

                # 模拟人类操作
                human_like_actions(driver)

                # 检查是否仍在登录状态
                if "login" in driver.current_url:
                    logging.error("会话已过期，需要重新登录")
                    session_valid = False
                    break

                # 显式等待元素加载
                WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.XPATH,
                                                    "//*[@id='page-content']/div[2]/div/div[3]/div[1]/div/div[2]/div[1]/div[1]/div[2]/div/div/span"))
                )

                # 获取公司名称
                companies = driver.find_elements(By.XPATH,
                                                 "//*[@id='page-content']/div[2]/div/div[3]/div[1]/div/div[2]/div[1]/div[1]/div[2]/div/div/span")
                companies = [company.text.strip() for company in companies] if companies else []

                if not companies:
                    if page_num > 1:
                        logging.info("没有找到公司数据，可能是最后一页")
                        page_success = True
                        pages_scraped = max_pages  # 结束爬取
                        break
                    raise Exception("第一页就没有找到任何公司数据")

                logging.info(f"找到 {len(companies)} 家公司: {companies[:3]}...")
                company_names.extend(companies)

                # 随机等待时间，模拟人类浏览
                think_time = random.uniform(8, 15)
                logging.info(f"模拟思考时间: {think_time:.1f}秒")
                time.sleep(think_time)

                page_success = True
                pages_scraped += 1
                page_num += 1

            except Exception as e:
                retry_count += 1
                logging.error(f"处理第 {page_num} 页时出错: {str(e)}")
                logging.info(f"重试次数: {retry_count}/{max_retries}")

                if retry_count >= max_retries:
                    logging.error("已达到最大重试次数，跳过此页")
                    page_success = True  # 跳过此页继续下一页
                    page_num += 1
                else:
                    retry_wait = random.uniform(10, 20)
                    logging.info(f"等待 {retry_wait:.1f} 秒后重试...")
                    time.sleep(retry_wait)

        # 每爬取5页后休息更长时间
        if pages_scraped > 0 and pages_scraped % 5 == 0:
            long_wait = random.uniform(20, 40)
            logging.info(f"已爬取 {pages_scraped} 页，休息 {long_wait:.1f} 秒...")
            time.sleep(long_wait)

    logging.info(f"完成爬取，共爬取 {pages_scraped} 页数据")
    return company_names, page_num, session_valid


def main():
    driver = init_driver()
    all_companies = []
    current_account_index = 0
    progress = {}  # 记录每个URL的爬取进度

    # 初始化进度
    for url in TARGET_URLS:
        progress[url] = {"current_page": 1, "completed": False}

    try:
        while current_account_index < len(ACCOUNTS):
            account = ACCOUNTS[current_account_index]
            logging.info(f"\n{'=' * 50}")
            logging.info(f"开始处理账号: {account['email']} (第 {current_account_index + 1}/{len(ACCOUNTS)} 个账号)")
            logging.info(f"{'=' * 50}")

            # 登录
            if login(driver, account["email"], account["password"]):
                # 遍历所有目标URL
                for url in TARGET_URLS:
                    if progress[url]["completed"]:
                        logging.info(f"\n链接 {url} 已完成，跳过")
                        continue

                    start_page = progress[url]["current_page"]
                    logging.info(f"\n开始处理链接: {url}")
                    logging.info(f"上次结束页码: {start_page}")

                    # 爬取数据
                    companies, next_page, session_valid = scrape_data(
                        driver,
                        url,
                        start_page=start_page,
                        max_pages=50
                    )

                    # 更新进度
                    progress[url]["current_page"] = next_page

                    # 检查是否完成
                    if next_page - start_page >= 50:
                        progress[url]["completed"] = True
                        logging.info(f"链接 {url} 已完成50页爬取")

                    all_companies.extend(companies)

                    # 保存当前URL的数据
                    if companies:
                        filename = f"ContactOut_{url.split('//')[-1].split('/')[0]}_{account['email']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                        df = pd.DataFrame(companies, columns=['公司名称'])
                        df.to_csv(filename, index=False)
                        logging.info(f"链接 {url} 爬取数据已保存到: {filename}")
                    else:
                        logging.warning(f"链接 {url} 没有获取到数据")

                    # 检查是否需要重新登录
                    if not session_valid:
                        logging.warning("会话失效，需要重新登录")
                        break

                    # URL间等待
                    if url != TARGET_URLS[-1]:
                        wait_time = random.uniform(15, 30)
                        logging.info(f"等待 {wait_time:.1f} 秒后处理下一个链接...")
                        time.sleep(wait_time)

                # 退出当前账号
                if not logout(driver):
                    # 如果退出失败，尝试直接访问登录页
                    driver.get("https://contactout.com/login")
                    time.sleep(3)
            else:
                logging.error(f"账号 {account['email']} 登录失败，跳过此账号")

            # 账号间等待
            current_account_index += 1
            if current_account_index < len(ACCOUNTS):
                wait_time = random.uniform(120, 240)  # 等待2-4分钟
                logging.info(f"等待 {wait_time:.1f} 秒后切换账号...")
                time.sleep(wait_time)

        # 保存所有数据
        if all_companies:
            filename_all = f"ContactOut_All_Companies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            df_all = pd.DataFrame(all_companies, columns=['公司名称'])
            df_all.to_csv(filename_all, index=False)
            logging.info(f"\n所有账号共爬取 {len(all_companies)} 家公司数据")
            logging.info(f"合并数据已保存到: {filename_all}")
        else:
            logging.warning("没有爬取到任何数据")

    except Exception as e:
        logging.error(f"\n程序发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        # 保存进度
        progress_file = "crawling_progress.json"
        with open(progress_file, 'w') as f:
            json.dump(progress, f)
        logging.info(f"爬取进度已保存到: {progress_file}")

        # 关闭浏览器
        driver.quit()
        logging.info("浏览器已关闭")


if __name__ == "__main__":
    main()