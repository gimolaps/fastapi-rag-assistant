# Machine Learning Basics

Machine learning is a branch of artificial intelligence in which computer systems learn patterns from data and use those patterns to make predictions or decisions.

## Supervised learning

Supervised learning uses labeled examples. Each training sample contains input features and a known target. The model learns a mapping from inputs to targets.

## Classification

Classification predicts a discrete category. Examples include spam detection, fraud detection, and predicting whether a customer will churn.

Common classification metrics include accuracy, precision, recall, and F1-score. Precision measures how many predicted positive cases are actually positive. Recall measures how many real positive cases were found. F1-score combines precision and recall.

## Regression

Regression predicts a continuous numeric value. Examples include house-price prediction, demand forecasting, and estimating delivery time.

Common regression metrics include MAE, MSE, and RMSE.

## Train/test split

A dataset is usually divided into training and test sets. The training set is used to fit the model. The test set is kept separate and is used to estimate how well the model performs on unseen data.

## Overfitting

Overfitting happens when a model learns the training data too closely, including noise and accidental patterns, and then performs poorly on new data.

Common ways to reduce overfitting include using more representative data, regularization, cross-validation, early stopping, reducing model complexity, and tuning hyperparameters.
