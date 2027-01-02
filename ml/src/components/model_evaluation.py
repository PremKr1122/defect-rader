from sklearn.metrics import classification_report, confusion_matrix

from ml.src.logger import logging


def evaluate(model, reviews, labels):
    predicted = model.predict(reviews)
    report = classification_report(labels, predicted)
    matrix = confusion_matrix(labels, predicted)
    logging.info("Evaluation\n%s\n%s", report, matrix)
    print(report)
    print(matrix)
