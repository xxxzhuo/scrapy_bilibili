import shutil
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver import ActionChains
import time
import pandas as pd
from datetime import datetime, timedelta
import random
from selenium.webdriver.chrome.options import Options
from fake_useragent import UserAgent
import logging
import os
import json
import re
import undetected_chromedriver as uc

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('contactout_scraper.log', encoding='utf-8'),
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

# 账号列表
ACCOUNTS = [
    {"email": "psueltxr20989@outlook.com", "password": "123456"},
    {"email": "puuln8015@outlook.com", "password": "123456"},
    {"email": "eaewsl2589863@outlook.com", "password": "123456"},
    {"email": "lzkvne8755763@outlook.com", "password": "123456"}
]

# 全局配置
CONFIG = {
    "crawl_duration": 2 * 60 * 60,  # 爬取时长2小时（秒）
    "cool_down": 2 * 60 * 60,  # 冷却时间1小时（秒）
    "max_cycles": 3,  # 最大循环次数（0表示无限循环）
    "randomize_timing": True,  # 是否随机化时间
    "random_range": 0.2  # 时间随机化范围（20%）
}


def get_random_wait_time(min=5, max=10):
    """返回随机等待时间"""
    wait_time = random.uniform(min, max)
    logging.info(f"等待 {wait_time:.1f} 秒...")
    return wait_time


def get_random_scroll():
    """返回随机滚动参数"""
    return random.randint(200, 800)


def get_timing(base_time):
    """获取实际时间，考虑随机化"""
    if CONFIG["randomize_timing"]:
        variation = base_time * CONFIG["random_range"]
        return base_time + random.uniform(-variation, variation)
    return base_time


def init_driver():
    """初始化浏览器，增强反检测功能"""
    chrome_options = Options()

    # 添加更隐蔽的选项
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--disable-popup-blocking")
    chrome_options.add_argument("--disable-web-security")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--incognito")

    # 禁用自动化控制标志
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # 设置随机User-Agent
    ua = UserAgent()
    user_agent = ua.random
    chrome_options.add_argument(f"user-agent={user_agent}")
    logging.info(f"使用User-Agent: {user_agent}")

    # 使用undetected_chromedriver避免被检测
    driver = uc.Chrome(options=chrome_options)

    # 覆盖navigator.webdriver属性
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    return driver


def human_like_actions(driver):
    """模拟人类操作行为，增加更多随机性和自然动作"""
    try:
        # 随机滚动页面
        for _ in range(random.randint(1, 3)):
            scroll_height = driver.execute_script("return document.body.scrollHeight")
            scroll_pos = random.randint(0, scroll_height)
            scroll_amount = get_random_scroll()

            # 模拟自然滚动：先向下滚动，再向上滚动一点
            driver.execute_script(f"window.scrollTo(0, {scroll_pos});")
            time.sleep(random.uniform(0.5, 1.0))
            driver.execute_script(f"window.scrollTo(0, {scroll_pos - random.randint(50, 200)});")
            time.sleep(random.uniform(0.2, 0.5))

        # 随机移动鼠标
        actions = ActionChains(driver)
        body = driver.find_element(By.TAG_NAME, 'body')

        # 创建更自然的鼠标移动路径
        for _ in range(random.randint(3, 6)):
            x_offset = random.randint(-200, 200)
            y_offset = random.randint(-200, 200)
            actions.move_to_element_with_offset(body, x_offset, y_offset).pause(random.uniform(0.1, 0.3))

        # 随机点击空白区域
        if random.random() < 0.4:  # 40%的概率点击空白区域
            actions.click().pause(random.uniform(0.2, 0.5))

        actions.perform()
        time.sleep(random.uniform(0.5, 1.5))

        return True
    except Exception as e:
        logging.error(f"模拟人类操作时出错: {str(e)}")
        return False


