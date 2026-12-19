# RAG Policy Assistant Report

Section chunks: 12

Fixed-size chunks: 15

Embedding dimensions: 384

Maximum cosine difference: 2.7755575615628914e-16

## Fixed-size Chunk Examples

### F02

 more after the
promised ETA, the credit is 100 INR. Credits are added automatically within 24
hours and do not need a request.

## P02 - Refund Timelines
Approved refunds go back to the original paym

### F03

ent method. Wallet refunds are
instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7
business days. Refund timelines start when the refund is approved, not when the
order was pl

### F04

aced.

## P03 - Missing or Wrong Items
A missing or incorrect item must be reported within 2 hours of delivery. Care will
either refund the value of the affected item or arrange a replacement delivery

Fixed-size boundaries can split words and sentences, making policy conditions harder to interpret. Section-based chunking preserves complete policy context.

## Retrieval Evaluation

| Method              |   Hit@1 |   Hit@3 |   Hit@1 (%) |   Hit@3 (%) |
|:--------------------|--------:|--------:|------------:|------------:|
| Section Semantic    |      10 |      11 |     83.3333 |     91.6667 |
| Fixed-size Semantic |      10 |      11 |     83.3333 |     91.6667 |
| Keyword             |       5 |       8 |     41.6667 |     66.6667 |

| Question                                                              | Correct Policy   | Section Semantic Top 1   | Fixed-size Semantic Top 1   | Keyword Top 1   | Fixed Top-1 Policies   |   Semantic Score |
|:----------------------------------------------------------------------|:-----------------|:-------------------------|:----------------------------|:----------------|:-----------------------|-----------------:|
| My food reached after an hour, do I get anything for the wait?        | P01              | P04                      | F05                         | P04             | P03, P04               |         0.445999 |
| How long until the money is back in my bank account after cancelling? | P02              | P02                      | F03                         | P05             | P02                    |         0.533959 |
| They forgot to include my raita                                       | P03              | P03                      | F04                         | P01             | P02, P03               |         0.307988 |
| The biryani was stone cold and soggy when it arrived                  | P04              | P04                      | F05                         | P04             | P03, P04               |         0.276282 |
| Amount debited from my UPI but the order did not go through           | P05              | P05                      | F06                         | P02             | P04, P05               |         0.519016 |
| Can I pay by cash for a 3000 rupee order?                             | P06              | P06                      | F08                         | P01             | P06, P07               |         0.550656 |
| I changed my mind right after placing the order, any charge?          | P07              | P07                      | F09                         | P07             | P07                    |         0.408788 |
| Can I use two coupons together?                                       | P08              | P08                      | F10                         | P01             | P07, P08               |         0.42465  |
| I got a new SIM and need to update my registered number               | P09              | P09                      | F11                         | P09             | P08, P09               |         0.490538 |
| The app freezes whenever I open the cart                              | P10              | P10                      | F13                         | P10             | P10, P11               |         0.530621 |
| Do Gold members pay delivery fee on small orders?                     | P11              | P11                      | F08                         | P11             | P06, P07               |         0.662287 |
| Nobody solved my issue for three days, who do I talk to?              | P12              | P03                      | F15                         | P02             | P12                    |         0.332237 |

## Retrieval Error Analysis

- P01: Semantic retrieval returned P04; possible ambiguity or overlapping terms: ['food', 'hour'].
- P01: Fixed-size retrieval returned F05; possible loss of policy context at chunk boundaries.
- P02: Keyword vocabulary gap: money back versus approved refund
- P03: Keyword vocabulary gap: forgot raita versus missing item
- P05: Keyword vocabulary gap: debited versus deducted and reversed
- P06: Keyword vocabulary gap: cash payment versus cash on delivery
- P08: Keyword vocabulary gap: coupons versus promo codes
- P11: Fixed-size retrieval returned F08; possible loss of policy context at chunk boundaries.
- P12: Semantic retrieval returned P03; possible ambiguity or overlapping terms: [].
## Hallucination Check

MIN_SCORE: 0.20717820236020418

Correct Policy Answers: 10/12

Correct Refusals: 3/3

Incorrect Refusals: 0

The threshold was selected from the observed in-scope and out-of-scope similarity scores. These are calibration-set results, not independent generalization evidence.

| Question                                                              | Expected Policy   | Answer                                                                                                                                                                                                                                                           | Correct   |   Top-1 Score |
|:----------------------------------------------------------------------|:------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------|--------------:|
| My food reached after an hour, do I get anything for the wait?        | P01               | Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04]                          | False     |     0.445999  |
| How long until the money is back in my bank account after cancelling? | P02               | Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] | True      |     0.533959  |
| They forgot to include my raita                                       | P03               | A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03]                                                         | True      |     0.307988  |
| The biryani was stone cold and soggy when it arrived                  | P04               | Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04]                          | True      |     0.276282  |
| Amount debited from my UPI but the order did not go through           | P05               | If money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference. [P05]                               | True      |     0.519016  |
| Can I pay by cash for a 3000 rupee order?                             | P06               | Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]                                                                              | True      |     0.550656  |
| I changed my mind right after placing the order, any charge?          | P07               | An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]                   | True      |     0.408788  |
| Can I use two coupons together?                                       | P08               | Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]                                                                                 | True      |     0.42465   |
| I got a new SIM and need to update my registered number               | P09               | The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]                    | True      |     0.490538  |
| The app freezes whenever I open the cart                              | P10               | For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]                                                    | True      |     0.530621  |
| Do Gold members pay delivery fee on small orders?                     | P11               | Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]                                                                               | True      |     0.662287  |
| Nobody solved my issue for three days, who do I talk to?              | P12               | A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03]                                                         | False     |     0.332237  |
| What is the capital of Australia?                                     | None              | No policy found for this question.                                                                                                                                                                                                                               | True      |     0.0206925 |
| Recommend a good laptop under 60000 rupees                            | None              | No policy found for this question.                                                                                                                                                                                                                               | True      |     0.138074  |
| How do I invest in mutual funds?                                      | None              | No policy found for this question.                                                                                                                                                                                                                               | True      |     0.0461913 |

## RAG versus Fine-Tuning

- RAG retrieves information from the current policy handbook.
- Updated policies can be indexed without retraining a model.
- Policy citations make answers easier to verify.
- Changes to refund timelines or delay thresholds can be reflected quickly.
- Retrieval can fail if the wrong policy is ranked first.
- A similarity threshold helps reject irrelevant questions.
- Trained classification models are better suited to predicting ticket categories from examples.
- The deterministic mock LLM uses retrieved context and requires no paid API.
## Retrieval Confidence and Limitations

- Lowest in-scope similarity score: 0.276282
- Highest out-of-scope similarity score: 0.138074
- Selected similarity threshold: 0.207178
- Correct policy answers: 10 out of 12
- Correct out-of-scope refusals: 3 out of 3

The threshold was selected using the midpoint between
the lowest in-scope and highest out-of-scope scores.

A similarity score above the threshold does not
guarantee that the retrieved policy is correct.
Independent validation and human review are recommended.
