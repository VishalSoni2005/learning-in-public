import tensorflow as tf
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

cc_csv = './datasets/'
print(f'Loading credit card transactions: {cc_csv}')
# Sample 15000 rows to ensure fast CPU execution in exams
df = pd.read_csv(cc_csv, nrows=15000)

# Normalize 'Amount' and drop 'Time'
scaler = StandardScaler()
df['Amount'] = scaler.fit_transform(df[['Amount']])
df = df.drop(['Time'], axis=1)

normal_df = df[df['Class'] == 0].drop(['Class'], axis=1)
fraud_df = df[df['Class'] == 1].drop(['Class'], axis=1)

print(f'Normal transactions: {len(normal_df)}, Fraud transactions: {len(fraud_df)}')

# Train autoencoder ONLY on Normal transactions
X_train_normal, X_val_normal = train_test_split(normal_df.values, test_size=0.2, random_state=42)
num_features = X_train_normal.shape[1]
print(f'Input transaction feature dimension: {num_features}')


autoencoder = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(num_features,)),
    tf.keras.layers.Dense(16, activation='relu'),
    tf.keras.layers.Dense(8, activation='relu'),  # Bottleneck
    tf.keras.layers.Dense(16, activation='relu'),
    tf.keras.layers.Dense(num_features, activation='linear')
])

autoencoder.summary()


autoencoder.compile(optimizer='adam', loss='mse')
history = autoencoder.fit(
    X_train_normal, X_train_normal,
    epochs=5,
    batch_size=64,
    validation_data=(X_val_normal, X_val_normal),
    verbose=1
)


# Reconstruct Normal Validation vs Fraud Transactions
val_preds = autoencoder.predict(X_val_normal, verbose=0)
normal_mse = np.mean(np.power(X_val_normal - val_preds, 2), axis=1)

fraud_data = fraud_df.values
fraud_preds = autoencoder.predict(fraud_data, verbose=0)
fraud_mse = np.mean(np.power(fraud_data - fraud_preds, 2), axis=1)

print(f'Normal Transactions Mean MSE: {np.mean(normal_mse):.4f}')
print(f'Fraud / Anomaly Transactions Mean MSE: {np.mean(fraud_mse):.4f}')

# Anomaly threshold set to 95th percentile of normal reconstruction error
threshold = np.percentile(normal_mse, 95)
fraud_detected = np.sum(fraud_mse > threshold)
detection_rate = (fraud_detected / len(fraud_mse)) * 100
print(f'Anomaly Threshold: {threshold:.4f}')
print(f'Fraud Detection Recall: {detection_rate:.1f}% ({fraud_detected}/{len(fraud_mse)} frauds identified)')