def login(driver, email, password):
    """执行登录操作，增强稳健性"""
    logging.info(f"正在使用账号 {email} 登录...")

    try:
        # 确保从登录页开始
        login_url = "https://contactout.com/login"
        if "login" not in driver.current_url:
            driver.get(login_url)
            time.sleep(get_random_wait_time(3, 5))

        # 模拟人类操作
        human_like_actions(driver)

        # 等待登录表单加载
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//input[@type="email"]'))
        )

        # 模拟人类输入速度
        email_input = driver.find_element(By.XPATH, '//input[@type="email"]')
        for char in email:
            email_input.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))  # 更自然的输入延迟

        # 随机暂停，模拟思考
        time.sleep(random.uniform(0.3, 0.8))

        password_input = driver.find_element(By.XPATH, '//input[@type="password"]')
        for char in password:
            password_input.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))

        # 随机暂停，模拟思考
        time.sleep(random.uniform(0.5, 1.2))

        # 模拟犹豫和最终决定
        if random.random() < 0.3:  # 30%的概率先删除一个字符再重新输入
            password_input.send_keys(Keys.BACK_SPACE)
            time.sleep(random.uniform(0.2, 0.5))
            password_input.send_keys(password[-1])
            time.sleep(random.uniform(0.1, 0.3))

        # 按回车键提交
        password_input.send_keys(Keys.RETURN)

        # 等待登录完成 - 增加更多检查点
        WebDriverWait(driver, 25).until(
            lambda d: "dashboard" in d.current_url or
                      d.find_elements(By.XPATH, '//*[contains(text(), "Invalid") or contains(text(), "invalid")]')
        )

        if "dashboard" in driver.current_url:
            logging.info("登录成功！")
            # 登录后等待更长时间，模拟用户查看仪表盘
            time.sleep(get_random_wait_time(6, 12))
            return True
        else:
            error_elements = driver.find_elements(By.XPATH,
                                                  '//*[contains(text(), "Invalid") or contains(text(), "invalid")]')
            if error_elements:
                error_msg = error_elements[0].text
                logging.error(f"登录失败: {error_msg}")
            else:
                logging.error("登录失败: 未知错误")
            return False

    except Exception as e:
        logging.error(f"登录过程中发生错误: {str(e)}")
        # 截屏保存错误状态
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        driver.save_screenshot(f"login_error_{timestamp}.png")
        return False


def logout(driver):
    """执行退出登录操作，增强稳健性"""
    logging.info("正在退出当前账号...")
    try:
        # 确保从个人资料页开始
        driver.get("https://contactout.com/profile")
        time.sleep(get_random_wait_time(3, 5))

        # 模拟人类操作
        human_like_actions(driver)

        # 等待退出按钮加载
        logout_btn = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, '//button[contains(text(), "Log out")]'))
        )

        # 模拟人类点击延迟和犹豫
        actions = ActionChains(driver)
        actions.move_to_element(logout_btn).pause(random.uniform(0.7, 1.2)).click().perform()

        # 等待退出完成
        WebDriverWait(driver, 15).until(
            lambda d: "login" in d.current_url or "contactout.com" in d.current_url
        )

        logging.info("退出成功！")
        # 退出后等待一段时间
        time.sleep(get_random_wait_time(4, 8))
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
        except Exception as ex:
            logging.error(f"直接访问登录页失败: {str(ex)}")
        return False


