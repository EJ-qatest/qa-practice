import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from pages.android_settings import SettingsScreen 





def test_open_network_settings(settings_driver):
    settings = SettingsScreen(settings_driver)
    settings.open_item("Network")
    assert settings.is_showing("Internet")

def test_open_display_settings(settings_driver):
    settings = SettingsScreen(settings_driver)
    settings.open_item("Display")
    assert settings.is_showing("Display size")

def test_open_accessibility_settings(settings_driver):
    settings = SettingsScreen(settings_driver)
    settings.scroll_to("Accessibility").click()
    assert settings.is_showing("TalkBack")

def test_open_sound_vibration_settings(settings_driver):
    settings = SettingsScreen(settings_driver)
    settings.open_item("Sound & vibration")
    assert settings.is_showing("Media volume")

"""#def test_search_settings(settings_driver):
    # tap the search bar, found by its ID
    settings_driver.find_element(AppiumBy.ID, "com.android.settings:id/search_bar_title").click()
    # find the text box (EditText) on the search screen
    search_box = settings_driver.find_element(AppiumBy.CLASS_NAME, "android.widget.EditText") 
    # type "bright" into it
    search_box.send_keys("bright") 
    # check "Brightness" is showing in the results
    brightness = settings_driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Brightness")')
    assert brightness.is_displayed()"""

def test_search_settings(settings_driver):
    settings = SettingsScreen(settings_driver)
    settings.search("bright")
    #check "Brightness" is showing
    assert settings.is_showing("Brightness")

def test_search_wifi(settings_driver):
    settings = SettingsScreen(settings_driver)
    settings.search("wifi")
    assert settings.is_showing("Use Wi-Fi")
    


    

