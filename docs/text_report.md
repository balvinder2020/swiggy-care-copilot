# NLP Ticket Classification Report

## Text Cleaning Examples

| ticket_text                                                                           | Cleaned                                                                           | Preprocessed                                       |
|:--------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------|:---------------------------------------------------|
| I was promised a refund but nothing has come back to my account, very disappointed!!! | i was promised a refund but nothing has come back to my account very disappointed | promis refund come account disappoint              |
| GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT                   | got paneer instead of chicken wrong item delivered this is urgent                 | got paneer instead chicken wrong item deliv urgent |
| CARD WAS CHARGED AND THE APP SAYS PAYMENT PENDING, THIS IS URGENT                     | card was charged and the app says payment pending this is urgent                  | card charg app say payment pend urgent             |
| incomplete order delivered, the raita is absent https://help.example.com/t/6474       | incomplete order delivered the raita is absent                                    | incomplet order deliv raita absent                 |
| order delayed by almost an hour, nobody is updating me, thanks                        | order delayed by almost an hour nobody is updating me thanks                      | order delay hour updat thank                       |

## Stemming vs Lemmatization

Snowball stemming was selected because it efficiently groups related word forms for ticket classification.

| Word | Stem | Lemma |
|---|---|---|
| delivery | deliveri | delivery |
| quality | qualiti | quality |
| received | receiv | receive |

## Bag of Words and TF-IDF

| Method       |   Vocabulary | Shape      |   Zero Cells (%) |
|:-------------|-------------:|:-----------|-----------------:|
| Bag of Words |          173 | (900, 173) |          95.9923 |
| TF-IDF       |          173 | (900, 173) |          95.9923 |

## Manual TF-IDF Calculation

Ticket index: 0

Term: refund

TF = 1 / 5 = 0.200000

IDF = log(900 / 129) = 1.942582

TF-IDF = 0.200000 x 1.942582 = 0.388516

## Top Five Terms

| Term       |   TF-IDF |
|:-----------|---------:|
| come       | 0.716704 |
| promis     | 0.562682 |
| account    | 0.522548 |
| disappoint | 0.507943 |
| refund     | 0.388516 |

## Class Balance

| category              |   count |
|:----------------------|--------:|
| refund_status         |     150 |
| wrong_or_missing_item |     150 |
| payment_failure       |     150 |
| late_delivery         |     150 |
| app_or_account        |     150 |
| food_quality          |     150 |
## TF-IDF Classifier

Training tickets: 720

Testing tickets: 180

Accuracy: 0.955556

Macro F1: 0.955441

|                       |   precision |   recall |   f1-score |    support |
|:----------------------|------------:|---------:|-----------:|-----------:|
| app_or_account        |    0.933333 | 0.933333 |   0.933333 |  30        |
| food_quality          |    1        | 0.966667 |   0.983051 |  30        |
| late_delivery         |    0.935484 | 0.966667 |   0.95082  |  30        |
| payment_failure       |    0.9375   | 1        |   0.967742 |  30        |
| refund_status         |    0.964286 | 0.9      |   0.931034 |  30        |
| wrong_or_missing_item |    0.966667 | 0.966667 |   0.966667 |  30        |
| accuracy              |    0.955556 | 0.955556 |   0.955556 |   0.955556 |
| macro avg             |    0.956212 | 0.955556 |   0.955441 | 180        |
| weighted avg          |    0.956212 | 0.955556 |   0.955441 | 180        |

## Confusion Matrix

|                       |   app_or_account |   food_quality |   late_delivery |   payment_failure |   refund_status |   wrong_or_missing_item |
|:----------------------|-----------------:|---------------:|----------------:|------------------:|----------------:|------------------------:|
| app_or_account        |               28 |              0 |               1 |                 1 |               0 |                       0 |
| food_quality          |                0 |             29 |               0 |                 0 |               1 |                       0 |
| late_delivery         |                1 |              0 |              29 |                 0 |               0 |                       0 |
| payment_failure       |                0 |              0 |               0 |                30 |               0 |                       0 |
| refund_status         |                1 |              0 |               0 |                 1 |              27 |                       1 |
| wrong_or_missing_item |                0 |              0 |               1 |                 0 |               0 |                      29 |
## PyTorch Classifier

- Model: all-MiniLM-L6-v2
- Architecture: 384 -> 128 -> 6
- Activation: ReLU
- Optimizer: Adam, learning rate 0.003
- Epochs: 100
- Loss: CrossEntropyLoss on raw logits
- Dropout: 20% to help reduce overfitting

### Training Loss