def scrape_data(driver, url, start_page=1, max_pages=50):
    """爬取指定URL的数据，增强稳健性和反检测，并实时存储数据"""
    company_names = []
    page_num = start_page
    pages_scraped = 0
    max_retries = 3
    session_valid = True

    # 创建文件名安全的URL部分
    url_safe = re.sub(r'\W+', '_', url)[:50]
    filename = f"ContactOut_{url_safe}_data.csv"

    # 检查文件是否存在，如果存在则读取已爬取的数据
    existing_data = set()
    if os.path.exists(filename):
        try:
            df_existing = pd.read_csv(filename)
            existing_data = set(df_existing['公司名称'].tolist())
            logging.info(f"已加载现有数据文件，包含 {len(existing_data)} 条记录")
        except Exception as e:
            logging.error(f"加载现有数据文件失败: {str(e)}")

    logging.info(f"\n开始爬取链接: {url}")
    logging.info(f"从第 {start_page} 页开始，计划爬取 {max_pages} 页")
    logging.info(f"数据将实时保存到: {filename}")

    while pages_scraped < max_pages and session_valid:
        retry_count = 0
        page_success = False
        page_companies = []

        while not page_success and retry_count < max_retries:
            try:
                logging.info(f"正在处理第 {page_num} 页...")

                # 构建分页URL
                if page_num == 1:
                    page_url = url
                else:
                    if "?" in url:
                        page_url = f"{url}&page={page_num}"
                    else:
                        page_url = f"{url}?page={page_num}"

                logging.info(f"访问: {page_url}")

                # 访问页面
                driver.get(page_url)

                # 随机等待时间，模拟人类浏览速度
                wait_time = get_random_wait_time(6, 12)
                time.sleep(wait_time)

                # 模拟人类操作 - 更复杂的交互
                for _ in range(random.randint(1, 3)):
                    human_like_actions(driver)

                # 检查是否仍在登录状态
                if "login" in driver.current_url:
                    logging.error("会话已过期，需要重新登录")
                    session_valid = False
                    break

                # 显式等待元素加载 - 使用更可靠的定位方式
                WebDriverWait(driver, 20).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.company-list div.company-item"))
                )

                # 获取公司名称
                company_elements = driver.find_elements(By.CSS_SELECTOR, "div.company-item div.company-name")
                page_companies = [company.text.strip() for company in company_elements] if company_elements else []

                if not page_companies:
                    if page_num > 1:
                        logging.info("没有找到公司数据，可能是最后一页")
                        page_success = True
                        pages_scraped = max_pages  # 结束爬取
                        break
                    raise Exception("第一页就没有找到任何公司数据")

                # 过滤掉已经存在的数据
                new_companies = [c for c in page_companies if c not in existing_data]
                if new_companies:
                    logging.info(
                        f"找到 {len(new_companies)} 家新公司: {[c.encode('ascii', errors='ignore').decode('ascii') for c in new_companies[:3]]}...")

                    # 实时保存新数据到CSV文件
                    df_new = pd.DataFrame(new_companies, columns=['公司名称'])
                    df_new['爬取时间'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    df_new['来源页码'] = page_num

                    # 追加模式写入文件
                    header = not os.path.exists(filename)  # 如果文件不存在，写入表头
                    df_new.to_csv(filename, mode='a', index=False, header=header)

                    # 更新已存在数据集合
                    existing_data.update(new_companies)
                    company_names.extend(new_companies)
                else:
                    logging.info("本页所有公司数据已存在，跳过")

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

                # 保存错误截图
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                driver.save_screenshot(f"page_error_p{page_num}_{timestamp}.png")

                if retry_count >= max_retries:
                    logging.error("已达到最大重试次数，跳过此页")
                    page_success = True  # 跳过此页继续下一页
                    page_num += 1
                else:
                    retry_wait = random.uniform(15, 30)
                    logging.info(f"等待 {retry_wait:.1f} 秒后重试...")
                    time.sleep(retry_wait)

        # 每爬取5页后备份数据
        if pages_scraped > 0 and pages_scraped % 5 == 0:
            # 创建备份文件
            backup_filename = f"backup/ContactOut_{url_safe}_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            if not os.path.exists('backup'):
                os.makedirs('backup')
            shutil.copy2(filename, backup_filename)
            logging.info(f"已创建数据备份: {backup_filename}")

            long_wait = random.uniform(25, 50)
            logging.info(f"已爬取 {pages_scraped} 页，休息 {long_wait:.1f} 秒...")
            time.sleep(long_wait)

            # 长时间休息后再次模拟人类操作
            human_like_actions(driver)

    logging.info(f"完成爬取，共爬取 {pages_scraped} 页数据，新增 {len(company_names)} 家公司数据")
    return company_names, page_num, session_valid


def main():
    driver = init_driver()
    all_companies = []
    current_account_index = 0
    progress = {}  # 记录每个URL的爬取进度
    cycle_count = 0  # 循环计数器

    # 加载进度文件（如果存在）
    progress_file = "crawling_progress.json"
    if os.path.exists(progress_file):
        try:
            with open(progress_file, 'r') as f:
                progress = json.load(f)
            logging.info(f"已加载进度文件: {progress}")
        except:
            logging.warning("进度文件加载失败，将重新开始")
            progress = {}

    # 初始化进度
    for url in TARGET_URLS:
        if url not in progress:
            progress[url] = {"current_page": 1, "completed": False}
        else:
            # 确保进度文件中的状态有效
            if "current_page" not in progress[url]:
                progress[url]["current_page"] = 1
            if "completed" not in progress[url]:
                progress[url]["completed"] = False

    try:
        while True:  # 无限循环，直到手动停止或达到最大循环次数
            cycle_count += 1
            logging.info(f"\n{'=' * 50}")
            logging.info(f"开始第 {cycle_count} 轮爬取周期")
            logging.info(f"计划爬取时长: {CONFIG['crawl_duration'] / 3600:.1f} 小时")
            logging.info(f"{'=' * 50}")

            # 记录开始时间
            start_time = time.time()

            # 重置账号索引
            current_account_index = 0

            while current_account_index < len(ACCOUNTS) and (time.time() - start_time) < get_timing(
                    CONFIG["crawl_duration"]):
                account = ACCOUNTS[current_account_index]
                logging.info(f"\n{'=' * 50}")
                logging.info(
                    f"开始处理账号: {account['email']} (第 {current_account_index + 1}/{len(ACCOUNTS)} 个账号)")
                logging.info(f"{'=' * 50}")

                # 登录
                if login(driver, account["email"], account["password"]):
                    # 遍历所有目标URL
                    for url in TARGET_URLS:
                        # 检查是否超时
                        if (time.time() - start_time) >= get_timing(CONFIG["crawl_duration"]):
                            logging.info("已达到本轮爬取时间限制，停止爬取")
                            break

                        if progress.get(url, {}).get("completed", False):
                            logging.info(f"\n链接 {url} 已完成，跳过")
                            continue

                        start_page = progress.get(url, {}).get("current_page", 1)
                        logging.info(f"\n开始处理链接: {url}")
                        logging.info(f"起始页码: {start_page}")

                        # 爬取数据
                        companies, next_page, session_valid = scrape_data(
                            driver,
                            url,
                            start_page=start_page,
                            max_pages=50  # 每个链接最多爬取50页
                        )

                        # 更新进度
                        if url not in progress:
                            progress[url] = {}
                        progress[url]["current_page"] = next_page

                        # 检查是否完成50页爬取
                        if next_page - start_page >= 50:
                            progress[url]["completed"] = True
                            logging.info(f"链接 {url} 已完成50页爬取")

                        all_companies.extend(companies)

                        # 保存当前URL的数据
                        if companies:
                            url_safe = re.sub(r'\W+', '_', url)[:50]
                            filename = f"ContactOut_{url_safe}_{account['email']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                            df = pd.DataFrame(companies, columns=['公司名称'])
                            df.to_csv(filename, index=False)
                            logging.info(f"链接 {url} 爬取数据已保存到: {filename}")
                        else:
                            logging.warning(f"链接 {url} 没有获取到数据")

                        # 保存进度
                        with open(progress_file, 'w') as f:
                            json.dump(progress, f)
                        logging.info(f"进度已保存到: {progress_file}")

                        # 检查是否需要重新登录
                        if not session_valid:
                            logging.warning("会话失效，需要重新登录")
                            break

                        # URL间等待
                        if url != TARGET_URLS[-1]:
                            wait_time = random.uniform(20, 40)
                            logging.info(f"等待 {wait_time:.1f} 秒后处理下一个链接...")
                            time.sleep(wait_time)

                    # 退出当前账号
                    if not logout(driver):
                        # 如果退出失败，尝试直接访问登录页
                        driver.get("https://contactout.com/login")
                        time.sleep(5)
                else:
                    logging.error(f"账号 {account['email']} 登录失败，跳过此账号")

                # 账号间等待
                current_account_index += 1
                if current_account_index < len(ACCOUNTS):
                    wait_time = random.uniform(120, 300)  # 等待2-5分钟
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
                logging.warning("本轮没有爬取到任何数据")

            # 检查是否达到最大循环次数
            if CONFIG["max_cycles"] > 0 and cycle_count >= CONFIG["max_cycles"]:
                logging.info(f"已达到最大循环次数 {CONFIG['max_cycles']}，程序将退出")
                break

            # 冷却时间
            cool_down_time = get_timing(CONFIG["cool_down"])
            logging.info(f"\n{'=' * 50}")
            logging.info(f"本轮爬取完成，开始冷却时间: {cool_down_time / 60:.1f} 分钟")
            logging.info(
                f"预计恢复时间: {(datetime.now() + timedelta(seconds=cool_down_time)).strftime('%Y-%m-%d %H:%M:%S')}")
            logging.info(f"{'=' * 50}")

            # 关闭浏览器以节省资源
            try:
                driver.quit()
                logging.info("浏览器已关闭以节省资源")
            except:
                logging.warning("关闭浏览器时发生错误")

            # 冷却倒计时
            remaining_time = cool_down_time
            while remaining_time > 0:
                mins, secs = divmod(remaining_time, 60)
                hours, mins = divmod(mins, 60)
                logging.info(f"冷却倒计时: {int(hours):02d}:{int(mins):02d}:{int(secs):02d}")
                time.sleep(min(60, remaining_time))  # 每分钟更新一次日志
                remaining_time -= 60

            # 重新初始化浏览器
            logging.info("冷却时间结束，重新初始化浏览器...")
            driver = init_driver()

    except KeyboardInterrupt:
        logging.info("\n用户手动中断程序执行")
    except Exception as e:
        logging.error(f"\n程序发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

        # 保存错误截图
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        driver.save_screenshot(f"fatal_error_{timestamp}.png")

    finally:
        # 保存进度
        with open(progress_file, 'w') as f:
            json.dump(progress, f)
        logging.info(f"最终进度已保存到: {progress_file}")

        # 关闭浏览器
        try:
            driver.quit()
            logging.info("浏览器已关闭")
        except:
            logging.warning("关闭浏览器时发生错误")


if __name__ == "__main__":
    main()