# BUG-006: Inventory - After "Reset App State", products still show "Remove" instead of "Add to cart"

| | |
|---|---|
| **App** | saucedemo.com |
| **Users** | `standard_user` (also seen with `error_user`) |
| **Severity** | Low - confusing (the page contradicts itself), but there is a workaround and the user can still buy |

## Steps to reproduce
1. Log in as `standard_user` (password `secret_sauce`)
2. Click **Add to cart** on **Sauce Labs Backpack**
3. Open the menu (☰) and click **Reset App State**
4. Check the cart badge and the Backpack's button

## Expected
The cart badge is gone, and the Backpack's button shows **Add to cart** again.

## Actual
The cart badge is gone (cart is empty), but the Backpack's button still shows **Remove** instead of **Add to cart**. The page contradicts itself: the cart says empty, the button says the item is in it.

## Workaround
Clicking the stale **Remove** button switches it back to **Add to cart**, and the product can be added again. (One extra, confusing click.)

## Scope
Seen with `standard_user` and `error_user`.

## Automated
- `test_reset_app_state_resets_add_to_cart_buttons` - `xfail(raises=AssertionError)`, verified with `--runxfail` that it fails on the "Add to cart" check (the bug itself)
- Control: `test_reset_app_state_clears_cart` (passes - the cart badge does clear)

## Evidence
- `evidence/BUG-006-1-before-reset-badge-and-remove.png` - items added, badge shows, buttons say Remove
- `evidence/BUG-006-2-after-reset-badge-gone-still-remove.png` - after Reset App State: badge gone, Backpack still says Remove (the bug)
- `evidence/BUG-006-3-click-remove-shows-add-to-cart.png` - clicking Remove switches it to Add to cart (workaround)
- Screen recording: Screen Recording 2026-12-03 at 11.27.30AM.mov
