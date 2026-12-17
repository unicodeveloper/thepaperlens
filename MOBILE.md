# Mobile checks for The Paper Lens

17 December 2026 · [Website](https://thepaperlens.pages.dev/) · [Test source](scripts/test-mobile.cjs)

A reader should be able to choose a country, find a paper and follow the evidence on a phone. A decimal that breaks across two lines can change how someone reads a result. The tests measure the rendered numbers as well as the width of the page.

## Findings and fixes

Priorities describe interface problems only. They have no bearing on the studies or their authors.

| Priority | Location | What went wrong | What changed for readers |
| --- | --- | --- | --- |
| High | Trial tables and analysis dialogs | A wrapping rule split decimals and exponents at 280 pixels wide. | Values stay together. Labels can wrap to make room. |
| High | Landscape navigation | The last links extended below the screen with no way to scroll the menu. | Short screens have a two-column menu where space permits. The menu can scroll independently. |
| Medium | Tablet header and study questions | At some widths navigation crowded the logo. Between 721 and 810 pixels a grid rule confined each question to the number column. | The menu now opens at widths up to 900 pixels. Study questions have their own column. |
| Medium | Trial selector and controls | The longest trial name was clipped on a narrow phone. Several controls had small touch areas. | The selector fits all five names at 280 pixels. Navigation, chart, filter and dialog controls have larger touch areas. |
| Medium | Country picker and search | A keyboard can shrink the visible area. Suggestions could cover nearby content. | The picker follows the visible area and uses a compact layout when space is tight. Suggestions flow below the input on small screens. |
| Medium | Keyboard and voice input | Keyboard users could skip the open menu. The country button and chart bars had accessible names that differed from the visible text. | Keyboard focus enters the menu and returns on Escape. Control names include the visible labels. |
| Low | Library filters | On phones the charts followed the entire list of papers. | A Filters button jumps to the charts. Choosing a group returns readers to the filtered list. |

## Results

- The layout suite passed at 29 sizes in each of Chrome 159, WebKit 27.2 and Firefox 162. The [matrix](scripts/test-mobile.cjs) covers 280 to 1,366 CSS pixels in width, including both sides of key layout changes. Each size includes the five trial charts, tables, analysis dialogs and the reference register.
- A separate interaction sequence in each engine covered touch, keyboard focus, rotation, country selection, search suggestions, filtering, nested dialogs, citation S24 and the [JP02 paper link](https://thepaperlens.pages.dev/?country=JP&paper=JP02). A 568 × 170 viewport approximated the space above a keyboard.
- axe-core 4.14.1 reported no violations under the selected WCAG A and AA rule tags in seven states per engine. These were the library, menu, country picker, analysis, label explanation, citations and an international paper.
- The [country suite](scripts/test-countries.cjs) checked all 30 collections in Chromium at seven widths from 280 to 1,440 pixels. It opened the 348 international records and checked them for overflow before changing the grouping.

## Repeat the checks

Run from the repository root with Node 24 and Chrome. Set `CHROME_BIN` when Chrome is outside the default macOS location. The browser binaries and test tools stay under the ignored `work` directory.

```sh
npm install --prefix work/testing --ignore-scripts --no-save playwright-core@1.66.0 axe-core@4.14.1
export PLAYWRIGHT_BROWSERS_PATH="$PWD/work/testing/browsers"
export PLAYWRIGHT_MODULE="$PWD/work/testing/node_modules/playwright-core"
export AXE_MODULE="$PWD/work/testing/node_modules/axe-core"
node "$PLAYWRIGHT_MODULE/cli.js" install webkit firefox
node scripts/test-mobile.cjs chromium webkit firefox
node scripts/test-countries.cjs
```

Tests serve local files through intercepted requests. The search tests use local suggestions or simulated responses. They require no Valyu credentials. See [reproduction instructions](https://github.com/unicodeveloper/thepaperlens/blob/main/REPRODUCING.md) for the rest of the suite.

## Limits

These checks use browser emulation. Firefox uses a touch-enabled viewport. WebKit and Chromium additionally use mobile viewport emulation. Physical phones and tablets, native keyboards, pinch zoom, VoiceOver, TalkBack and device-specific browser bars remain unverified. Automated checks cannot establish accessibility conformance.

**Decision · Approve** for the tested layouts and interactions. No high-priority issue remained open in this review.
