# AI Agent Report

## Agent Rule Table

| Condition | Action |
|---|---|
| Empty or malformed input | Polite refusal, no tools |
| Unknown order | Get order details only |
| Valid order ID | Get order details and check compensation |
| Refund risk question with order ID | Also predict refund risk |
| Compensation follow-up | Use remembered order ID |
| Name or order recall | Use key facts |
| Earlier-question recall | Use vector memory |
| Greeting | Respond directly |
| Policy question | Search policy and apply similarity threshold |

## Scripted Conversation

### Turn 1

User: Hi, I am Aarav from Pune.

Answer: Hello Aarav! How can I help you today?

Tools: []

Buffer tokens: 14

Older turns dropped: False

Recalled turns: []

Trace:

```json
[]
```

### Turn 2

User: My order ORD000266 was very late.

Answer: Order ORD000266 had a promised delivery time of 30 minutes and actual delivery time of 134 minutes. The delivery delay was 104 minutes. Eligible delay compensation is INR 100. [P01]

Tools: ['get_order_details', 'check_delay_compensation']

Buffer tokens: 50

Older turns dropped: False

Recalled turns: [{'turn': 1, 'text': 'Hi, I am Aarav from Pune.', 'score': 0.15235062717608464}]

Trace:

```json
[
  {
    "thought": "Validate order and retrieve delivery details.",
    "action": "get_order_details",
    "action_input": "ORD000266",
    "observation": {
      "order_id": "ORD000266",
      "city": "Bengaluru",
      "payment_mode": "UPI",
      "promised_eta_min": 30,
      "actual_delivery_min": 134,
      "delay_min": 104,
      "order_value_inr": 406.0,
      "membership_level": "Gold"
    }
  },
  {
    "thought": "Apply policy P01 to the verified delivery delay.",
    "action": "check_delay_compensation",
    "action_input": "ORD000266",
    "observation": {
      "order_id": "ORD000266",
      "delay_min": 104,
      "compensation_inr": 100,
      "policy_id": "P01"
    }
  }
]
```

### Turn 3

User: Will I get any compensation for it?

Answer: Order ORD000266 had a promised delivery time of 30 minutes and actual delivery time of 134 minutes. The delivery delay was 104 minutes. Eligible delay compensation is INR 100. [P01]

Tools: ['get_order_details', 'check_delay_compensation']

Buffer tokens: 87

Older turns dropped: False

Recalled turns: [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.11316126408756809}, {'turn': 1, 'text': 'Hi, I am Aarav from Pune.', 'score': 0.04513577477718298}]

Trace:

```json
[
  {
    "thought": "Validate order and retrieve delivery details.",
    "action": "get_order_details",
    "action_input": "ORD000266",
    "observation": {
      "order_id": "ORD000266",
      "city": "Bengaluru",
      "payment_mode": "UPI",
      "promised_eta_min": 30,
      "actual_delivery_min": 134,
      "delay_min": 104,
      "order_value_inr": 406.0,
      "membership_level": "Gold"
    }
  },
  {
    "thought": "Apply policy P01 to the verified delivery delay.",
    "action": "check_delay_compensation",
    "action_input": "ORD000266",
    "observation": {
      "order_id": "ORD000266",
      "delay_min": 104,
      "compensation_inr": 100,
      "policy_id": "P01"
    }
  }
]
```

### Turn 4

User: Also what is the refund timeline for UPI?

Answer: Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]

Tools: ['search_policy']

Buffer tokens: 140

Older turns dropped: False

Recalled turns: [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.27069688666018377}, {'turn': 3, 'text': 'Will I get any compensation for it?', 'score': 0.21778798396014304}]

Trace:

```json
[
  {
    "thought": "Retrieve care policies for category refund_status.",
    "action": "search_policy",
    "action_input": "Also what is the refund timeline for UPI?",
    "observation": {
      "results": [
        {
          "id": "P02",
          "text": "## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are\ninstant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7\nbusiness days. Refund timelines start when the refund is approved, not when the\norder was placed.",
          "score": 0.563897717153736
        },
        {
          "id": "P12",
          "text": "## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care\nexecutive, who must respond within 24 hours. Orders flagged as high refund risk\nare reviewed by a human before any automatic rejection.",
          "score": 0.37207370200776957
        },
        {
          "id": "P05",
          "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed\nautomatically within 48 hours. If the reversal has not appeared after 48 hours,\nthe customer should contact care with the transaction reference.",
          "score": 0.3425653346616395
        }
      ]
    }
  }
]
```

