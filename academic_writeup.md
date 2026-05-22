# Visualizing the U.S. Treasury Yield Curve: An Interactive Analysis
### Academic Write-Up | Data Visualization Project |

---

## Abstract

This project presents an interactive Streamlit dashboard that visualizes the U.S. Treasury yield curve — one of the most important economic indicators in modern finance. Using 25 years of daily yield data across twelve maturities, the dashboard enables users to explore how the shape of the yield curve has evolved through multiple economic cycles, including the 2008 Global Financial Crisis, the COVID-19 shock, and the Federal Reserve's most aggressive rate-hiking cycle in four decades. Four key visualizations — an animated snapshot view, historical trend lines, a spread analysis panel, and an annual heatmap — each reveal different structural insights that would be difficult to observe in raw tabular data.

---

## 1. Data Source

The primary data source is the **U.S. Department of the Treasury's Daily Par Yield Curve Rates**, published at:
> https://home.treasury.gov/resource-center/data-chart-center/interest-rates/

The Treasury publishes these rates in a public XML feed that is updated every business day. The feed covers twelve maturities: 1-month, 2-month, 3-month, 6-month, 1-year, 2-year, 3-year, 5-year, 7-year, 10-year, 20-year, and 30-year Treasuries.

**Why this source?** It is the most authoritative possible source — there is no cleaner or more complete record of U.S. government borrowing costs. The data requires minimal cleaning (occasional missing values on holidays), is freely available without API keys or authentication, and covers the full range of economic episodes needed to tell a compelling story.

The project includes a local caching layer (`data/yields.parquet`) to avoid repeated network requests, and a realistic synthetic data fallback that reproduces known historical behavior in environments where the live feed is inaccessible.

---

## 2. Visualization Design Rationale

### 2.1 Yield Curve Snapshot & Animation

**Chart type:** Line chart with markers (static) + Plotly animated frame (monthly)

The yield curve — interest rate plotted against maturity on a single day — is the most natural starting point. Showing it as a static line for a user-chosen date answers the question *"what did the curve look like then?"* The addition of preset comparison dates (Pre-GFC 2007, Post-GFC 2010, COVID 2020, Rate Hike Peak 2023) lets students contrast four very different economic regimes without needing any prior knowledge.

The animated version adds a temporal dimension: by watching the curve morph month-by-month, the viewer develops an intuitive sense for how quickly the shape can change during a crisis, and how slowly it normalizes afterward. This animation format was chosen over a heatmap or 3D surface because it is more legible for non-specialist audiences and works naturally within a presentation context.

**Insight discovered:** The COVID-era curve (2020–2021) showed an unusually flat and suppressed short end, reflecting the Fed's near-zero policy rate, while the long end remained relatively elevated — the opposite of a normal steepening. This is visually striking in the animation.

### 2.2 Historical Yield Trends

**Chart type:** Multi-line chart with range slider and NBER recession bands

A time-series view across maturities answers a different question: *"how have yields moved over 25 years?"* The range slider at the bottom allows users to zoom into any sub-period without losing the full-history context above. The rolling-average control (selectable from the sidebar: 1-day raw to 63-day quarterly MA) reduces noise for presentations while preserving the ability to inspect volatility at the daily level.

Recession shading was added after noticing that the most dramatic yield movements consistently aligned with NBER recession dates — making explicit what might otherwise seem like random volatility. The summary statistics table below the chart provides quantitative support for the visual, which is important in an academic context.

**Insight discovered:** The secular decline in the 10-year yield from ~6.5% in 2000 to near 0.5% in 2020 is the dominant story of the dataset — a nearly uninterrupted 20-year fall driven by disinflation, globalization, and safe-haven demand. The 2022–2024 reversal is historically unusual in both speed and magnitude.

### 2.3 Spread Analysis (10Y–2Y and 10Y–3M)

**Chart type:** Area chart with positive/negative fill, bar chart for inversion depth

The 10-year minus 2-year spread is arguably the single most-watched recession predictor in economics. When the spread turns negative — meaning short-term borrowing costs exceed long-term ones — it implies investors believe the Fed will have to cut rates to fight a future recession. Every U.S. recession since the 1970s has been preceded by an inversion.

Choosing green/red fill coloring (positive/negative) was a deliberate design decision to make the signal immediately readable without needing to read axis labels. The 10Y–3M spread is overlaid as a dotted line because the Federal Reserve itself has expressed a preference for this measure as a near-term recession predictor (see Estrella & Mishkin, 1998).

