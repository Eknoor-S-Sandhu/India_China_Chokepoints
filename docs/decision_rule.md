# Pilot decision rule (fixed before any real-data run)

Date fixed: [the day you commit]
BACI version: 202601. HS revision: HS12. Last year used: 2023 (2024 is robustness only).
Pre-period: 2015-2019. Policy year: 2020. Evaluation window: 2021-2023. Base year: 2019.
Minimum effect of interest: 3 percentage points (pp) of the value-weighted China share.

Let $s_{gt}$ be the value-weighted China share of India's imports for group $g$ in year $t$.
Define $D_t = s_{\text{treated},t} - s_{\text{neither},t}$, with $\bar D_{\text{pre}}$ its 2015-2019 mean
and $\hat\sigma$ the standard deviation of $\Delta D_t$ over 2015-2019.

**GO** if all hold, for the PLI-linked group or the QCO group:
1. $|D_t - \bar D_{\text{pre}}| > 2\hat\sigma$ in at least two of the three years 2021-2023, with the same sign.
2. Every 2015-2018 event-study coefficient (unweighted product-level China share) is below 1.5 pp in absolute value, with no monotone trend.
3. At least 100 HS6 products in the treated group have positive imports in 2019.

**Power clause:** if $\hat\sigma > 1.5$ pp, then $2\hat\sigma$ exceeds the minimum effect of interest. Classify the pilot as INCONCLUSIVE, not GO.

**REFRAME** if total imports diverge but the China share does not.
**NO-GO** if there is no divergence and the pre-trends fail, or a treated group has fewer than 100 products.