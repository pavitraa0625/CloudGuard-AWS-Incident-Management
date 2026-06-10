import numpy as np
import logging
from sklearn.ensemble import GradientBoostingRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)


class WellnessModel:
    def __init__(self):
        self.productivity_model = None
        self.stress_model       = None
        self.overload_model     = None
        self.scaler             = StandardScaler()
        self._train()

    def _train(self):
        np.random.seed(42)
        n = 2000

        X = np.column_stack([
            np.random.beta(2, 1, n),
            np.random.beta(1, 3, n),
            np.random.beta(1, 2, n),
            np.random.uniform(0, 1, n),
            np.random.uniform(0.5, 2.0, n),
            np.random.uniform(0, 1, n),
            np.random.uniform(0, 0.8, n),
            np.random.uniform(0, 1, n),
            np.random.beta(2, 1, n),
        ])

        y_prod = np.clip(
            X[:, 0] * 45 + (1 - X[:, 1]) * 20 + X[:, 4] * 5 +
            (1 - X[:, 3]) * 10 + X[:, 8] * 15 + np.random.normal(0, 5, n),
            0, 100
        )
        y_stress = np.clip(
            X[:, 3] * 30 + X[:, 1] * 25 + X[:, 6] * 20 +
            (1 - X[:, 0]) * 15 + np.random.normal(0, 8, n),
            0, 100
        )
        y_overload = ((X[:, 3] > 0.7) | (y_stress > 75) | (X[:, 1] > 0.4)).astype(int)

        X_scaled = self.scaler.fit_transform(X)

        self.productivity_model = GradientBoostingRegressor(
            n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42)
        self.productivity_model.fit(X_scaled, y_prod)

        self.stress_model = GradientBoostingRegressor(
            n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42)
        self.stress_model.fit(X_scaled, y_stress)

        self.overload_model = RandomForestClassifier(
            n_estimators=50, max_depth=5, random_state=42)
        self.overload_model.fit(X_scaled, y_overload)

        logger.info("WellnessModel trained: GradientBoosting + RandomForest")

    def predict_productivity(self, features):
        try:
            return float(self.productivity_model.predict(self.scaler.transform(features))[0])
        except Exception as e:
            logger.error(f"Productivity prediction failed: {e}")
            return 60.0

    def predict_stress(self, features):
        try:
            return float(self.stress_model.predict(self.scaler.transform(features))[0])
        except Exception as e:
            logger.error(f"Stress prediction failed: {e}")
            return 40.0

    def detect_overload(self, features):
        try:
            return bool(self.overload_model.predict(self.scaler.transform(features))[0] == 1)
        except Exception as e:
            logger.error(f"Overload detection failed: {e}")
            return False
