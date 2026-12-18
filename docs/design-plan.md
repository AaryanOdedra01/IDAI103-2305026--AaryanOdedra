# ShopImpact design plan

**Aaryan Odedra**  
Python Programming · Scenario 1

## Users and goals

ShopImpact helps students, young adults and families compare the estimated footprint of everyday purchases and see how their choices add up over a month. A student buying shoes may have only a few minutes to check alternatives. A family shopping for electronics may want to see the effect of one larger purchase on the month’s total. Both should be able to get an estimate without knowing what a carbon footprint is measured in or creating an account.

The main interaction is to choose a product type, enter a price, and look at the estimate alongside a greener alternative. A shopper can then add the brand and log the purchase. The dashboard shows spending, estimated emissions and the product types that contribute most. Leaf and sprout drawings recognize progress, while neutral wording keeps the focus on choices shoppers can make within their budgets.

## Rough wireframes

```text
Desktop
+-----------------------------------------------------------------+
| ShopImpact                                     Section links    |
| Title and introduction            Botanical photograph          |
+--------------------------------+--------------------------------+
| Log a purchase                 | Greener alternatives           |
| Product type       [ Select ]  | Suggestions for the selected   |
| Price [         ]  Brand [  ]  | product type and shopping tip  |
| Estimated impact               |                                |
| [ Log purchase ]               |                                |
+--------------------------------+--------------------------------+
| Monthly dashboard                          [ Select a month ]   |
| Total spend  |  Estimated impact  |  Purchases                  |
+---------------------------------------------+-------------------+
| Category comparison and purchase log        | Badges            |
|                                             | Leaf and sprout   |
+---------------------------------------------+-------------------+

Narrow screen reading order
+----------------------------------+
| Name and section links           |
| Introduction                     |
| Entry fields and live estimate   |
| Greener alternatives and tip     |
| Month and dashboard totals       |
| Category comparison and log      |
| Badges and Turtle drawings       |
+----------------------------------+
```

## Interface decisions

| User need | Design decision |
| --- | --- |
| Compare choices quickly | Update the estimate and category-specific suggestions when the product type or price changes. Show the estimate before the user commits to logging. |
| Know what was logged | Confirm a successful entry and show the purchase date, category, brand, price and estimate in the monthly log. |
| Understand the numbers | Use large summary values with text labels and units. Show a breakdown by product type so users can see what contributes to the selected month. |
| Find a lower-impact option | Suggest practical actions such as buying second-hand, repairing shoes or looking for refurbished electronics. Pair the shopping tip with a category illustration. |
| See progress | Show the badge rules in words and use Turtle leaf and sprout drawings to give visual feedback as shoppers log purchases. |

Forest green marks actions, with dark green text against warm cream and pale sage surfaces. The header still life shows a repaired garment and a reusable market bag. A leaf or sprout accompanies the shopping advice as the selected category changes. Labels accompany charts, badges and messages so a shopper can read their meaning without relying on colour. At narrow widths, the input and estimate stay ahead of the dashboard. First-time users can load fictional sample purchases to see a populated dashboard.

## Calculation and data

The application calculates estimated impact as price in Indian rupees (₹) multiplied by a value for the product type. Each purchase is stored as a dictionary in a list, with product type, brand, price, date and estimated impact. Purchases are dated in India Standard Time. The selected month filters that list before the dashboard calculates totals or awards badges.

| Product type | Illustrative factor (kg CO₂e per ₹) | Counts toward Low Impact Shopper |
| --- | ---: | --- |
| New clothing | 0.006 | No |
| Second-hand clothing | 0.0015 | Yes |
| New shoes | 0.009 | No |
| Repaired shoes | 0.002 | Yes |
| New electronics | 0.012 | No |
| Refurbished electronics | 0.004 | Yes |

At least three qualifying purchases earn **Low Impact Shopper** for the selected month. At least three purchases with a combined estimate of 15 kg CO₂e or less earn **Eco Saver**. A Turtle drawing can appear after the first qualifying purchase so the shopper sees feedback before earning a badge.

## Limitations and social impact

The multipliers illustrate how a pricing model works. Price is a rough proxy, so a discount changes the estimate even when the product stays the same. Real emissions can vary with materials, manufacturing and transport. The app explains the estimate and keeps brand names as log labels, without scoring or endorsing brands. Suggestions cover different budgets by including repair and reuse. The app needs no buyer names or contact details, and the purchase log stays in the current session.
