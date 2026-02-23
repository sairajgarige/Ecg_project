# ECG Heart Disease Classifier - Quick Start Guide

## Quick Setup (5 Minutes)

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup MySQL Database
```bash
# Option A: Command line
mysql -u root -p < database.sql

# Option B: MySQL Workbench - Open and execute database.sql
```

### 3. Download Dataset
- Download from: https://www.kaggle.com/datasets/shayanfazeli/heartbeat
- Extract `mitbih_train.csv` to project folder

### 4. Train the Model
```bash
python model/train_model.py
```
**Wait 10-30 minutes for training to complete**

### 5. Start Flask Server
```bash
python app.py
```

### 6. Open Dashboard
Visit: **http://localhost:5000** in your browser

---

## First Prediction (30 Seconds)

1. Click **"Load Sample Data"** button
2. Click **"Predict"** button
3. See the result instantly!

---

## Troubleshooting

### Problem: ModuleNotFoundError
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Problem: MySQL Connection Error
```bash
# Verify MySQL is running and check credentials in app.py
# Change MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB as needed
```

### Problem: Port 5000 in Use
```bash
# Change port in app.py: app.run(port=5001)
```

### Problem: Dataset Not Found
```bash
# Ensure mitbih_train.csv is in the project root
# Update path in train_model.py if needed
```

---

## Project Structure

```
ecg_project/
├── model/train_model.py          ← Run this to train model
├── app.py                         ← Run this to start server
├── templates/index.html           ← Dashboard (opens auto)
├── static/style.css               ← Dashboard styles
├── database.sql                   ← Run this for database
├── requirements.txt               ← pip install this
└── README.md                      ← Full documentation
```

---

## API Testing

### Test Prediction Endpoint
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"ecg_signal": [0.1, 0.2, ..., 0.15]}'
```

### Get History
```bash
curl http://localhost:5000/api/history
```

### Get Statistics
```bash
curl http://localhost:5000/api/stats
```

---

## Production Deployment

```bash
# Install gunicorn
pip install gunicorn

# Run production server
gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
```

---

## Key Files

| File | Purpose |
|------|---------|
| `train_model.py` | Train the CNN model |
| `app.py` | Flask API server |
| `index.html` | Web dashboard |
| `style.css` | Dashboard styling |
| `database.sql` | MySQL schema |
| `model.h5` | Trained model (generated) |
| `scaler.pkl` | Data scaler (generated) |

---

## Expected Output After Training

✓ `model.h5` - Trained model
✓ `scaler.pkl` - Data scaler
✓ `training_history.png` - Accuracy plot
✓ `confusion_matrix.png` - Confusion matrix
✓ `roc_curve.png` - ROC curve
✓ `training.log` - Training logs

## Expected Accuracy

- **Test Accuracy**: ~95%
- **Precision**: ~94%
- **Recall**: ~96%

---

## Need Help?

1. Check `README.md` for detailed documentation
2. Check `app.log` or `training.log` for errors
3. Verify MySQL is running: `mysql -u root -p`
4. Verify model files exist: `model.h5`, `scaler.pkl`
5. Verify port 5000 is free: `netstat -ano | findstr :5000` (Windows)

---

## Quick Commands

```bash
# Activate environment
env\Scripts\activate        # Windows
source env/bin/activate     # Linux/Mac

# Install packages
pip install -r requirements.txt

# Train model
python model/train_model.py

# Start server
python app.py

# Run with gunicorn
gunicorn --workers 4 --bind 0.0.0.0:5000 app:app

# View logs
tail -f app.log

# Check MySQL
mysql -u root -p

# Exit virtual environment
deactivate
```

---

## Success Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] MySQL running and database created
- [ ] Dataset downloaded (mitbih_train.csv)
- [ ] Model trained (train_model.py executed)
- [ ] model.h5 file exists
- [ ] scaler.pkl file exists
- [ ] Flask server started (python app.py)
- [ ] Dashboard opens at http://localhost:5000
- [ ] Sample prediction works

---

**All set! Enjoy your ECG classifier! 🎉**