### Turn 5

User: Can I use two promo codes next time?

Answer: Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]

Tools: ['search_policy']

Buffer tokens: 125

Older turns dropped: True

Recalled turns: [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.2398599823015414}, {'turn': 3, 'text': 'Will I get any compensation for it?', 'score': 0.1532621817602556}]

Trace:

```json
[
  {
    "thought": "Retrieve care policies for category app_or_account.",
    "action": "search_policy",
    "action_input": "Can I use two promo codes next time?",
    "observation": {
      "results": [
        {
          "id": "P08",
          "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met\ncodes are rejected at checkout. Discounts are not combinable with wallet cashback\noffers.",
          "score": 0.6415667909516057
        },
        {
          "id": "P06",
          "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000\nINR must be paid online. Customers with repeated refused deliveries may lose the\ncash option.",
          "score": 0.28591263509304893
        },
        {
          "id": "P09",
          "text": "## P09 - Account and Mobile Number Changes\nThe registered mobile number can be changed from the account settings after\nverifying a one-time password sent to the existing number. Accounts locked after\nrepeated failed sign-in attempts are unlocked after identity verification.",
          "score": 0.2817064754578555
        }
      ]
    }
  }
]
```

### Turn 6

User: How do I change my registered mobile number?

Answer: The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]

Tools: ['search_policy']

Buffer tokens: 130

Older turns dropped: True

Recalled turns: [{'turn': 5, 'text': 'Can I use two promo codes next time?', 'score': 0.22029799775343117}, {'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.1347276796303999}]

Trace:

```json
[
  {
    "thought": "Retrieve care policies for category app_or_account.",
    "action": "search_policy",
    "action_input": "How do I change my registered mobile number?",
    "observation": {
      "results": [
        {
          "id": "P09",
          "text": "## P09 - Account and Mobile Number Changes\nThe registered mobile number can be changed from the account settings after\nverifying a one-time password sent to the existing number. Accounts locked after\nrepeated failed sign-in attempts are unlocked after identity verification.",
          "score": 0.6367610362360503
        },
        {
          "id": "P08",
          "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met\ncodes are rejected at checkout. Discounts are not combinable with wallet cashback\noffers.",
          "score": 0.1050874768399241
        },
        {
          "id": "P10",
          "text": "## P10 - App Problems\nFor crashes, freezing or blank screens, customers should update the app to the\nlatest version and clear its cache. If the problem continues, care logs a\ntechnical ticket and shares the ticket number.",
          "score": 0.09504417329928085
        }
      ]
    }
  }
]
```

### Turn 7

User: Do Gold members get free delivery?

Answer: Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]

Tools: ['search_policy']

Buffer tokens: 115

Older turns dropped: True

Recalled turns: [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.192119233520638}, {'turn': 3, 'text': 'Will I get any compensation for it?', 'score': 0.18787274785439803}]

Trace:

```json
[
  {
    "thought": "Retrieve care policies for category wrong_or_missing_item.",
    "action": "search_policy",
    "action_input": "Do Gold members get free delivery?",
    "observation": {
      "results": [
        {
          "id": "P11",
          "text": "## P11 - Gold Membership Benefits\nGold members get free delivery on orders above 199 INR and priority handling of\ncare tickets. Membership is granted to customers with 12 or more orders in the\nlast 90 days.",
          "score": 0.7699940010600451
        },
        {
          "id": "P06",
          "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000\nINR must be paid online. Customers with repeated refused deliveries may lose the\ncash option.",
          "score": 0.4506758931206153
        },
        {
          "id": "P01",
          "text": "## P01 - Late Delivery Compensation\nWhen an order arrives 30 minutes or more after the promised ETA, the customer\nreceives a 50 INR wallet credit. When it arrives 60 minutes or more after the\npromised ETA, the credit is 100 INR. Credits are added automatically within 24\nhours and do not need a request.",
          "score": 0.30812815122534404
        }
      ]
    }
  }
]
```

### Turn 8

User: The app freezes on the cart page.

Answer: For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]

Tools: ['search_policy']

Buffer tokens: 148

Older turns dropped: True

Recalled turns: [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.1881716020864833}, {'turn': 7, 'text': 'Do Gold members get free delivery?', 'score': 0.12960524486645306}]

