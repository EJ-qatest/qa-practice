# Lesson 9: tests that use Page Objects
# Read it first. Guess. Then run it.

from playwright.sync_api import Page, expect
from pages import LoginPage, InventoryPage, CheckoutPage, CartPage,ProductPage
import pytest
from pages.saucedemo import BASE_URL



def test_locked_out_user_sees_error(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("locked_out_user")
    expect(login_page.error_message).to_contain_text("locked out")


def test_login_with_no_password(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user", password="")
    expect(login_page.error_message).to_contain_text("Password is required")

@pytest.mark.smoke 
def test_add_backpack_shows_badge(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    expect(inventory.cart_badge).to_have_text("1")


def test_remove_backpack_hides_badge(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    expect(inventory.cart_badge).to_have_text("1")
    inventory.remove_backpack_from_cart()
    expect(inventory.cart_badge).not_to_be_visible()
@pytest.mark.smoke 
def test_login_works(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")
    expect(page).to_have_url(f"{BASE_URL}/inventory.html")

def test_sort_price_low_to_high(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.sort_by("lohi")
    price_list = inventory.product_prices.all_inner_texts()

    numbers = []
    for price in price_list:
        number = float(price.replace("$", ""))
        numbers.append(number)
        
    assert len(numbers) == 6, f"Expected 6 prices, found {len(numbers)}"
    assert numbers == sorted(numbers), f"Prices not sorted low to high: {numbers}"

def test_sort_price_high_to_low(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.sort_by("hilo")
    price_list = inventory.product_prices.all_inner_texts()

    numbers = []
    for price in price_list:
        number = float(price.replace("$", ""))
        numbers.append(number)
        
    assert len(numbers) == 6, f"Expected 6 prices, found {len(numbers)}"
    assert numbers == sorted(numbers, reverse=True), f"Prices not sorted high to low: {numbers}"

def test_sort_name_z_to_a(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.sort_by("za")
    names_list = inventory.product_names.all_inner_texts()
    
    assert len(names_list) == 6, f"Expected 6 names, found {len(names_list)}"
    assert names_list == sorted(names_list, reverse=True), f"names not sorted Z to A: {names_list}"  
@pytest.mark.smoke 
def test_checkout_backpack(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    expect(inventory.cart_badge).to_have_text("1")
    inventory.open_cart()

    cart = CartPage(page)
    expect(cart.title).to_have_text("Your Cart")
    cart.start_checkout()

    checkout = CheckoutPage(page)
    checkout.fill_details("Tester1", "Salivan", "94562")
    checkout.finish_order()
    expect(checkout.complete_header).to_have_text("Thank you for your order!")
   
    
def test_logout_works(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.logout()
    expect(login_page.login_button).to_be_visible()

def test_cart_is_empty(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.open_cart()

    cart = CartPage(page)
    expect(cart.title).to_have_text("Your Cart")
    expect(cart.item_names).to_have_count(0)
    
def test_two_items_show_badge_2(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    inventory.add_bike_light_to_cart()
    expect(inventory.cart_badge).to_have_text("2")

def test_checkout_without_first_name_shows_error(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    inventory.open_cart()

    cart = CartPage(page)
    expect(cart.title).to_have_text("Your Cart")
    cart.start_checkout()

    checkout = CheckoutPage(page)
    checkout.fill_details("", "Salivan", "94562")
    expect(checkout.error_message).to_contain_text("First Name is required")

def test_product_info(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.backpack_page()          # the method you just made

    product = ProductPage(page)
    expect(product.back_button).to_be_visible()
    expect(product.name).to_have_text("Sauce Labs Backpack")
    expect(product.price).to_have_text("$29.99")
    expect(product.description).to_be_visible()


def test_back_to_products_keeps_cart(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.backpack_page()

    product = ProductPage(page)
    expect(product.back_button).to_be_visible()     # prove we're on details page
    product.add_to_cart()
    product.go_back()

    expect(page).to_have_url(f"{BASE_URL}/inventory.html")         # prove we're back on the list
    expect(inventory.cart_badge).to_have_text("1")
    expect(inventory.backpack_remove_button).to_have_text("Remove")


def test_continue_shopping_keeps_cart(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    inventory.open_cart()

    cart = CartPage(page)
    expect(cart.title).to_have_text("Your Cart")     # prove we're on the cart
    cart.continue_shopping()

    expect(page).to_have_url(f"{BASE_URL}/inventory.html")          # prove we're back on the list
    expect(inventory.cart_badge).to_have_text("1")
    expect(inventory.backpack_remove_button).to_have_text("Remove")

def test_cancel_checkout_returns_to_cart(page: Page):
    # log in as standard_user
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")
    # add the backpack, open the cart
    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    inventory.open_cart()
    # prove you're on the cart, start checkout
    cart = CartPage(page)
    expect(cart.title).to_have_text("Your Cart")
    cart.start_checkout()
    checkout = CheckoutPage(page)
  
    # click Cancel
    checkout.cancel()
    # prove you're back on the cart (URL)
    expect(page).to_have_url(f"{BASE_URL}/cart.html")
    # check the backpack is still in the cart
    expect(cart.item_names).to_have_text("Sauce Labs Backpack")


def test_cancel_at_overview_returns_to_inventory(page: Page):
    #Login using satndard_user
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")
    #Add the backpack,open the cart
    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    inventory.open_cart()
    #prove you are on cart, start checkout
    cart = CartPage(page)
    expect(cart.title).to_have_text("Your Cart")
    cart.start_checkout()
    #fill checkout info, click checkout
    checkout = CheckoutPage(page)
    checkout.fill_details("qw", "we", "94563")
    
    #prove your are on overview page
    expect(page).to_have_url(f"{BASE_URL}/checkout-step-two.html")
    checkout.cancel()
    
    #prove your are on inventory page
    expect(page).to_have_url(f"{BASE_URL}/inventory.html")
    # check the backpack is still in the cart
    expect(inventory.cart_badge).to_have_text("1")
    expect(inventory.backpack_remove_button).to_have_text("Remove")


def test_standard_user_sees_correct_backpack_price(page: Page):
    # log in as standard_user
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")
    # check the first product price is $29.99
    inventory = InventoryPage(page)
    expect(inventory.product_prices.first).to_have_text("$29.99")


@pytest.mark.xfail(raises=AssertionError, reason="BUG-004: visual_user prices are random and change every login")
def test_visual_user_sees_correct_backpack_price(page: Page):
    # log in as visual_user
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("visual_user")
    # check the first product price is $29.99
    inventory = InventoryPage(page)
    expect(inventory.product_prices.first).to_have_text("$29.99")
    
    
    
def test_standard_user_logins_cart_badge_zero(page: Page):
    # log in as standard_user
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    expect(page).to_have_url(f"{BASE_URL}/inventory.html")
    expect(inventory.product_names.first).to_be_visible()
    expect(inventory.cart_badge).not_to_be_visible()

@pytest.mark.xfail(raises=AssertionError, reason = "BUG-003 is the cart shared between users")
def test_visual_user_cart_badge_leaks_to_next_user(page: Page):
    # log in as visual_user
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("visual_user")

    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    expect(inventory.cart_badge).to_be_visible()
    inventory.logout()
    
    #login as standard_user
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    expect(page).to_have_url(f"{BASE_URL}/inventory.html")
    expect(inventory.product_names.first).to_be_visible()
    expect(inventory.cart_badge).not_to_be_visible()
   
    #Automate this: when a user sorts the product list by Name (A to Z), the first product should be Sauce Labs Backpack and the last product should be Test.allTheThings() T-Shirt (Red).    
   
def test_product_sort_sequence(page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.sort_by("za")
    expect(inventory.product_names.first).to_have_text("Test.allTheThings() T-Shirt (Red)")
    inventory.sort_by("az")
    expect(inventory.product_names.first).to_have_text("Sauce Labs Backpack") 
    names_list = inventory.product_names.all_inner_texts()
    
    assert len(names_list) == 6, f"Expected 6 names, found {len(names_list)}"
    assert names_list == sorted(names_list), f"names not sorted A to Z: {names_list}"
    expect(inventory.product_names.first).to_have_text("Sauce Labs Backpack")
    expect(inventory.product_names.last).to_have_text("Test.allTheThings() T-Shirt (Red)")
    

@pytest.mark.smoke 
def test_removing_product_update_cart_badge(page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")

    inventory = InventoryPage(page)
    inventory.add_backpack_to_cart()
    inventory.add_bike_light_to_cart()
    expect(inventory.cart_badge).to_have_text("2")
    inventory.open_cart()
    cart = CartPage(page)
    expect(cart.title).to_have_text("Your Cart")
    cart.remove_backpack_from_cartpage()
    expect(cart.item_names).to_have_text("Sauce Labs Bike Light")
    expect(cart.item_names).to_have_count(1)
    expect(inventory.cart_badge).to_have_text("1")

@pytest.mark.parametrize("username", ["standard_user", "visual_user", "performance_glitch_user", "problem_user"])
def test_user_can_log_in(page: Page, username):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(username)
    expect(page).to_have_url(f"{BASE_URL}/inventory.html")

def test_reset_app_state_clears_cart(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")
    inventory = InventoryPage(page)
    expect(page).to_have_url(f"{BASE_URL}/inventory.html")
    inventory.add_backpack_to_cart()
    inventory.add_bike_light_to_cart()
    expect(inventory.cart_badge).to_have_text("2")
    inventory.reset_app_state()
    expect(inventory.cart_badge).not_to_be_visible()

@pytest.mark.xfail(raises=AssertionError, reason="BUG-006: Clicking reset app state doesn't reset add to cart button")
def test_reset_app_state_resets_add_to_cart_buttons(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user")
    inventory = InventoryPage(page)
    expect(page).to_have_url(f"{BASE_URL}/inventory.html")
    inventory.add_backpack_to_cart()
    expect(inventory.cart_badge).to_have_text("1")
    inventory.reset_app_state()
    expect(inventory.backpack_add_button).to_contain_text("Add to cart")
    




    
    
    
    
    
    
    
    

    
    
    
    
