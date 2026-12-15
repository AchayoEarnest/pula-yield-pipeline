## The three issues that would most distort pricing
Figures come from the 1997-2015 file and should be re-checked if the data changes.

1. **Missing production (3,730 rows).** Without production we cannot calculate a yield, so the row cannot help set a trigger. Treating the gap as zero would invent crop failures. Decision: keep the row with a NULL yield, flag it, and hold it out of pricing until the source explains the gaps.
2. **Zero production (3,523 rows).** A zero may be a real total loss or a blank entered as 0. 86% of them fall in 2002 and 2003, mostly in minor crops, which looks more like missing data than weather. Left in, they would make risk look far higher. Decision: hold them out of pricing and ask the source. This could hide some real losses, so pricing should test the effect of including them.
3. **Non-tonne units (9,763 rows).** Cotton, jute and mesta are in bales and coconut is in nuts (an assumption to confirm), so their yields cannot be compared with tonnes. Decision: flag them and keep each in its own unit. Bales could be converted with confirmed weights; coconut cannot, so it should be priced separately. Conversion is not done yet.