Trace:

```json
[
  {
    "thought": "Retrieve care policies for category app_or_account.",
    "action": "search_policy",
    "action_input": "The app freezes on the cart page.",
    "observation": {
      "results": [
        {
          "id": "P10",
          "text": "## P10 - App Problems\nFor crashes, freezing or blank screens, customers should update the app to the\nlatest version and clear its cache. If the problem continues, care logs a\ntechnical ticket and shares the ticket number.",
          "score": 0.5539033526827032
        },
        {
          "id": "P07",
          "text": "## P07 - Order Cancellation\nAn order can be cancelled free of charge within 60 seconds of placing it. After\nthe restaurant accepts the order, a cancellation fee equal to 50 percent of the\norder value applies. Once the order is picked up it cannot be cancelled.",
          "score": 0.1575817278515064
        },
        {
          "id": "P06",
          "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000\nINR must be paid online. Customers with repeated refused deliveries may lose the\ncash option.",
          "score": 0.14841134525834898
        }
      ]
    }
  }
]
```

### Turn 9

User: What is the cancellation fee after the restaurant accepts?

Answer: An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]

Tools: ['search_policy']

Buffer tokens: 131

Older turns dropped: True

Recalled turns: [{'turn': 4, 'text': 'Also what is the refund timeline for UPI?', 'score': 0.32412521484925916}, {'turn': 7, 'text': 'Do Gold members get free delivery?', 'score': 0.30650823438522695}]

Trace:

```json
[
  {
    "thought": "Retrieve care policies for category refund_status.",
    "action": "search_policy",
    "action_input": "What is the cancellation fee after the restaurant accepts?",
    "observation": {
      "results": [
        {
          "id": "P07",
          "text": "## P07 - Order Cancellation\nAn order can be cancelled free of charge within 60 seconds of placing it. After\nthe restaurant accepts the order, a cancellation fee equal to 50 percent of the\norder value applies. Once the order is picked up it cannot be cancelled.",
          "score": 0.7850709352025882
        },
        {
          "id": "P05",
          "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed\nautomatically within 48 hours. If the reversal has not appeared after 48 hours,\nthe customer should contact care with the transaction reference.",
          "score": 0.37015645295318067
        },
        {
          "id": "P04",
          "text": "## P04 - Food Quality Complaints\nComplaints about cold, stale, spilled or unhygienic food must be raised within 1\nhour of delivery. Verified complaints receive a refund of up to 100 percent of the\naffected item value and the restaurant is flagged for review.",
          "score": 0.361124655968794
        }
      ]
    }
  }
]
```

### Turn 10

User: Is Cash on Delivery allowed for a 2500 rupee order?

Answer: Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]

Tools: ['search_policy']

Buffer tokens: 134

Older turns dropped: True

Recalled turns: [{'turn': 7, 'text': 'Do Gold members get free delivery?', 'score': 0.41997222607515877}, {'turn': 9, 'text': 'What is the cancellation fee after the restaurant accepts?', 'score': 0.230250273625037}]

Trace:

```json
[
  {
    "thought": "Retrieve care policies for category payment_failure.",
    "action": "search_policy",
    "action_input": "Is Cash on Delivery allowed for a 2500 rupee order?",
    "observation": {
      "results": [
        {
          "id": "P06",
          "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000\nINR must be paid online. Customers with repeated refused deliveries may lose the\ncash option.",
          "score": 0.7241320220239206
        },
        {
          "id": "P08",
          "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met\ncodes are rejected at checkout. Discounts are not combinable with wallet cashback\noffers.",
          "score": 0.32459871789436323
        },
        {
          "id": "P11",
          "text": "## P11 - Gold Membership Benefits\nGold members get free delivery on orders above 199 INR and priority handling of\ncare tickets. Membership is granted to customers with 12 or more orders in the\nlast 90 days.",
          "score": 0.2580111277998081
        }
      ]
    }
  }
]
```

### Turn 11

User: Remind me which order I complained about and what is my name?

Answer: Your name is Aarav. The order you mentioned was ORD000266. [MEMORY]

Tools: []

Buffer tokens: 150

Older turns dropped: True

Recalled turns: [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.49215725937408944}, {'turn': 3, 'text': 'Will I get any compensation for it?', 'score': 0.18800041226910902}]

