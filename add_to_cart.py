from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
from datetime import datetime

def create_screenshot(driver, step_name):
    """Создает скриншот с именем, содержащим timestamp и название шага"""
    if not os.path.exists("screenshots"):
        os.makedirs("screenshots")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshots/{timestamp}_{step_name}.png"
    driver.save_screenshot(filename)
    print(f"📸 Скриншот сохранен: {filename}")
    return filename

def setup_driver():
    """Настройка драйвера с дополнительными опциями"""
    options = webdriver.ChromeOptions()
    options.add_argument('--start-maximized')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Добавляем user-agent
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    print("🚀 Инициализирую Chrome драйвер...")
    
    try:
        # Используем менеджер для автоматической загрузки драйвера
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        # Изменяем свойство webdriver чтобы сайты не определяли автоматизацию
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    except Exception as e:
        print(f"❌ Ошибка при инициализации драйвера: {e}")
        raise

def add_first_product_to_cart():
    driver = None
    
    try:
        driver = setup_driver()
        
        print("\n📍 Шаг 1: Открываю страницу магазина...")
        driver.get("https://guru.qahacking.ru/index.php/magazin")
        
        # Ждем загрузки body
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        create_screenshot(driver, "01_страница_магазина_открыта")
        time.sleep(2)
        
        print("⏳ Ожидаю загрузки товаров...")
        # Ждем появления любого элемента, который может быть товаром
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//*[contains(@class, 'product') or contains(@class, 'item') or contains(@class, 'product')]"))
        )
        create_screenshot(driver, "02_товары_загружены")
        
        print("\n📍 Шаг 2: Выбираю первый товар...")
        # Ищем товары разными способами
        selectors = [
            ".product",
            ".item",
            "[class*='product']",
            ".product-layout",
            ".woocommerce-loop-product"
        ]
        
        products = []
        for selector in selectors:
            products = driver.find_elements(By.CSS_SELECTOR, selector)
            if products:
                print(f"✅ Найдено товаров с селектором '{selector}': {len(products)}")
                break
        
        if not products:
            # Если не нашли по CSS, пробуем по XPath
            products = driver.find_elements(By.XPATH, "//a[contains(@href, 'product')]")
            print(f"✅ Найдено товаров по ссылкам: {len(products)}")
        
        if not products:
            raise Exception("❌ Товары не найдены на странице")
        
        first_product = products[0]
        create_screenshot(driver, "03_перед_кликом_подробнее")
        
        # Ищем кнопку "Подробнее" или ссылку на товар
        details_found = False
        
        # Пробуем найти кнопку "Подробнее"
        details_selectors = [
            "//a[contains(text(), 'Подробнее')]",
            "//a[contains(text(), 'Подробно')]",
            "//a[contains(@class, 'button')]",
            "//a[contains(text(), 'Details')]"
        ]
        
        for selector in details_selectors:
            try:
                details_buttons = first_product.find_elements(By.XPATH, selector)
                if details_buttons:
                    print(f"🖱️ Нажимаю кнопку '{selector}'...")
                    details_buttons[0].click()
                    details_found = True
                    break
            except:
                continue
        
        # Если не нашли кнопку, кликаем на первую ссылку в товаре
        if not details_found:
            print("🖱️ Кликаю на первую ссылку в товаре...")
            links = first_product.find_elements(By.TAG_NAME, "a")
            if links:
                links[0].click()
                details_found = True
        
        if not details_found:
            raise Exception("❌ Не удалось найти элемент для перехода на страницу товара")
        
        print("\n📍 Шаг 3: Перехожу на страницу товара...")
        # Ждем загрузки новой страницы
        time.sleep(3)
        create_screenshot(driver, "04_страница_товара_загружена")
        
        print("\n📍 Шаг 4: Добавляю товар в корзину...")
        # Ищем кнопку добавления в корзину
        cart_selectors = [
            "//button[contains(text(), 'корзин')]",
            "//input[contains(@value, 'корзин')]",
            "//button[contains(@name, 'add-to-cart')]",
            "//button[contains(@class, 'add_to_cart')]",
            "//a[contains(text(), 'корзин')]",
            "//button[contains(text(), 'Cart')]",
            "//button[contains(text(), 'Add to cart')]",
            "//input[contains(@value, 'Add to cart')]"
        ]
        
        button_found = False
        for selector in cart_selectors:
            try:
                buttons = driver.find_elements(By.XPATH, selector)
                for button in buttons:
                    if button.is_displayed() and button.is_enabled():
                        print(f"🖱️ Нажимаю кнопку добавления в корзину...")
                        button.click()
                        button_found = True
                        break
                if button_found:
                    break
            except:
                continue
        
        if not button_found:
            # Пробуем найти по CSS селекторам
            css_selectors = [
                ".single_add_to_cart_button",
                "[name='add-to-cart']",
                ".add_to_cart_button",
                ".cart button",
                "button[type='submit']"
            ]
            
            for selector in css_selectors:
                try:
                    buttons = driver.find_elements(By.CSS_SELECTOR, selector)
                    for button in buttons:
                        if button.is_displayed() and button.is_enabled():
                            print(f"🖱️ Нажимаю кнопку добавления в корзину (CSS)...")
                            button.click()
                            button_found = True
                            break
                    if button_found:
                        break
                except:
                    continue
        
        if not button_found:
            raise Exception("❌ Не найдена кнопка добавления в корзину")
        
        print("\n📍 Шаг 5: Ожидаю подтверждения...")
        time.sleep(3)
        create_screenshot(driver, "05_товар_добавлен_в_корзину")
        
        print("\n✅ Товар успешно добавлен в корзину!")
        print("📁 Все скриншоты сохранены в папке 'screenshots/'")
        
    except Exception as e:
        print(f"\n❌ Произошла ошибка: {e}")
        if driver:
            create_screenshot(driver, "error_произошла_ошибка")
        
    finally:
        if driver:
            print("\n🔚 Закрываю браузер...")
            driver.quit()
            print("Браузер закрыт.")
            
if __name__ == "__main__":
    print("🎯 Начинаю автоматизацию добавления товара в корзину")
    print("=" * 60)
    add_first_product_to_cart()
    print("=" * 60)
    print("🏁 Автоматизация завершена")
