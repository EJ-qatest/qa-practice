import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from pages.mydemoapp import LoginScreen, ProductsScreen, ProductScreen, CartScreen, ShippingScreen, PaymentScreen, ReviewScreen, CompleteScreen
PKG = "com.saucelabs.mydemoapp.android:id/"





def test_login_works(demo_app_driver):
    login_screen = LoginScreen(demo_app_driver)
    login_screen.open()
    assert login_screen.is_open()
    login_screen.login("bod@example.com")
    products_screen = ProductsScreen(demo_app_driver)
    assert products_screen.is_open()
   

def test_locked_out_user_sees_error(demo_app_driver):
    login_screen = LoginScreen(demo_app_driver)
    login_screen.open()
    assert login_screen.is_open()
    login_screen.login("alice@example.com")
    assert login_screen.locked_out()


def checkout_one_product(demo_app_driver):
    # log in as bod@example.com (LoginScreen: open, then login)
    login_screen = LoginScreen(demo_app_driver)
    login_screen.open()
    assert login_screen.is_open()
    login_screen.login("bod@example.com")
    # open the first product, then add it to the cart
    products_screen = ProductsScreen(demo_app_driver)
    products_screen.open_first_product()
    product = ProductScreen(demo_app_driver)
    product.add_to_cart()
    # open the cart, then proceed to checkout
    products_screen.open_cart()
    cart = CartScreen(demo_app_driver)
    cart.proceed_to_checkout()
    
    # prove the shipping screen is open, then fill the address (use your Rebecca T data)
    shipping = ShippingScreen(demo_app_driver)
    assert shipping.is_open()
    shipping.fill_address('rebecca','214fsdkfndksj','Dumont', 'California', '98452','United States')
    # prove the payment screen is open, then fill the card
    payment = PaymentScreen(demo_app_driver)
    assert payment.is_open()
    payment.fill_card('rebecae', '234523432423432', '05/29', '234')
    # place the order on the review screen
    review_screen = ReviewScreen(demo_app_driver)
    assert review_screen.is_open()
    review_screen.place_order()
    # prove Checkout Complete is showing
    complete_screen = CompleteScreen(demo_app_driver)
    assert complete_screen.is_open()

def test_checkout_completes(demo_app_driver):
    # control: a normal checkout works
    checkout_one_product(demo_app_driver)


@pytest.mark.xfail(raises=AssertionError, reason="MOBILE-BUG-001: Back after checkout allows placing the same order again")
def test_back_after_checkout_does_not_allow_reorder(demo_app_driver):
    checkout_one_product(demo_app_driver)
    # press the phone's Back button
    demo_app_driver.back()
    # check the Review screen is NOT showing again
    review_screen = ReviewScreen(demo_app_driver)
    assert not review_screen.is_open()

def test_add_multiple_item_cartbadge(demo_app_driver):
    login_screen = LoginScreen(demo_app_driver)
    login_screen.open()
    assert login_screen.is_open()
    login_screen.login("bod@example.com")
    products_screen = ProductsScreen(demo_app_driver)
    products_screen.open_first_product()
    product = ProductScreen(demo_app_driver)
    product.tap_plus(2)
    product.add_to_cart()
    assert products_screen.cart_badge() == "3"
    
    
    
    
    

    
    
   

    
