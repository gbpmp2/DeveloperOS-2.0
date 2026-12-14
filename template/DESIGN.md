# {{PRODUCT_NAME}} design contract

Before the first UI change, record the target user, primary task, intended visual character, reference screen, design owner and canonical token and component paths. For an existing product, derive these from shipped screens and resolve conflicts with the owner.

| Decision | Record once per product |
| --- | --- |
| Color and type | Semantic token names for surfaces, text, actions, focus and errors. Font family, scale and line heights |
| Layout | Content width, spacing scale, density, breakpoints, mobile navigation and overflow behavior |
| Components | Canonical form, button, dialog, table and notification implementations with supported variants |
| Feedback | Loading, empty, success, error, disabled, permission denied, retry and reduced motion behavior |
| Language | Action labels, validation tone, locale, date and currency conventions |

## Review a changed screen

1. Map each element to an existing component and token. Document any new variant here and test its shared callers.
2. Compare the same deterministic fixture with the approved baseline at narrow and wide widths (start at 375 and 1440 CSS pixels). Check long text, zoom, focus order, keyboard completion, accessible names and contrast.
3. Exercise applicable states and capture sanitized before/after evidence. Record viewport, theme, route, revision and deviations. Review intentional changes before updating baselines.

For example, a pending invitation uses the shared status badge with visible text. While sending, disable repeat submission and announce progress. On failure, preserve the address and offer retry.

Translate stable decisions into computed CSS assertions in [product.json](factory/product.json). Replace the example body color with approved values before capturing baselines. Cover type, spacing and focus in representative states. Review visual changes separately from functional behavior.
