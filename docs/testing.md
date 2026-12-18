# ShopImpact test evidence

**Aaryan Odedra**  
Python Programming · Original test run 27 November 2026

## Test method

The original tests ran `app.py` in Python 3.12 with Streamlit 1.58.0. Streamlit AppTest used the dashboard's product, price, brand and **Log purchase** controls. The 12 fictional purchases below were entered in a new session. Each preview was checked against price × category factor, and the monthly dashboard was checked after each valid entry. All 12 purchases passed in that run.

## Purchase checks

| Entry | Product type | Fictional brand or seller | Price (₹) | Expected estimate (kg CO₂e) | Displayed estimate (kg CO₂e) |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | New clothing | Campus Basics | 700.00 | 4.20 | 4.20 |
| 2 | Second-hand clothing | Student Swap | 240.00 | 0.36 | 0.36 |
| 3 | Repaired shoes | Corner Cobbler | 450.00 | 0.90 | 0.90 |
| 4 | Refurbished electronics | Device Workshop | 1,500.00 | 6.00 | 6.00 |
| 5 | New shoes | Work Footwear | 3,200.00 | 28.80 | 28.80 |
| 6 | New electronics | City Electronics | 9,500.00 | 114.00 | 114.00 |
| 7 | New clothing | School Market | 1,299.99 | 7.80 | 7.80 |
| 8 | Repaired shoes | Shoe Repair Stall | 120.00 | 0.24 | 0.24 |
| 9 | Second-hand clothing | Reuse Corner | 75.00 | 0.11 | 0.11 |
| 10 | Refurbished electronics | Repair Lab | 2,300.00 | 9.20 | 9.20 |
| 11 | New shoes | Town Footwear | 1,800.00 | 16.20 | 16.20 |
| 12 | New electronics | City Electronics | 599.50 | 7.19 | 7.19 |
| | **Monthly total** | **12 purchases** | **21,784.49** | **195.01** | **195.01** |

The monthly impact sums the full-precision estimates and rounds the result for display. This explains the 0.01 kg CO₂e difference from adding the rounded values in the table.

## Original dashboard and badge checks

| Check | Observed result |
| --- | --- |
| Open a fresh session | Spend, estimated impact and purchase count all showed zero. The dashboard explained how to populate the chart. |
| Submit a blank brand, a blank price and a zero price | Each attempt showed a validation message and left spend, impact and count unchanged. Spaces around a valid brand name were removed before saving. |
| Change the category and price before logging | The estimate and category-specific suggestions updated. Monthly totals changed only when the purchase was logged. |
| Read the shopping tip before and after a purchase | Logging a valid purchase displayed a different tip. |
| Inspect purchase details | The chart included all six entered categories. The log contained the recorded seller labels and totals included all 12 saved purchases. |
| Track badges and the Turtle leaf during the first five entries | The first new item earned no badge and showed no leaf. The leaf unlocked on entry 2, Eco Saver unlocked on entry 3, and Low Impact Shopper joined it on entry 4. Entry 5 took impact above 15 kg CO₂e, so only Low Impact Shopper remained. |
| Check the Eco Saver boundary | Two purchases did not qualify. Three purchases with a combined estimate just below or exactly at 15 kg CO₂e qualified. Three purchases just above 15 kg CO₂e did not qualify. |
| Load the built-in samples in a fresh session | Loading added 12 purchases across two months and disabled repeat loading. The current month showed 10 purchases, ₹3,460.00, 14.42 kg CO₂e, both badges and the leaf. |
| Select the previous month | Only its two purchases appeared. The dashboard showed ₹4,450.00 and 45.90 kg CO₂e, with no earned badges or leaf. Logging a new purchase returned the view to the current month. |
| Open a second test session | The new session opened with an empty purchase log. |
| Check the Turtle drawing | The image had an accessible name. Its embedded data matched the five-stroke graphic produced by the drawing routine. The same Turtle commands drive the browser graphic and the desktop drawing routine. |

## Original browser checks

The original Streamlit test sessions were rendered in Chromium at desktop and mobile widths. The desktop view showed the sample totals, both badges and the Turtle image. At 390 pixels wide, the mobile view showed the entry fields and the 0.60 kg CO₂e estimate without horizontal scrolling.

The dashboard now keeps the chart and readable purchase log available in a headless environment. The estimates use consistent two-decimal rounding for display while the badge rule uses the full monthly estimate. The browser version shows the Turtle drawing as a labelled image made from the shared drawing commands.

## Refreshed interface checks

- Chromium loaded the header image and both bundled type styles. The navigation links pointed to the three sections, and the **Badges** link scrolled to the badge panel.
- The desktop sample showed ₹3,460.00, 14.42 kg CO₂e, and both Turtle drawings. Switching months showed ₹4,450.00 and 45.90 kg CO₂e.
- At 390 pixels wide, changing the product type updated the alternatives, and entering a ₹400 second-hand purchase showed a 0.60 kg CO₂e estimate. Logging it updated the monthly total and displayed the leaf. The page fit the screen without horizontal overflow.
- The application checks passed for 12 purchases across all six categories, including invalid input, month filters, session isolation, the 15 kg CO₂e threshold, and both drawing shapes.

Friend or family feedback is pending. A short usability check can ask a shopper to log a ₹700 item, change the product type to compare the estimate, and find the monthly total, the chart and a greener alternative.
