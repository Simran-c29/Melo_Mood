# LSTM Model for MUSE Dataset

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.utils import to_categorical

# Load and preprocess dataset
df = pd.read_csv('muse_dataset.csv')
df.dropna(subset=['valence_tags', 'arousal_tags', 'dominance_tags'], inplace=True)

# Convert string tags to float
df['valence'] = df['valence_tags'].astype(float)
df['arousal'] = df['arousal_tags'].astype(float)
df['dominance'] = df['dominance_tags'].astype(float)

# Create emotion labels based on rules
def label_emotion(row):
    if row['valence'] > 0.5 and row['arousal'] > 0.5:
        return 'happy'
    elif row['valence'] < 0.5 and row['arousal'] > 0.5:
        return 'angry'
    elif row['valence'] < 0.5 and row['arousal'] < 0.5:
        return 'sad'
    else:
        return 'relaxed'

df['emotion'] = df.apply(label_emotion, axis=1)

# Prepare features and labels
X = df[['valence', 'arousal', 'dominance']].values
y = df['emotion']

# Encode labels
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)
y_categorical = to_categorical(y_encoded)

# Reshape for LSTM input
X = X.reshape((X.shape[0], 1, X.shape[1]))

# Split into training and testing
X_train, X_test, y_train, y_test = train_test_split(X, y_categorical, test_size=0.2, random_state=42)

# Build the LSTM model
model = Sequential()
model.add(LSTM(64, input_shape=(1, 3), return_sequences=False))
model.add(Dense(32, activation='relu'))
model.add(Dense(y_categorical.shape[1], activation='softmax'))

model.compile(loss='categorical_crossentropy', optimizer='adam', metrics=['accuracy'])
model.summary()

# Train the model
model.fit(X_train, y_train, epochs=25, batch_size=32, validation_split=0.1)

# Save the trained model
model.save('melo_model.h5')

# Save the label encoder for later use
import pickle
with open('label_encoder.pkl', 'wb') as f:
    pickle.dump(label_encoder, f)

