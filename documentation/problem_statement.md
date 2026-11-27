# Problem Statement

## Business Context

An online retail business selling giftware and household goods primarily to UK and European wholesale/retail buyers records every order line item in its transaction database. While overall sales volume is high, management lacks visibility into **which customers sustain revenue over time** and **which customers are quietly stopping purchases**.

Without structured customer intelligence, marketing and retention campaigns treat all customers identically—wasting budget on already-loyal buyers while failing to intervene before high-value repeat customers become inactive.

## Core Analytical Problem

The central question addressed by this project is:

> *"Why are customers becoming inactive, which customer groups contribute the most revenue, and where should the business focus its retention efforts?"*

## Specific Challenges Addressed

1. **Noisy Transactional Data:** Raw exports include missing `CustomerID` records (`24.93%`), cancelled orders (`C*` invoices), exact duplicates, and zero/negative prices or quantities that distort raw totals.
2. **Unquantified Customer Value:** Transaction logs alone do not show how recently a customer purchased, how often they return, or how much cumulative revenue they generate.
3. **Hidden Churn Signals:** In non-contractual retail (unlike SaaS subscriptions), customers do not click "cancel account." Early warning depends on monitoring **purchase inactivity intervals** (`60–90 days` vs. `> 90 days`).
4. **Prioritization Gap:** Retention teams need a clear, data-backed list of at-risk and loyal customer groups segmented by historical value rather than raw transaction counts.