**Insight discovered:** The 2022–2023 inversion is deeper and longer-lasting than any in the dataset, with the 10Y–2Y spread reaching nearly −1.1 percentage points — deeper than the pre-GFC inversion of 2006–07. This raises an interesting open question: has the post-pandemic economy been unusual enough to break the historical predictive relationship?

### 2.4 Annual Heatmap

**Chart type:** Plotly heatmap (year × maturity grid)

The heatmap provides a bird's-eye view of the entire dataset in a single panel. Rather than following one maturity through time, it shows the full yield surface at annual resolution. The year-over-year change version (diverging red-blue colorscale) makes it immediately obvious which years saw the largest rate moves — 2022 stands out in deep red across all maturities, reflecting the fastest Fed tightening cycle in 40 years.

This visualization was chosen because it scales gracefully to 25 years of data without becoming cluttered, and because the pattern-recognition that a heatmap enables (e.g. "the 2008–2015 period looks consistently dark blue, then lightens, then goes dark again in 2023") is difficult to achieve with any other chart type.

---

## 3. Key Findings

1. **The yield curve's shape encodes the market's view of the future.** A steep upward slope signals confidence in growth; a flat or inverted curve signals fear of recession or deflation.

2. **All three major inversions in the dataset (2006–07, 2019, 2022–23) preceded economic slowdowns**, validating the predictive literature. The COVID inversion was brief and arguably driven by supply-shock rather than financial stress.

3. **The 2022 rate hike cycle was unprecedented in the dataset.** The 10-year yield rose from 1.5% to 5.0% in under two years, the sharpest move in a generation. This is visually striking in both the trend chart and the heatmap.

4. **The long-run trend is downward** — the 30-year yield fell from ~5.5% in 2000 to ~1.2% in 2020, a structural shift driven by demographic, technological, and monetary factors. The recent rise has only partially reversed this.

---

## 4. Future Outlook & Possible Extensions

- **Add macroeconomic overlays:** Overlay CPI inflation, unemployment rate, or Fed Funds Rate on the historical chart to show how monetary policy drives yield movements.
- **Machine learning forecasting:** Train a simple LSTM or Prophet model on the historical yield data to generate short-term forecasts and visualize confidence intervals.
- **International comparison:** Pull equivalent yield curve data for Germany (Bunds), UK (Gilts), and Japan (JGBs) to compare global rate cycles.
- **Portfolio simulation:** Allow users to build a hypothetical bond ladder and see how their portfolio's duration and yield change as they adjust maturities.
- **Real yields:** Add TIPS (Treasury Inflation-Protected Securities) data to compute and visualize the real (inflation-adjusted) yield curve and break-even inflation rates.

---

## 5. AI Collaboration Statement

This project was developed with assistance from Claude (Anthropic), an AI language model. The AI contributed to:
- Initial Streamlit boilerplate structure and CSS dark-theme styling
- Plotly chart configuration patterns (hover templates, fill modes, animation frames)
- Docstring and inline comment drafts

All economic reasoning, visualization design decisions, and written analysis in this report were authored and verified by the student. The data source selection, the choice of the 10Y–2Y spread as the primary recession indicator, and the decision to include NBER recession bands were based on independent research of the economic literature. The synthetic data fallback was manually calibrated against documented historical yield levels.

The use of AI tools in this project reflects real-world professional practice in data science, where AI assists with boilerplate and syntax while domain expertise, critical thinking, and interpretation remain the responsibility of the human analyst.

---

## References

1. U.S. Department of the Treasury. (2024). *Daily Treasury Par Yield Curve Rates*. Retrieved from https://home.treasury.gov

2. Estrella, A., & Mishkin, F. S. (1998). Predicting U.S. Recessions: Financial Variables as Leading Indicators. *Review of Economics and Statistics, 80*(1), 45–61.

3. Federal Reserve Bank of San Francisco. (2018). *Does the Yield Curve Really Forecast Recession?* FRBSF Economic Letter 2018-20.

4. Mishkin, F. S. (1990). The Information in the Longer Maturity Term Structure about Future Inflation. *Quarterly Journal of Economics, 105*(3), 815–828.

5. Campbell, J. Y., & Shiller, R. J. (1991). Yield Spreads and Interest Rate Movements: A Bird's Eye View. *Review of Economic Studies, 58*(3), 495–514.

---

*Word count: ~900 words | Pages: ~3 | Format: Academic report*
*Submitted for: Data Visualization Course | Spring 2025*