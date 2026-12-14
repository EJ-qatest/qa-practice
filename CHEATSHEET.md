# QA Automation Cheat Sheet
Look things up here instead of memorizing. Nobody remembers code word for word.

---

## Start of every session
```bash
cd ~/qa-practice
source venv/bin/activate
```
Prompt should show `(venv) ... qa-practice %`

## Running tests
```bash
pytest -v                                            # run the WHOLE portfolio suite (pytest.ini -> tests/)
pytest tests/web -v                                  # run a folder, list each test
pytest tests/web/test_saucedemo.py -k cancel -v      # one file, only tests with "cancel" in the name
pytest tests/web -v --headed --slowmo 500            # watch the browser
```
- **Check the COUNT**, not just green. A misnamed test (`check_...` instead of `test_...`) is silently skipped.
- **FAILED** = the test's check failed. **ERROR** = setup (a fixture) broke before the test started.
- **Unsaved file?** pytest runs what's SAVED. Look for the dot on the VS Code tab. Cmd+S.

---

## Lesson 6 - Helper function
**What:** steps written once, called by name.
**When:** the same steps appear in many tests.
```python
def login(page: Page, username: str):
    page.goto("https://www.saucedemo.com")
    page.locator("[data-test='username']").fill(username)
    page.locator("[data-test='password']").fill("secret_sauce")
    page.locator("[data-test='login-button']").click()

def test_locked_out(page: Page):
    login(page, "locked_out_user")      # "locked_out_user" fills the `username` slot
```
- Name doesn't start with `test_`, so pytest won't run it as a test.
- `username` (no quotes) = the variable. `"username"` (quotes) = the literal word.

---

## Lesson 7 - Fixture
**What:** setup pytest runs BEFORE a test, then hands the result to the test.
**When:** many tests need the same starting point (e.g. already logged in).
```python
import pytest

@pytest.fixture
def logged_in_page(page: Page):          # a fixture can ask for another fixture (page)
    login(page, "standard_user")
    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
    return page                          # hand it to the test

def test_badge(logged_in_page: Page):    # ask for it by NAME in the parentheses
    ...
```
- Each test gets its OWN fresh run of the fixture (tests stay independent).
- **Don't** use it when login itself is what you're testing (login test, locked-out user, no password).

---

## Lesson 8 - conftest.py
**What:** a file named exactly `conftest.py`. Fixtures in it are available to EVERY test file in that folder.

