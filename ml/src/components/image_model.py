"""Optional. Needs your own labelled photos in data/photos/<label>/."""
import torch
from torch import nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, models


def train(folder="data/photos", epochs=5):
    weights = models.ResNet18_Weights.DEFAULT
    data = datasets.ImageFolder(folder, transform=weights.transforms())
    train_set, test_set = random_split(
        data, [0.8, 0.2], generator=torch.Generator().manual_seed(42))

    model = models.resnet18(weights=weights)
    for p in model.parameters():
        p.requires_grad = False
    model.fc = nn.Linear(model.fc.in_features, len(data.classes))

    optimiser = torch.optim.Adam(model.fc.parameters(), lr=0.001)
    loss_fn = nn.CrossEntropyLoss()
    model.eval()  # keeps the frozen batch-norm layers unchanged
    for epoch in range(epochs):
        for images, labels in DataLoader(train_set, batch_size=16, shuffle=True):
            optimiser.zero_grad()
            loss = loss_fn(model(images), labels)
            loss.backward()
            optimiser.step()
        print("epoch", epoch + 1, "loss", round(loss.item(), 3))

    correct = 0
    with torch.no_grad():
        for images, labels in DataLoader(test_set, batch_size=16):
            correct += (model(images).argmax(1) == labels).sum().item()
    print("test accuracy", correct / len(test_set))
    torch.save({"state": model.state_dict(), "classes": data.classes}, "ml/models/image.pt")


if __name__ == "__main__":
    train()