Trace:

```json
[]
```

### Turn 12

User: What did I ask earlier about changing my number?

Answer: In turn 6, you asked: How do I change my registered mobile number? [MEMORY]

Tools: []

Buffer tokens: 139

Older turns dropped: True

Recalled turns: [{'turn': 6, 'text': 'How do I change my registered mobile number?', 'score': 0.5552093184286777}, {'turn': 11, 'text': 'Remind me which order I complained about and what is my name?', 'score': 0.30589888295977247}]

Trace:

```json
[]
```

## Memory Evaluation

|                           |   0 |
|:--------------------------|----:|
| Turn 3 - Remembered order |   1 |
| Turn 11 - Key facts       |   1 |
| Turn 12 - Vector recall   |   1 |
| Context window limit      |   1 |

Turn 3 uses remembered order information. Turn 11 uses key facts and turn 12 uses vector recall.

## Scenario Evaluation

|   Scenario | Question                                        | Tools                                       |   Expected Delay |   Actual Delay |   Expected INR |   Actual INR | Answer                                                                                                                                                                                                                                                           | Status   |
|-----------:|:------------------------------------------------|:--------------------------------------------|-----------------:|---------------:|---------------:|-------------:|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:---------|
|          1 | ORD000266 was delivered so late, what do I get? | get_order_details, check_delay_compensation |              104 |            104 |            100 |          100 | Order ORD000266 had a promised delivery time of 30 minutes and actual delivery time of 134 minutes. The delivery delay was 104 minutes. Eligible delay compensation is INR 100. [P01]                                                                            | PASS     |
|          2 | Order ORD000047 arrived late                    | get_order_details, check_delay_compensation |               58 |             58 |             50 |           50 | Order ORD000047 had a promised delivery time of 41 minutes and actual delivery time of 99 minutes. The delivery delay was 58 minutes. Eligible delay compensation is INR 50. [P01]                                                                               | PASS     |
|          3 | ORD000009 reached after a long wait             | get_order_details, check_delay_compensation |               30 |             30 |             50 |           50 | Order ORD000009 had a promised delivery time of 37 minutes and actual delivery time of 67 minutes. The delivery delay was 30 minutes. Eligible delay compensation is INR 50. [P01]                                                                               | PASS     |
|          4 | ORD000001 was a bit late                        | get_order_details, check_delay_compensation |               29 |             29 |              0 |            0 | Order ORD000001 had a promised delivery time of 31 minutes and actual delivery time of 60 minutes. The delivery delay was 29 minutes. Eligible delay compensation is INR 0. [P01]                                                                                | PASS     |
|          5 | ORD000002 was fine, just checking the status    | get_order_details, check_delay_compensation |                8 |              8 |              0 |            0 | Order ORD000002 had a promised delivery time of 29 minutes and actual delivery time of 37 minutes. The delivery delay was 8 minutes. Eligible delay compensation is INR 0. [P01]                                                                                 | PASS     |
|          6 | ORD999999 never reached me                      | get_order_details                           |              nan |            nan |            nan |          nan | Sorry, I could not find this order. Please verify your order ID.                                                                                                                                                                                                 | PASS     |
|          7 | Where is ORD00026?                              |                                             |              nan |            nan |            nan |          nan | Please provide a valid order ID with ORD followed by six digits.                                                                                                                                                                                                 | PASS     |
|          8 | How long does a card refund take?               | search_policy                               |              nan |            nan |            nan |          nan | Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] | PASS     |

Passed: 8/8

Empty message response: Please enter a valid customer message.

Empty message passed: True

## Single Agent versus Multiple Agents

- A single agent is sufficient for this small care workflow.
- It simplifies tool routing and conversation state management.
- Multiple agents may become useful when workflow complexity increases.
- A triage agent could classify customer complaints.
- An order agent could retrieve delivery and refund details.
- A policy agent could retrieve and cite handbook sections.
- A coordinator could pass order IDs, categories and verified tool results between agents.
- Human agents should review uncertain and high-risk decisions.
## Agent Reliability and Safety

The agent successfully passed all eight evaluation
scenarios and all four memory checks.

The conversation test demonstrated retention of
customer facts, order IDs and semantic recall
after older messages were removed from the buffer.

Invalid order IDs, unknown orders and empty
messages were handled without crashing.

Financial recommendations require human review
before any actual compensation or refund is issued.