| Thing | Shared automatically? |
|-------|----------------------|
| Fixtures (names in a test's parentheses) | YES - pytest finds them |
| Imports (`Page`, `expect`) | NO - every file needs its own |
| Helper functions (`login`) | NO - `from conftest import login` |

Every test file starts with:
```python
from playwright.sync_api import Page, expect
```

---

## Lesson 9 - Page Object
**What:** one class per page holding its selectors (with clear names) and actions.
**When:** the same selectors show up across many tests. Change a selector in ONE place.
```python
class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.login_button = page.locator("[data-test='login-button']")
    def login(self, username, password="secret_sauce"):   # default value
        ...

def test_x(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("standard_user", password="")         # override the default
```
- `self` = "this page object's own ..." (`self.login_button` = this login page's login button).

### Page Object RECIPE (structure never changes - only names + selectors do)
```python
class ____Page:                          # 1. page name + "Page"
    def __init__(self, page: Page):      # 2. this exact line
        self.page = page                 # 3. ALWAYS this exact line
        self.____ = page.locator("...")  # 4. one line per element (name = what it IS)

    def ____(self):                      # 5. one block per action (name = a VERB)
        self.____.click()                #    use the names from step 4, with self.
```
- Selectors = things (`cart_link`, `login_button`). Actions = verbs (`open_cart`, `login`). Never the same name for both.
- In a test: `cart = CartPage(page)` builds one. Inside the class, that same object is called `self`.


---

---

## Lesson 10 - API testing (no browser)
```python
import requests
BASE_URL = "https://jsonplaceholder.typicode.com"

response = requests.get(f"{BASE_URL}/users/1")              # Read
response = requests.post(f"{BASE_URL}/posts", json=data)    # Create
response = requests.put(f"{BASE_URL}/posts/1", json=data)   # Update
response = requests.delete(f"{BASE_URL}/posts/1")           # Delete

assert response.status_code == 200
user = response.json()            # server's JSON -> Python dictionary
assert user["name"] == "Leanne Graham"
assert "id" in created            # key exists (value chosen by server)
```
| Code | Meaning |
|------|---------|
| 200 | OK |
| 201 | Created |
| 400 | Bad request (you asked wrong) |
| 401/403 | Not logged in / not allowed |
| 404 | Not found |
| 500 | Server broke |

**Rule:** 2xx = good, 4xx = you asked wrong, 5xx = server broke.

**Dictionary** = labeled data, lives in a variable (NOT a file): `{"title": "Hi", "userId": 1}`. Read a value with `d["title"]`.
A JSON page in the browser is just the server's ANSWER - nothing is saved to your computer.

---

## Lesson 11 - Git (save points)
**Every session, at the end:**
```bash
git status                       # what changed? (red = not staged, green = staged)
git diff                         # exactly what changed (+ added, - removed). q to exit
git add .                        # stage everything (except .gitignore list)
git commit -m "what I did"       # seal the save point with a message
git log --oneline                # see history
git push                         # upload to GitHub
```
- My repo: https://github.com/EJ-qatest/qa-practice
- Password prompts show NOTHING when you paste - paste once, press Enter.
- GitHub token (`ghp_...`) = Terminal password. Never share it. Expires in 90 days - make a new one then.
- `.gitignore` lists what Git skips (venv/, __pycache__/, .DS_Store).
- **Git** = save points on your Mac. **GitHub** = online copy others can see.
- Commit messages say WHAT changed: "Add API tests for update + delete", not "stuff".

---

## Lesson 12 - CI with GitHub Actions
- **CI** = a cloud computer runs my tests automatically on every `git push`.
- Recipe lives in `.github/workflows/tests.yml`. Tool list lives in `requirements.txt`.
- Each run = a brand-new empty Ubuntu computer -> it must install everything.
- See results: GitHub repo -> **Actions** tab. Green check = passed, red X = failed.
- Pushing workflow files needs a token with the **workflow** permission (classic: tick `workflow`; fine-grained: Workflows = Read and write).
- **Warnings/notices are FYI, not failures.** Check the green/red status and the `X passed` line.
- I choose what CI runs on purpose (only real pytest tests, no duplicate file names, no visible-browser scripts).

---

## Lesson 14 - Evidence: screenshots + reports
```bash
pytest -v --screenshot only-on-failure      # PNG of the page when a test fails -> test-results/
pytest ... -v --html=report.html --self-contained-html         # one shareable HTML report (pip install pytest-html)
open report.html
```
- **Triage with the screenshot:** does the page show what the test expected? If the page is right -> the TEST is wrong. If the page is wrong -> real bug.
- In CI, `actions/upload-artifact` saves report + screenshots. `if: always()` = save them EVEN when tests fail (that's when you need them).
- Download from: Actions -> the run -> bottom of page -> **Artifacts**.

---

## Lesson 15 - Flaky tests
- **Flaky** = passes sometimes, fails sometimes, same code. Automation's "can't reproduce".
- **Always fails** = consistently broken (easier: there's a clear cause). **Sometimes fails** = flaky (dangerous: people start ignoring red).
- Common causes: **timing**, **leftover state**, **changing data**, **unreliable outside systems**.
- `pytest ... --count=10` (pip install pytest-repeat) = run each test 10x. Prove a fix by running it MANY times.
- `.count()` and `all_inner_texts()` don't wait -> use `expect(...).to_have_count(n)` and wait for the new page first.
- Outside-system flakiness: retry (band-aid), more time, fake the server (mocking), or **report it** - sometimes the flaky test is telling the truth about a flaky product.

---

## Known bugs: xfail
```python
@pytest.mark.xfail(reason="BUG-002: Add to cart broken for some products (problem_user)")
def test_problem_user_can_add_bolt_tshirt(page: Page): ...
```
- **xfailed** = failed as expected (known bug) -> suite stays green.
- **XPASS** = it unexpectedly PASSED -> the bug may be fixed! Go check.
- **Danger:** xfail hides ANY failure, including a broken test (wrong selector...). Always pair it with a **control test** (same steps, user where it works) that must PASS.
- A test hanging ~30 s usually means a selector that matches nothing.

---

## Checks (expect)
| Check | Passes when |
|-------|-------------|
| `to_have_text("x")` | text is EXACTLY x |
| `to_contain_text("x")` | text INCLUDES x (skip decoration, keep meaning) |
| `to_be_visible()` / `not_to_be_visible()` | on screen / gone |
| `to_have_count(n)` | exactly n matching elements (waits + retries) |
| `expect(page).to_have_url("...")` | page address matches |

## Hard-won lessons
- A test only catches what you **check**. No `assert`/`expect` = no test. `print` never fails.
- **Container vs item:** `...-container` / `...-list` selectors grab the whole box, not one thing.
- **Timing:** after a click that changes pages, wait for something only on the NEW page (e.g. heading "Your Cart"), not just the URL. **Never** use fixed delays.
- **Empty list counts as "sorted".** Check the count too.
- `.click()` returns nothing - never save a click into a variable.
- **Failure messages only run when a check fails.** A wrong variable name inside `f"..."` hides until the worst moment. Re-read messages after renaming things.


## Repo structure (Nov 3)
```
pages/          Page Objects (saucedemo.py) - __init__.py lets tests do `from pages import LoginPage`
tests/web/      UI tests          tests/api/   API tests
bug-reports/    reports + evidence/
learning/       old lessons + practice (NOT run by `pytest`)
pytest.ini      testpaths = tests, pythonpath = .
```
Run learning files on purpose: `pytest learning/lessons/lesson-09/test_memory.py -v`
Run a demo/script (no test_ functions): `python3 learning/practice/tester_demo.py`

## Commands to look up (don't memorize)
- `mkdir -p a/b/c` - make nested folders
- `git mv OLD NEW` - move/rename a file and keep its git history
- `git config http.postBuffer 524288000` - fix "RPC failed; HTTP 400" on big pushes
- Stuck at `quote>` / `dquote>` in terminal = unclosed quote -> Ctrl+C

## Known-bug tests (xfail)
```python
import pytest

@pytest.mark.xfail(raises=AssertionError, reason="BUG-003: ...")
def test_...(page: Page):
```
- `raises=AssertionError` - a typo/crash shows FAILED instead of hiding as xfail
- It does NOT catch a missing `()` - the click silently never happens
- Always pair with a control test that passes
- "not visible" checks: first wait for something that SHOULD be there (`expect(inventory.product_names.first).to_be_visible()`)


## Mobile setup (Nov 4) - Appium + Android
```
# Before a mobile session:
# 1. Android Studio > Device Manager > Play (starts the Pixel 8 Pro emulator)
adb devices          # should list emulator-5554  device
appium               # start the Appium server (port 4723) - leave it running, Ctrl+C to stop
appium -v            # check version (3.9.0)
appium driver list --installed   # should show uiautomator2@8.7.3
```
- Env vars live in `~/.zshrc` (ANDROID_HOME, PATH, JAVA_HOME). New terminal picks them up.
- My Homebrew is an old Intel copy - don't use it; use official installers.
- Driver version MUST match Appium: Appium 3.x -> uiautomator2 8.x (9.x needs Appium 4). If you see a yellow WARN about peer dependency:
  `appium driver uninstall uiautomator2` then `appium driver install uiautomator2@8.7.3`

### Finding things for mobile tests
- **Element text** = the words on the emulator screen. Copy EXACTLY (case + spaces). `textContains` is case-sensitive.
  `'new UiSelector().textContains("Display size")'`
- **App package/activity** = open the app on the emulator, then run:
  `adb shell dumpsys window | grep mCurrentFocus`
  -> `com.android.settings/com.android.settings.Settings` = app_package / app_activity (`.Settings` = shorthand)
- Run `adb`/`pytest` in the venv tab, NOT the tab where `appium` is running.
- `NoSuchElementException` = not found in 10s: text doesn't match / needs scroll / wrong screen.
- Mobile tests run only on my Mac. CI skips them (`--ignore=tests/mobile`).

### Naming: variable name vs text
| Writing... | Example | Rule |
|---|---|---|
| Class | `SettingsScreen` | CamelCase |
| Variable / method | `settings`, `open_item` | lowercase_with_underscores |
| Text in quotes | `"Display size"` | copy EXACTLY from the screen |
- `.click()` = tap/click something. `.get()` = fetch data (API). Appium check: `x.is_displayed()`; Playwright: `expect(x).to_be_visible()`
- Scroll to an item below the fold: `settings.scroll_to("Accessibility").click()` (UiScrollable template in SettingsScreen)
- Debug "not found": `print("X" in driver.page_source)` + run with `-s` to see prints. Flaky? `--count=5`

### Appium Inspector (DevTools for phones)
- Start emulator + `appium` first. Inspector: host 127.0.0.1, port 4723, path /
- Capabilities JSON (same as my fixture - don't paste the word "json"):
  `{"platformName": "Android", "appium:automationName": "UiAutomator2", "appium:deviceName": "emulator-5554", "appium:appPackage": "com.android.settings", "appium:appActivity": ".Settings"}`
- Click an element in the screenshot -> Selected Element shows text / resource-id / content-desc / class
- Pick the UNIQUE one: `android:id/title` is shared by every row (bad) -> use text. `...:id/search_bar_title` is unique (good) -> use ID:
  `driver.find_element(AppiumBy.ID, "com.android.settings:id/search_bar_title")`

### Typing + IDs (Nov 12)
```python
driver.find_element(AppiumBy.ID, "com.android.settings:id/search_bar_title").click()
box = driver.find_element(AppiumBy.CLASS_NAME, "android.widget.EditText")   # the only text box
box.send_keys("bright")          # like Playwright .fill()
settings.search("bright")        # my Page Object method
```
- Type `bright`, check `Brightness` -> otherwise is_showing could find MY OWN typing in the box (false pass)
- Page Object methods DO things; tests CHECK things.
- Inspector + pytest can't both control the emulator. Close Inspector session first.
- After sort/click: `expect(...first)` WAITS; `all_inner_texts()` does NOT -> expect first, then grab the list.

### App's launcher activity (the "front door") - Nov 16
- `adb shell cmd package resolve-activity --brief <package>` -> the activity Appium must start with
- `dumpsys window | grep mCurrentFocus` = the screen you're ON now (may not be startable!)
- Error "Permission Denial ... not exported" = you used an inner screen -> use the launcher activity instead

### My Demo App IDs (prefix: com.saucelabs.mydemoapp.android:id/) - found by me in Inspector, Nov 18
| Screen | Element | ID |
|---|---|---|
| Products | title / product image / cart icon | productTV / productIV / cartIV |
| Product | Add to cart | cartBt |
| Cart | Proceed To Checkout | cartBt (same ID reused!) |
| Shipping | title | checkoutTitleTV |
| Shipping | name / address1 / address2 / city / state / zip / country | fullNameET / address1ET / address2ET / cityET / stateET / zipET / countryET |
| Shipping | To Payment | paymentBtn |
| Payment | title | enterPaymentTitleTV |
| Payment | name / card / expiry / CVV | nameET / cardNumberET / expirationDateET / securityCodeET |
| Payment | Review Order | paymentBtn (reused) |
| Review | Place Order | paymentBtn (reused) |
| Login | menu / title / user / pass / button | menuIV / loginTV / nameET / passwordET / loginBtn |
- Same ID on different screens -> ALWAYS prove which screen you're on first (title check).
- Phone Back button = `driver.back()` (no ID needed)

### Nov 19 additions
- `adb: device unauthorized` -> `adb kill-server` then `adb start-server` then `adb devices` (still bad? Device Manager > ... > Cold Boot Now)
- Inspector frozen? End Session (X) -> Start Session -> navigate -> refresh. Save caps with "Save As..."
- Loop: `for i in range(times):` repeats the indented lines
- Read an element's words: `element.text`; compare with `==` (one `=` stores, two `==` compares)
- Badge `cartTV` only exists when the cart has items

### Git branches + pull requests (Nov 23) - how teams work
```
git checkout -b my-change          # 1. new branch (-b = create). Without -b = switch to existing
git branch                         #    * shows which branch I'm on
# ...edit + save...
git add .
git commit -m "Describe the change"   # 2. commit on the branch
git push -u origin my-change       # 3. first push of a new branch (after that: git push)
# 4. GitHub: Compare & pull request -> title + why -> Create -> check "Files changed" (red - / green +)
# 5. Merge pull request -> Confirm -> Delete branch
git checkout main                  # 6. back to main on my Mac
git pull                           #    download the merged change (opposite of push)
git branch -d my-change            #    optional: delete the local branch
```
- VS Code terminal: View > Terminal (Ctrl + `). Clicking a file in the sidebar OPENS it - don't open venv/bin files.

### Data-driven tests: parametrize (Nov 30)
```python
@pytest.mark.parametrize("username", ["standard_user", "visual_user", "problem_user"])
def test_user_can_log_in(page: Page, username):   # username gets each value in turn
    ...login_page.login(username)...
```
- One test, many inputs -> each runs (and passes/fails) separately: test_x[chromium-visual_user]
- Add a case = add one word to the list
- `git branch -m new-name` = rename the current branch

### Markers: smoke vs regression (Nov 30)
- Register in pytest.ini under `markers =`; tag with `@pytest.mark.smoke` above def (file needs `import pytest`)
- `pytest -m smoke -v` (only smoke) | `pytest -m "not smoke" -v` | `pytest -v` (everything = regression)
- Smoke = smallest set that says "app is alive" - ask: "if only this failed, would we stop everything?"
- Branch names: no spaces (add-markers). Commit messages: say WHAT changed ("Add smoke markers to 6 critical tests")

### Stage 4 challenges I've done (requirement -> test)
| Date | Requirement (one sentence) | My test |
|---|---|---|
| Nov 12 | Sort by Name (A to Z): first = Sauce Labs Backpack, last = Test.allTheThings() T-Shirt (Red) | `test_product_sort_sequence` (sorts Z-A first to prove the sort works) |
| Nov 17 | Add Backpack + Bike Light, open cart, remove Backpack on the cart page -> only Bike Light left, badge 1 | `test_removing_product_update_cart_badge` |
| Nov 19 | (Android) Product page: set quantity to 3 with +, Add to cart -> badge shows 3 | `test_add_multiple_item_cartbadge` (qty starts at 1 -> tap + twice) |
**Stage 4 rules:** write it in the right test file; allowed = my Page Objects, my existing tests, DevTools / Appium Inspector for missing locators; no asking for the first 10 minutes; I choose the test name + run command.

### Environment config (Nov 30)
- `pages/saucedemo.py`: `import os` + `BASE_URL = os.getenv("BASE_URL", "https://www.saucedemo.com")` (default if not set)
- Tests: `from pages.saucedemo import BASE_URL` then `f"{BASE_URL}/inventory.html"` (keep the page name!)
- Run against another env: `BASE_URL=https://staging.example.com pytest -v`
- After ANY refactor: run all tests -> same result = refactor OK
- Good PR description: WHAT changed, WHY, HOW to use/test it
- VS Code: Find & Replace in file = Cmd+Option+F; go to line = Ctrl+G

### Interview answers in plain words (Dec 1)
**CRUD** = the 4 basic things you do with data: **C**reate (POST), **R**ead (GET), **U**pdate (PUT), **D**elete (DELETE).
"Full CRUD" = I tested all 4 (test_create_post, test_get_one_user, test_update_post, test_delete_post).
Shopping cart example: add item / view cart / change quantity / remove item.

**POM (Page Object Model)** = each page/screen gets its own class holding WHERE things are (locators) and WHAT you can do there (methods). Tests use those classes, not raw locators.
**Why:** a locator changes -> fix it in ONE place (LoginPage), not 20 tests. And tests read like test cases: `login_page.login("standard_user")`.
I built 14 page objects (web: LoginPage, InventoryPage, CartPage, CheckoutPage, ProductPage; mobile: SettingsScreen, LoginScreen, ProductsScreen, ProductScreen, CartScreen, ShippingScreen, PaymentScreen, ReviewScreen, CompleteScreen).

### Reviewing a test (AI-written or not) - checklist (Dec 2)
1. Every method call has `()`? (missing = the action silently never happens)
2. Does the SETUP get proven? (badge "1", cart contents) - otherwise false pass
3. Is each page proven before acting on it? (title / URL)
4. Are the final checks SPECIFIC? (exact element + exact text, not "body contains" / "no error visible")
5. Could this test pass even if the feature were broken? If yes -> it's lying.
- Read error messages literally: "takes 0 but 1 given" = one TOO MANY; "resolved to 6" = TOO MANY matches; "already exists" = tried to CREATE again

- Prove an xfail fails for the RIGHT reason: `pytest ... -k name -v --runxfail` (ignores xfail, shows the real failure line) (Dec 3)
- Severity depends on workarounds: check "can the user still get it done another way?" before calling it High

### 3 ways to find an app's package + activity (Dec 14)
1. **adb (most reliable)** - app open on emulator:
   - Current screen: `adb shell dumpsys window | grep mCurrentFocus` -> package/activity
   - Launcher ("front door") activity Appium needs: `adb shell cmd package resolve-activity --brief <package>`
2. **Appium Inspector** - click any element -> Selected Element shows its `package`. Activity: Commands tab (look for current activity / current package commands).
3. **In code** (inside a test): `driver.current_package`, `driver.current_activity`
Interview line: "package = the app's unique ID in Android, activity = the screen it starts on. I find them with adb or Appium Inspector."
