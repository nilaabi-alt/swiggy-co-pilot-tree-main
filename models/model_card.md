# Model Card - Refund Prediction

- **Model:** RandomForest (tuned via GridSearchCV)
- **Best Params:** n_estimators=200/300, check tune.py output
- **Threshold:** 0.2 (chosen for best F1 = 0.396)
- **Test AUC:** ~0.73, F1: 0.396
- **Segments:** K=3, K-Means, silhouette 0.509
- **Fairness:** Metro AUC 0.736 vs Tier-2 0.677 - Tier-2 la konjam low, monitor pannanum. Segment wise gap small.
- **Limitations:** Tier-2 data kammi (173 vs 643), threshold 0.2 la precision low (0.379) - false positives adhigam.
- **Reproducibility:** All random_state=42, requirements in requirements.txt