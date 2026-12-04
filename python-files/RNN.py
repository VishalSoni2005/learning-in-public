# Assignment 1: RNN using NumPy

import numpy as np

# Input sequence
X = np.array([[1], [2], [3], [4]])

# Initialize weights
np.random.seed(42)
Wx = np.random.randn(4, 1) * 0.1
Wh = np.random.randn(4, 4) * 0.1
Wy = np.random.randn(1, 4) * 0.1

# Initialize hidden state
h = np.zeros((4, 1))

# RNN forward propagation
for x in X:
    h = np.tanh(np.dot(Wx, x.reshape(1, 1)) + np.dot(Wh, h))
    print("Hidden State:", h.flatten())

# Generate output
y = np.dot(Wy, h)

print("\nFinal Hidden State:", h.flatten())
print("RNN Output:", y.flatten())