|   Epoch |      Loss |
|--------:|----------:|
|      10 | 1.41082   |
|      20 | 0.757743  |
|      30 | 0.325755  |
|      40 | 0.170281  |
|      50 | 0.112342  |
|      60 | 0.0774602 |
|      70 | 0.0576806 |
|      80 | 0.0521761 |
|      90 | 0.0424481 |
|     100 | 0.0325934 |

Training Macro F1: 0.997222

Test Macro F1: 0.977767

Test Accuracy: 0.977778

|                       |   precision |   recall |   f1-score |    support |
|:----------------------|------------:|---------:|-----------:|-----------:|
| app_or_account        |    0.9375   | 1        |   0.967742 |  30        |
| food_quality          |    1        | 0.966667 |   0.983051 |  30        |
| late_delivery         |    1        | 0.966667 |   0.983051 |  30        |
| payment_failure       |    1        | 1        |   1        |  30        |
| refund_status         |    0.965517 | 0.933333 |   0.949153 |  30        |
| wrong_or_missing_item |    0.967742 | 1        |   0.983607 |  30        |
| accuracy              |    0.977778 | 0.977778 |   0.977778 |   0.977778 |
| macro avg             |    0.97846  | 0.977778 |   0.977767 | 180        |
| weighted avg          |    0.97846  | 0.977778 |   0.977767 | 180        |

### Confusion Matrix

|                       |   app_or_account |   food_quality |   late_delivery |   payment_failure |   refund_status |   wrong_or_missing_item |
|:----------------------|-----------------:|---------------:|----------------:|------------------:|----------------:|------------------------:|
| app_or_account        |               30 |              0 |               0 |                 0 |               0 |                       0 |
| food_quality          |                0 |             29 |               0 |                 0 |               1 |                       0 |
| late_delivery         |                1 |              0 |              29 |                 0 |               0 |                       0 |
| payment_failure       |                0 |              0 |               0 |                30 |               0 |                       0 |
| refund_status         |                1 |              0 |               0 |                 0 |              28 |                       1 |
| wrong_or_missing_item |                0 |              0 |               0 |                 0 |               0 |                      30 |
## Model Comparison

| Model       |   Macro F1 |   app_or_account |   food_quality |   late_delivery |   payment_failure |   refund_status |   wrong_or_missing_item |
|:------------|-----------:|-----------------:|---------------:|----------------:|------------------:|----------------:|------------------------:|
| TF-IDF      |   0.955441 |         0.933333 |       0.983051 |        0.95082  |          0.967742 |        0.931034 |                0.966667 |
| PyTorch MLP |   0.977767 |         0.967742 |       0.983051 |        0.983051 |          1        |        0.949153 |                0.983607 |

Selected classifier: PyTorch MLP
The classifier was selected by test Macro F1 as required by the project. An independent evaluation set would be needed for a final unbiased estimate.

## Error Analysis

| Ticket ID   | Classifier   | Ticket Text                                                                                                                                                  | Actual        | Predicted             | Likely Cause                 |
|:------------|:-------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------|:--------------|:----------------------|:-----------------------------|
| T0596       | PyTorch MLP  | Cancelled my order last week and the money has not returned, also they packed the wrong item and forgot the extra side, this is urgent!!!                    | refund_status | wrong_or_missing_item | Second distracting complaint |
| T0514       | PyTorch MLP  | cancelled my order last week and the money has not returned, also the app crashes every time I open the cart, thanks order #ORD000755 @support #worstservice | refund_status | app_or_account        | Second distracting complaint |
| T0646       | PyTorch MLP  | The food was cold and tasted stale when it arrived, also i was promised a refund but nothing has come back to my account, this is urgent!!!                  | food_quality  | refund_status         | Second distracting complaint |
| T0091       | PyTorch MLP  | the delivery partner is taking forever and the tracker is stuck, also the promo code field does not load and the screen goes blank                           | late_delivery | app_or_account        | Second distracting complaint |
| T0547       | TF-IDF       | refund shows processed but I have not received it in my bank, also transaction declined error but balance reduced, thanks                                    | refund_status | payment_failure       | Second distracting complaint |
## Training Interpretation

Training loss decreased from 1.410819 at epoch 10
to 0.032593 at epoch 100, showing that the network
learned patterns from the training data.

Training Macro F1 was 99.72% compared with test
Macro F1 of 97.78%, indicating a modest generalization gap.

## Live Classification Testing

All six sample customer complaints were correctly classified.
The required late delivery example passed successfully.

These results are based on synthetic data and do not
guarantee similar performance on real customer complaints.
