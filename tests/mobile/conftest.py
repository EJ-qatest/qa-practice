import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options


def start_app(app_package, app_activity):
    # steps that are the SAME for every app
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = "emulator-5554"
    options.app_package = app_package
    options.app_activity = app_activity
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    driver.implicitly_wait(10)
    return driver


@pytest.fixture
def settings_driver():
    driver = start_app("com.android.settings", ".Settings")
    yield driver
    driver.quit()


@pytest.fixture
def demo_app_driver():
    driver = start_app("com.saucelabs.mydemoapp.android", ".view.activities.SplashActivity")
    yield driver
    driver.quit()
